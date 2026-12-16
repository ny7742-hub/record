// 관심 종목 지표 수집 — GitHub Actions(trader-quotes.yml)가 fetch.mjs 다음에 실행. 자비스 📈 주식 창(docs/kstock.md)이 읽는다.
// 사용: node trader/info.mjs <출력 폴더>   (watch.json은 이 파일 옆) → <출력 폴더>/info.json
// 출처: 네이버 증권 모바일 공개 주소(비공식 — 바뀌면 멈출 수 있음, 그때는 지난 info.json이 남는다)
//   /api/stock/{코드}/basic       현재가·전일 대비·등락률(공식 값 — 일봉 종가끼리 빼면 전일 종가가 달라 틀린 적이 있다)
//   /api/stock/{코드}/integration PER·PBR·시총·외인소진율·52주·투자자별 순매수(5일)·증권사 리포트
//   api.stock.naver.com/chart/domestic/item/{코드}/minute  오늘(마지막 거래일) 분봉 → day {d, t0, p[5분마다]}
// 조회만 한다. 주문 기능 없음.
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const out = process.argv[2] || join(here, 'data');
const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36', 'Referer': 'https://m.stock.naver.com/' };
const num = s => { if (s == null) return null; const m = String(s).replace(/,/g, '').match(/[-+]?\d+(\.\d+)?/); return m ? Number(m[0]) : null; };

async function json(url) {
  const r = await fetch(url, { headers: H });
  if (!r.ok) throw new Error(`${r.status} ${new URL(url).pathname}`);
  return r.json();
}

// 오늘(마지막 거래일) 분봉 → 5분마다 한 점(9:00~15:30, 시간외는 뺌 · 2026-12-15 "금일 차트도") — api.stock.naver.com 분봉, 실패하면 null(그래프만 빠짐)
async function dayOf(code, tradedAt) {
  const m = String(tradedAt || '').match(/^(\d{4})-(\d{2})-(\d{2})/); if (!m) return null;
  // 장 열기 전(9시 전)·쉬는 날엔 오늘 분봉이 없다 → 하루씩 앞으로 가며 마지막 거래일(최대 7일)을 찾는다(2026-12-16 "오늘 칸이 - 로")
  const t0 = Date.UTC(+m[1], +m[2] - 1, +m[3]);
  for (let k = 0; k < 7; k++) {
    const dt = new Date(t0 - k * 864e5), d = dt.toISOString().slice(0, 10).replace(/-/g, '');
    if (k && (dt.getUTCDay() === 0 || dt.getUTCDay() === 6)) continue;
    const r = await dayOne(code, d); if (r) return r;
    if (r === undefined) return null;   // 요청 자체가 실패하면 그만
  }
  return null;
}
async function dayOne(code, d) {
  try {
    const a = await json(`https://api.stock.naver.com/chart/domestic/item/${code}/minute?startDateTime=${d}0900&endDateTime=${d}1600`);
    const bk = {}; (a || []).forEach(x => { const t = String(x.localDateTime || ''); if (t.slice(0, 8) !== d || x.currentPrice == null) return; const hm = +t.slice(8, 10) * 60 + +t.slice(10, 12); if (hm > 930) return; bk[Math.floor((hm - 540) / 5)] = +x.currentPrice; });
    const ks = Object.keys(bk).map(Number).sort((x, y) => x - y); if (ks.length < 2) return null;
    return { d, t0: ks[0], p: ks.map(k => bk[k]) };   // t0·p = 9시부터 5분 칸 번호·그 칸 마지막 가격
  } catch (e) { console.error(code, 'minute FAIL', e.message); return undefined; }
}

async function one(code) {
  const b = await json(`https://m.stock.naver.com/api/stock/${code}/basic`);
  const d = await json(`https://m.stock.naver.com/api/stock/${code}/integration`);
  const ti = {}; (d.totalInfos || []).forEach(t => { ti[t.code] = t.value; });
  return {
    name: d.stockName || b.stockName || '',
    mkt: b.stockExchangeName || b.stockExchangeType?.nameKor || '',
    close: num(b.closePrice), chg: num(b.compareToPreviousClosePrice), pct: num(b.fluctuationsRatio),
    state: b.marketStatus || '', tradedAt: b.localTradedAt || '',
    vol: num(ti.accumulatedTradingVolume), mcap: ti.marketValue || '',
    per: num(ti.per), pbr: num(ti.pbr), cnsPer: num(ti.cnsPer), divYield: num(ti.dividendYieldRatio),
    frgnRate: num(ti.foreignRate), w52h: num(ti.highPriceOf52Weeks), w52l: num(ti.lowPriceOf52Weeks),
    trend: (d.dealTrendInfos || []).slice(0, 5).map(t => ({
      d: t.bizdate, close: num(t.closePrice),
      frgn: num(t.foreignerPureBuyQuant), inst: num(t.organPureBuyQuant), indiv: num(t.individualPureBuyQuant),
    })),
    rs: (d.researches || []).slice(0, 2).map(r => ({ by: r.bnm, t: r.tit, d: r.wdt })),
    day: await dayOf(code, b.localTradedAt),
  };
}

const watch = JSON.parse(await readFile(join(here, 'watch.json'), 'utf8'));
const codes = [...new Set((watch.codes || []).map(c => String(c).trim()).filter(c => /^[0-9A-Z]{6}$/.test(c)))];
await mkdir(out, { recursive: true });
let prev = {};
try { prev = JSON.parse(await readFile(join(out, 'info.json'), 'utf8')).items || {}; } catch {}
const items = {}, miss = [];
for (const code of codes) {
  try { items[code] = await one(code); console.log(code, items[code].name, items[code].close, items[code].pct); }
  catch (e) {
    miss.push(`${code} (${e.message})`); console.error(code, 'FAIL', e.message);
    if (prev[code]) items[code] = Object.assign({}, prev[code], { stale: true });   // 실패하면 지난 값을 '지난 값'으로 남김
  }
  await new Promise(r => setTimeout(r, 300));
}
await writeFile(join(out, 'info.json'), JSON.stringify({ updated: new Date().toISOString(), order: codes, items, miss }));
if (miss.length === codes.length) { console.error('모든 종목 실패'); process.exit(1); }
