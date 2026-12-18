// 엔화(100엔) 환율 수집 — GitHub Actions(trader-quotes.yml)가 trader 시세와 같이 돌린다.
// 사용: node fx/fetch.mjs <출력 폴더>  → <출력>/JPY.json
// 출처: 네이버 증권 시장지표(하나은행 고시) — 일별 매매기준율·현찰 살 때/팔 때·송금 보낼 때/받을 때, 약 3년치
import { writeFile, mkdir, readFile } from 'node:fs/promises';
import { join } from 'node:path';

const out = process.argv[2] || 'out/fx';
const UA = { 'User-Agent': 'Mozilla/5.0 (fx collector)' };
const CODE = 'FX_JPYKRW', PAGES = 13, SIZE = 60; // 60개씩 13쪽 ≈ 3년
const num = s => +String(s ?? '').replace(/,/g, '') || 0;

const byDate = new Map();
for (let p = 1; p <= PAGES; p++) {
  const r = await fetch(`https://m.stock.naver.com/front-api/marketIndex/prices?category=exchange&reutersCode=${CODE}&page=${p}&pageSize=${SIZE}`, { headers: UA });
  if (!r.ok) { console.error('page', p, r.status); break; }
  const j = await r.json();
  const rows = Array.isArray(j.result) ? j.result : [];
  for (const x of rows) {
    const d = x.localTradedAt;
    if (!/^\d{4}-\d\d-\d\d$/.test(d) || byDate.has(d)) continue;
    // [날짜, 매매기준율, 현찰 살 때, 현찰 팔 때, 송금 보낼 때, 송금 받을 때]
    byDate.set(d, [d, num(x.closePrice), num(x.cashBuyValue), num(x.cashSellValue), num(x.sendValue), num(x.receiveValue)]);
  }
  if (rows.length < SIZE) break;
  await new Promise(r => setTimeout(r, 250));
}
const rows = [...byDate.values()].filter(r => r[1] > 0).sort((a, b) => a[0] < b[0] ? -1 : 1);
if (rows.length < 60) { console.error('엔화 시세 부족', rows.length); process.exit(1); }

let now = null;
try {
  const r = await fetch(`https://api.stock.naver.com/marketindex/exchange/${CODE}`, { headers: UA });
  const e = (await r.json()).exchangeInfo;
  if (e) now = { at: e.localTradedAt, base: num(e.closePrice), chg: num(e.fluctuations), chgPct: num(e.fluctuationsRatio), round: e.degreeCount || null };
} catch (e) { console.error('now', e.message); }

await mkdir(out, { recursive: true });
await writeFile(join(out, 'JPY.json'), JSON.stringify({ code: CODE, unit: '100엔', src: '네이버 증권(하나은행 고시)', updated: new Date().toISOString(), now, rows }));
console.log('JPY', rows.length, rows[0][0], '~', rows.at(-1).join(','), now && now.at);

// 시간 단위(2026-12-18): 네이버는 '오늘' 회차만 주므로 매번 받아 날짜별로 쌓는다 → JPYH.json
// days: { 'YYYY-MM-DD': [['HH:MM', 기준율], ...] } — 10분마다 그 칸의 마지막 회차, 최근 40일만
try {
  const HF = join(out, 'JPYH.json');
  let H = { days: {} };
  try { H = JSON.parse(await readFile(HF, 'utf8')); if (!H.days) H.days = {}; } catch {}
  const r = await fetch(`https://m.stock.naver.com/front-api/chart/pricesByPeriod?reutersCode=${CODE}&category=exchange&chartInfoType=marketindex&scriptChartType=day`, { headers: UA });
  const res = (await r.json()).result || {};
  const tb = String(res.tradeBaseAt || '');
  const pi = Array.isArray(res.priceInfos) ? res.priceInfos : [];
  if (/^\d{8}$/.test(tb) && pi.length) {
    const day = `${tb.slice(0, 4)}-${tb.slice(4, 6)}-${tb.slice(6)}`;
    const slot = new Map();
    for (const x of pi) {
      const t = String(x.localDateTime || ''), v = num(x.currentPrice);
      if (t.length < 12 || !v || t.slice(0, 8) !== tb) continue;
      const hh = t.slice(8, 10), mm = t.slice(10, 12);
      slot.set(hh + Math.floor(+mm / 10), [`${hh}:${mm}`, v]);
    }
    const pts = [...slot.values()].sort((a, b) => a[0] < b[0] ? -1 : 1);
    // 이미 받은 것보다 적으면(늦은 밤 조회 누락 등) 덮지 않는다
    if (pts.length >= (H.days[day] || []).length) H.days[day] = pts;
    const keep = Object.keys(H.days).sort().slice(-40);
    H.days = Object.fromEntries(keep.map(k => [k, H.days[k]]));
    H.updated = new Date().toISOString();
    await writeFile(HF, JSON.stringify(H));
    console.log('JPYH', day, pts.length, '칸 ·', keep.length, '일');
  }
} catch (e) { console.error('JPYH', e.message); }
