// 코스피·코스닥 전 종목 — 자비스 📈 주식 탭(docs/kstock.md)이 읽는다. GitHub Actions(trader-quotes.yml)가 매번 실행.
// 사용: node trader/stocks.mjs <출력 폴더>
//  ① 매번(30분마다): stocks.json = {updated, n, s:[[코드,이름,"P"|"Q",현재가,전일대비,등락률%,거래량,시총(한글)],…]}
//     네이버 /api/stocks/marketValue/{KOSPI|KOSDAQ}?pageSize=100(100이 최대) — 44번 요청. 종목 검색기 + 토큰 없이 추가한 종목의 시세.
//  ② 하루 한 번(장 마감 뒤 KST 16시 이후, 또는 이틀 넘게 못 받았을 때): sigs.json = {updated, day, d:{코드:[판정,이유,RSI,그래프]}}
//     전 종목 일봉 120개(fchart)로 매수·매도·대기 판정 — 판정 규칙은 index.html kstockJs의 ksVerdict와 같게(고치면 같이).
//     그래프 = 최근 60일 종가를 30점으로 줄여 0~z(36단계) 글자로.
// 실패하면 지난 파일이 남는다. 조회만 한다. 주문 기능 없음.
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { join } from 'node:path';

const out = process.argv[2] || 'out/trader';
const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36', 'Referer': 'https://m.stock.naver.com/' };
const kst = new Date(Date.now() + 9 * 3600e3), today = kst.toISOString().slice(0, 10);
const num = s => { const v = Number(String(s ?? '').replace(/,/g, '')); return isNaN(v) ? null : v; };
const sleep = ms => new Promise(r => setTimeout(r, ms));
await mkdir(out, { recursive: true });

// ① 전 종목 시세
const s = [], seen = new Set();
for (const [mkt, tag] of [['KOSPI', 'P'], ['KOSDAQ', 'Q']]) {
  for (let page = 1; page <= 60; page++) {
    const r = await fetch(`https://m.stock.naver.com/api/stocks/marketValue/${mkt}?page=${page}&pageSize=100`, { headers: H });
    if (!r.ok) throw new Error(`${mkt} ${page}쪽 ${r.status}`);
    const j = await r.json(), list = j.stocks || [];
    for (const x of list) {
      if (!x.itemCode || seen.has(x.itemCode)) continue;
      seen.add(x.itemCode);
      s.push([x.itemCode, x.stockName, tag, num(x.closePriceRaw ?? x.closePrice), num(x.compareToPreviousClosePriceRaw ?? x.compareToPreviousClosePrice),
        num(x.fluctuationsRatio), num(x.accumulatedTradingVolumeRaw ?? x.accumulatedTradingVolume), (x.marketValueHangeul || '').replace(/원$/, '')]);
    }
    if (list.length < 100 || page * 100 >= (j.totalCount || 0)) break;
    await sleep(120);
  }
}
if (s.length < 2000) throw new Error(`종목이 너무 적음(${s.length}) — 지난 목록 유지`);
await writeFile(join(out, 'stocks.json'), JSON.stringify({ updated: new Date().toISOString(), n: s.length, s }));
console.log(`stocks.json ${s.length}개`);

// ② 하루 한 번 전 종목 판정
let prev = null;
try { prev = JSON.parse(await readFile(join(out, 'sigs.json'), 'utf8')); } catch {}
const age = prev ? (Date.now() - Date.parse(prev.updated)) / 864e5 : 99;
const due = process.env.FORCE_SIGS || !prev || age > 2 || (prev.day !== today && kst.getUTCHours() >= 16);
if (!due) { console.log(`sigs.json 오늘 것 있음(${prev.day}) — 건너뜀`); process.exit(0); }

function sma(a, n) { const o = a.map(() => NaN); let t = 0; a.forEach((v, i) => { t += v; if (i >= n) t -= a[i - n]; if (i >= n - 1) o[i] = t / n; }); return o; }
function rsiF(c, n = 14) { const r = c.map(() => NaN); let g = 0, l = 0; for (let i = 1; i < c.length; i++) { const d = c[i] - c[i - 1], u = Math.max(d, 0), w = Math.max(-d, 0); if (i <= n) { g += u; l += w; if (i === n) { g /= n; l /= n; r[i] = l ? 100 - 100 / (1 + g / l) : 100; } } else { g = (g * (n - 1) + u) / n; l = (l * (n - 1) + w) / n; r[i] = l ? 100 - 100 / (1 + g / l) : 100; } } return r; }
// 매매 점검기(trader.html) SIG와 같은 규칙 — b:매수 쪽 · s:매도 쪽 · w:대기
const SIG = [
  ['오르기 시작', 'b', (B, I, i) => I.s5[i] > I.s20[i] && I.s5[i - 1] <= I.s20[i - 1]],
  ['한 달 최고가 넘음', 'b', (B, I, i) => { if (i < 21) return false; let m = -Infinity; for (let k = i - 20; k < i; k++) m = Math.max(m, B[k].h); return B[i].c > m; }],
  ['오르다 잠깐 쉼', 'b', (B, I, i) => B[i].c > I.s50[i] && B[i].l <= I.s20[i] * 1.01 && B[i].c > I.s20[i]],
  ['많이 빠짐', 'w', (B, I, i) => I.r[i] < 30],
  ['많이 오름', 's', (B, I, i) => I.r[i] > 70],
  ['내리기 시작', 's', (B, I, i) => I.s5[i] < I.s20[i] && I.s5[i - 1] >= I.s20[i - 1]],
];
function verdict(B) {
  const n = B.length; if (n < 60) return null;
  const c = B.map(x => x.c), I = { s5: sma(c, 5), s20: sma(c, 20), s50: sma(c, 50), r: rsiF(c) };
  const on = SIG.filter(([, , f]) => { for (let i = Math.max(50, n - 3); i < n; i++) if (f(B, I, i)) return true; return false; });
  const b = on.filter(x => x[1] === 'b'), sl = on.filter(x => x[1] === 's'), w = on.filter(x => x[1] === 'w');
  const v = b.length && !sl.length ? '매수' : sl.length && !b.length ? '매도' : '대기';
  const why = b.length && sl.length ? '신호 엇갈림' : (v === '매수' ? b : v === '매도' ? sl : w)[0]?.[0] || '뚜렷한 신호 없음';
  return [v, why, Math.round(I.r[n - 1])];
}
function spark(c) {
  c = c.slice(-60); const p = []; for (let k = 0; k < 30; k++) p.push(c[Math.min(c.length - 1, Math.round(k * (c.length - 1) / 29))]);
  const mn = Math.min(...p), mx = Math.max(...p), r = mx - mn || 1;
  return p.map(v => Math.round((v - mn) / r * 35).toString(36)).join('');
}
async function bars(code) {
  const r = await fetch(`https://fchart.stock.naver.com/sise.nhn?symbol=${code}&timeframe=day&count=120&requestType=0`, { headers: H });
  if (!r.ok) throw new Error(r.status);
  const xml = new TextDecoder('euc-kr').decode(await r.arrayBuffer());
  return [...xml.matchAll(/data="(\d{8})\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)\|(\d+)"/g)].map(m => ({ h: +m[3], l: +m[4], c: +m[5] })).filter(b => b.c > 0);
}
const d = {}, codes = s.map(x => x[0]), t0 = Date.now();
let k = 0, fail = 0;
await Promise.all(Array.from({ length: 8 }, async () => {
  while (k < codes.length && Date.now() - t0 < 9 * 60e3) {
    const code = codes[k++];
    try { const B = await bars(code), v = verdict(B); if (v) d[code] = [...v, spark(B.map(x => x.c))]; }
    catch { fail++; await sleep(500); }
  }
}));
console.log(`sigs: ${Object.keys(d).length}개 판정 · 실패 ${fail} · ${Math.round((Date.now() - t0) / 1000)}초`);
if (Object.keys(d).length < 1500) { console.error('판정이 너무 적음 — 지난 sigs.json 유지'); process.exit(0); }
await writeFile(join(out, 'sigs.json'), JSON.stringify({ updated: new Date().toISOString(), day: today, d }));
