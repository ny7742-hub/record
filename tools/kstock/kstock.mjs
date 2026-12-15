/* 📈 한국 주식 관심종목 — 자동화 PC용 (2026-12-15, 자비스 '나만 보기' 주식 창, docs/kstock.md)
   네이버 증권 공개 데이터를 받아 자비스 팀 공유(Firebase) ws/kstock/data 에 넣는다. 설치할 것 없음(Node 18+ fetch).
   - 종목명 → 코드: ac.stock.naver.com 자동완성
   - 시세·PER·PBR·시총·외인소진율·52주·투자자별 순매수·증권사 리포트: m.stock.naver.com/api/stock/{코드}/integration
   - 최근 60거래일 종가(작은 그래프): fchart.stock.naver.com/sise.nhn
   비공식 주소라 네이버가 바꾸면 멈출 수 있다 — 그때 ws/kstock/data.error 에 이유를 남긴다.
   조회만 한다. 주문 기능 없음.

   쓰는 법
   1) 시험:  node kstock.mjs 삼성전자 000660 현대차      → 받은 값을 JSON으로 출력(Firebase에 안 씀)
   2) 연결:  saip-watch.mjs 가 몇 초마다 돌리는 곳에서
             import { kstockTick } from './kstock.mjs';
             await kstockTick({ get: p => wsRaw(p), set: (p, v) => wsRaw(p, v) });   // wsRaw 쓰는 법은 jarvis-rest.mjs 에 맞출 것
      kstockTick 은 스스로 횟수를 줄인다(신호 1분마다, 시세는 요청이 오거나 장중 10분·장 마감 뒤 하루 한 번).
*/
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36';
const MAX_ITEMS = 30;

async function getText(url) {
  const r = await fetch(url, { headers: { 'User-Agent': UA, 'Referer': 'https://m.stock.naver.com/' } });
  if (!r.ok) throw new Error(`HTTP ${r.status} ${new URL(url).host}`);
  return r.text();
}
async function getJson(url) { return JSON.parse(await getText(url)); }

const num = s => { if (s == null) return null; const m = String(s).replace(/,/g, '').match(/[-+]?\d+(\.\d+)?/); return m ? Number(m[0]) : null; };

/* 종목명(또는 6자리 코드) → {code, name, mkt} */
export async function kstockResolve(q) {
  q = String(q || '').trim();
  if (!q) return null;
  if (/^[0-9A-Z]{6}$/.test(q)) return { code: q };
  const d = await getJson('https://ac.stock.naver.com/ac?target=stock&q=' + encodeURIComponent(q));
  const list = (d.items || []).filter(i => i.nationCode === 'KOR' && /^[0-9A-Z]{6}$/.test(i.code));
  const hit = list.find(i => i.name === q) || list.find(i => i.name.replace(/\s/g, '') === q.replace(/\s/g, '')) || list[0];
  return hit ? { code: hit.code, name: hit.name, mkt: hit.typeName } : null;
}

/* 한 종목 시세 */
export async function kstockOne(code) {
  const d = await getJson(`https://m.stock.naver.com/api/stock/${code}/integration`);
  const ti = {}; (d.totalInfos || []).forEach(t => { ti[t.code] = t.value; });
  const tr = (d.dealTrendInfos || []).slice(0, 5).map(t => ({
    d: t.bizdate, close: num(t.closePrice),
    frgn: num(t.foreignerPureBuyQuant), inst: num(t.organPureBuyQuant), indiv: num(t.individualPureBuyQuant),
  }));
  const last = tr[0] || {};
  const xml = await getText(`https://fchart.stock.naver.com/sise.nhn?timeframe=day&count=60&requestType=0&symbol=${code}`);
  const h = [...xml.matchAll(/data="(\d{8})\|\d+\|\d+\|\d+\|(\d+)\|(\d+)"/g)].map(m => [m[1], Number(m[2]), Number(m[3])]);
  /* 현재가·전일 대비는 네이버 공식 값(basic) — 차트 종가끼리 빼면 전일 종가가 조금 다르게 나온 적이 있다(2026-12-15 삼성전자 -3,200 vs -3,500) */
  const b = await getJson(`https://m.stock.naver.com/api/stock/${code}/basic`);
  const lastBar = h[h.length - 1] || [];
  const close = num(b.closePrice) ?? lastBar[1] ?? last.close ?? null;
  return {
    name: d.stockName || b.stockName || '', date: lastBar[0] || last.d || '',
    close, chg: num(b.compareToPreviousClosePrice), pct: num(b.fluctuationsRatio),
    state: b.marketStatus || '', tradedAt: b.localTradedAt || '',
    open: num(ti.openPrice), high: num(ti.highPrice), low: num(ti.lowPrice),
    vol: num(ti.accumulatedTradingVolume) ?? lastBar[2] ?? null,
    mcap: ti.marketValue || '', per: num(ti.per), pbr: num(ti.pbr), cnsPer: num(ti.cnsPer),
    divYield: num(ti.dividendYieldRatio), frgnRate: num(ti.foreignRate),
    w52h: num(ti.highPriceOf52Weeks), w52l: num(ti.lowPriceOf52Weeks),
    trend: tr,
    rs: (d.researches || []).slice(0, 2).map(r => ({ by: r.bnm, t: r.tit, d: r.wdt })),
    h: h.map(b => b[1]),
  };
}

/* 관심종목 목록 전체 → ws/kstock/data 모양 */
export async function kstockFetch(list) {
  const items = {}, miss = [], order = [];
  for (const q of (list || []).slice(0, MAX_ITEMS)) {
    try {
      const r = await kstockResolve(q);
      if (!r) { miss.push(q); continue; }
      if (items[r.code]) continue;
      const one = await kstockOne(r.code);
      one.mkt = r.mkt || '';
      one.q = q;
      items[r.code] = one;
      order.push(r.code);
    } catch (e) {
      miss.push(`${q} (${e.message})`);
    }
    await new Promise(res => setTimeout(res, 250));   // 네이버에 부담 안 주게 천천히
  }
  return { at: Date.now(), items, order, miss };
}

/* 한국 시간 기준 장중인지(평일 09:00~15:40) */
function kst() { return new Date(Date.now() + 9 * 3600e3); }
function inMarket() { const t = kst(), w = t.getUTCDay(), m = t.getUTCHours() * 60 + t.getUTCMinutes(); return w >= 1 && w <= 5 && m >= 540 && m <= 940; }
function kstDay(ms) { return new Date(ms + 9 * 3600e3).toISOString().slice(0, 10); }

let lastWatch = 0, busy = false;
/* saip-watch 가 자주 불러도 된다. io = { get(path) → 값, set(path, 값) } */
export async function kstockTick(io) {
  if (busy) return;
  busy = true;
  try {
    const now = Date.now();
    if (now - lastWatch > 60e3) { lastWatch = now; await io.set('ws/kstock/watch', { at: now }); }
    const [list, req, data] = await Promise.all([io.get('ws/kstock/list'), io.get('ws/kstock/req'), io.get('ws/kstock/data')]);
    const arr = Array.isArray(list) ? list : (list && typeof list === 'object' ? Object.values(list) : []);
    if (!arr.length) return;
    const dAt = (data && data.at) || 0;
    const asked = req && req.at && req.at > dAt;
    const stale = inMarket() ? now - dAt > 10 * 60e3 : kstDay(dAt) !== kstDay(now) && kst().getUTCHours() * 60 + kst().getUTCMinutes() > 950;
    if (!asked && !stale && dAt) return;
    try {
      const out = await kstockFetch(arr);
      if (req && req.by) out.by = req.by;
      await io.set('ws/kstock/data', out);
    } catch (e) {
      await io.set('ws/kstock/data', Object.assign({}, data || {}, { at: now, error: String(e.message || e) }));
    }
  } finally { busy = false; }
}

/* node kstock.mjs 삼성전자 000660 … → 받은 값 확인(쓰지 않음) */
if (process.argv[1] && import.meta.url.endsWith(process.argv[1].replace(/\\/g, '/').split('/').pop())) {
  const qs = process.argv.slice(2);
  if (!qs.length) { console.log('예: node kstock.mjs 삼성전자 000660 현대차'); process.exit(0); }
  kstockFetch(qs).then(d => console.log(JSON.stringify(d, null, 2))).catch(e => { console.error(e); process.exit(1); });
}
