// 종목 이름 목록 — 자비스 📈 주식 탭의 종목 검색기(이름 치면 나오기)가 읽는다(docs/kstock.md).
// 사용: node trader/stocks.mjs <출력 폴더> → <출력 폴더>/stocks.json  {updated, n, s:[[코드,이름,"P"|"Q"],…]}
// 하루 한 번만 새로 받는다(같은 날 이미 받았으면 건너뜀). 실패하면 지난 stocks.json이 남는다.
// 출처: 네이버 증권 모바일 공개 주소 /api/stocks/marketValue/{KOSPI|KOSDAQ} (비공식, pageSize는 100까지).
// 브라우저에서 바로 네이버 검색을 부르면 막혀서(CORS·403) 이렇게 미리 받아 둔다.
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { join } from 'node:path';

const out = process.argv[2] || 'out/trader';
const file = join(out, 'stocks.json');
const H = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36', 'Referer': 'https://m.stock.naver.com/' };
const kstDay = d => new Date(d.getTime() + 9 * 3600e3).toISOString().slice(0, 10);

let prev = null;
try { prev = JSON.parse(await readFile(file, 'utf8')); } catch {}
if (prev && prev.n > 2000 && kstDay(new Date(prev.updated)) === kstDay(new Date()) && !process.env.FORCE) {
  console.log(`stocks.json 오늘 이미 받음(${prev.n}개) — 건너뜀`);
  process.exit(0);
}

const s = [], seen = new Set();
for (const [mkt, tag] of [['KOSPI', 'P'], ['KOSDAQ', 'Q']]) {
  for (let page = 1; page <= 60; page++) {
    const r = await fetch(`https://m.stock.naver.com/api/stocks/marketValue/${mkt}?page=${page}&pageSize=100`, { headers: H });
    if (!r.ok) throw new Error(`${mkt} ${page}쪽 ${r.status}`);
    const j = await r.json();
    const list = j.stocks || [];
    for (const x of list) {
      if (!x.itemCode || seen.has(x.itemCode)) continue;
      seen.add(x.itemCode);
      s.push([x.itemCode, x.stockName, tag]);
    }
    if (list.length < 100 || page * 100 >= (j.totalCount || 0)) break;
    await new Promise(r => setTimeout(r, 150));
  }
}
if (s.length < 2000) throw new Error(`종목이 너무 적음(${s.length}) — 지난 목록 유지`);
await mkdir(out, { recursive: true });
await writeFile(file, JSON.stringify({ updated: new Date().toISOString(), n: s.length, s }));
console.log(`stocks.json ${s.length}개`);
