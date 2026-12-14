// 관심 종목 일봉 시세 수집 — GitHub Actions(trader-quotes.yml)가 평일 장중 30분마다 실행.
// 사용: node trader/fetch.mjs <출력 폴더>   (watch.json은 이 파일 옆)
// 출처: 네이버 증권 차트(fchart, 일봉 400개) → 안 되면 야후 파이낸스(.KS → .KQ)
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const out = process.argv[2] || join(here, 'data');
const UA = { 'User-Agent': 'Mozilla/5.0 (quotes collector)' };
const COUNT = 400;

async function naver(code) {
  const r = await fetch(`https://fchart.stock.naver.com/sise.nhn?symbol=${code}&timeframe=day&count=${COUNT}&requestType=0`, { headers: UA });
  if (!r.ok) throw new Error('naver ' + r.status);
  const xml = new TextDecoder('euc-kr').decode(await r.arrayBuffer());
  const name = (xml.match(/name="([^"]*)"/) || [])[1] || '';
  const bars = [...xml.matchAll(/data="(\d{8})\|([\d.]+)\|([\d.]+)\|([\d.]+)\|([\d.]+)\|(\d+)"/g)]
    .map(m => [`${m[1].slice(0, 4)}-${m[1].slice(4, 6)}-${m[1].slice(6)}`, +m[2], +m[3], +m[4], +m[5], +m[6]])
    .filter(b => b[4] > 0);
  if (bars.length < 30) throw new Error('naver: bars ' + bars.length);
  return { name, src: 'naver', bars };
}

async function yahoo(code) {
  for (const sfx of ['KS', 'KQ']) {
    const r = await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${code}.${sfx}?range=2y&interval=1d`, { headers: UA });
    if (!r.ok) continue;
    const j = (await r.json()).chart?.result?.[0];
    const q = j?.indicators?.quote?.[0];
    if (!j?.timestamp || !q) continue;
    const bars = j.timestamp.map((t, i) => {
      const d = new Date((t + 9 * 3600) * 1000).toISOString().slice(0, 10);
      return [d, q.open[i], q.high[i], q.low[i], q.close[i], q.volume[i] || 0];
    }).filter(b => b[4] > 0 && b[1] > 0).slice(-COUNT);
    if (bars.length >= 30) return { name: j.meta?.shortName || code, src: 'yahoo', bars };
  }
  throw new Error('yahoo: no data');
}

const watch = JSON.parse(await readFile(join(here, 'watch.json'), 'utf8'));
const codes = [...new Set((watch.codes || []).map(c => String(c).trim()).filter(c => /^[0-9A-Z]{6}$/.test(c)))];
await mkdir(out, { recursive: true });
const updated = new Date().toISOString();
const list = [];
let fail = 0;
for (const code of codes) {
  let res = null, err = '';
  for (const f of [naver, yahoo]) {
    try { res = await f(code); break; } catch (e) { err += e.message + '; '; }
  }
  if (!res) { fail++; console.error(code, 'FAIL', err); list.push({ code, error: err.trim() }); continue; }
  const b = res.bars, last = b.at(-1), prev = b.at(-2) || last;
  await writeFile(join(out, `${code}.json`), JSON.stringify({ code, name: res.name, src: res.src, updated, bars: b }));
  list.push({ code, name: res.name, last: last[4], date: last[0], chg: +(last[4] / prev[4] - 1).toFixed(5) });
  console.log(code, res.name, res.src, b.length, last.join(','));
  await new Promise(r => setTimeout(r, 300));
}
await writeFile(join(out, 'index.json'), JSON.stringify({ updated, list }, null, 1));
if (fail === codes.length) { console.error('모든 종목 실패'); process.exit(1); }
