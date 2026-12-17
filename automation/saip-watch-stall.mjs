// 자동화 PC 멈춤 풀기 (2026-12-17 영업2팀 "계속 켜져 있게해주면 안되나요?")
// 12/17 12:05부터 saip-watch 프로세스는 살아 있는데 신호(ws/saipWatch.at)가 79분 넘게 멈춰 있었다.
// 워치독(saip-watch-guard.mjs)은 프로세스가 '없을 때만' 다시 띄우고 멈춘 것은 기록만 하므로 아무도 풀지 못했다.
// 이 스크립트는 작업 스케줄러 Jarvis-Saip-Watch-Stall(5분마다, pc-keep-awake.ps1이 등록)이 부른다:
//   신호가 STALL_MIN분 넘게 멈췄고, 이 스크립트가 직접 본 멈춤도 SEEN_MIN분 넘게 이어졌으면
//   saip-watch node 프로세스(자식 포함)를 끄고 saip-watch.vbs로 다시 띄운다.
// · 요청 받기(tick)는 작업 중에도 5초마다 따로 돌고, 남은 '처리중' 요청은 40분 뒤 '실패'로 정리되므로 30분 넘는 멈춤은 고장으로 본다.
// · SEEN_MIN은 PC가 절전에서 막 깨어났을 때(신호가 오래돼 보이지만 곧 다시 오는 때) 끄지 않으려고 둔다.
// · logs/saip-watch.off 가 있으면(일부러 꺼 둠) 아무것도 안 한다.
// 기록: logs/saip-watch-stall-날짜.log(무언가 했을 때) · logs/saip-watch-stall.state(처음 멈춤을 본 시각)
import fs from 'node:fs';
import path from 'node:path';
import { execSync, spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const STALL_MIN = 30, SEEN_MIN = 12;
const DIR = path.dirname(fileURLToPath(import.meta.url));
const LOGS = path.join(DIR, 'logs');
const STATE = path.join(LOGS, 'saip-watch-stall.state');
fs.mkdirSync(LOGS, { recursive: true });
const pad = n => String(n).padStart(2, '0');
const now = new Date();
const day = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
const log = m => { const s = `${now.toLocaleTimeString('ko-KR', { hour12: false })} ${m}`; console.log(s); fs.appendFileSync(path.join(LOGS, `saip-watch-stall-${day}.log`), s + '\n'); };
const clearState = () => { try { fs.unlinkSync(STATE); } catch {} };

if (fs.existsSync(path.join(LOGS, 'saip-watch.off'))) { clearState(); process.exit(0); }

// saip-watch.mjs를 돌리는 node 프로세스
function watchPids() {
  try {
    const out = execSync(`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \\"Name='node.exe'\\" | Where-Object { $_.CommandLine -match 'saip-watch\\.mjs' -and $_.CommandLine -notmatch 'saip-watch-(guard|stall)' } | ForEach-Object { $_.ProcessId }"`, { encoding: 'utf8', timeout: 60000 });
    return out.split(/\s+/).map(Number).filter(Boolean);
  } catch { return []; }
}

// 팀 공유 신호 읽기 — 자동화 PC의 jarvis-rest.mjs(팀원 토큰) 그대로
async function readSignal() {
  const R = await import(new URL('./jarvis-rest.mjs', import.meta.url).href);
  const tries = [
    () => R.wsRaw && R.wsRaw('GET', 'ws/saipWatch'),
    () => R.wsGet && R.wsGet('saipWatch'),
    () => R.getWs && R.getWs('saipWatch'),
  ];
  for (const t of tries) {
    try {
      let v = await t();
      if (typeof v === 'string') { try { v = JSON.parse(v); } catch {} }
      if (v && typeof v === 'object' && v.at) return v;
    } catch {}
  }
  throw new Error('jarvis-rest.mjs에서 ws/saipWatch를 읽지 못함(내보낸 함수: ' + Object.keys(R).join(',') + ')');
}

const pids = watchPids();
if (!pids.length) { clearState(); process.exit(0); }   // 프로세스가 없으면 워치독(guard)이 띄운다

let sig;
try { sig = await readSignal(); }
catch (e) { log('⚠ 신호를 읽지 못해 아무것도 안 함 — ' + e.message); process.exit(0); }

const ageMin = (Date.now() - new Date(sig.at).getTime()) / 60000;
if (!(ageMin > STALL_MIN)) { clearState(); process.exit(0); }

let first = 0;
try { first = +fs.readFileSync(STATE, 'utf8') || 0; } catch {}
if (!first) { fs.writeFileSync(STATE, String(Date.now())); log(`👀 신호가 ${Math.round(ageMin)}분 멈춤(프로세스 ${pids.join(',')} 있음) — ${SEEN_MIN}분 더 보고 그래도 멈춰 있으면 다시 띄움`); process.exit(0); }
if ((Date.now() - first) / 60000 < SEEN_MIN) process.exit(0);

log(`🔁 신호가 ${Math.round(ageMin)}분 멈춤(마지막 ${sig.at}${sig.busy ? ', 작업 중이었음' : ''}) — saip-watch 끄고 다시 띄움 (pid ${pids.join(',')})`);
for (const p of pids) { try { execSync(`taskkill /PID ${p} /T /F`, { stdio: 'ignore', timeout: 30000 }); } catch {} }
// 자물쇠는 saip-watch가 pid로 살았는지 보므로 그대로 둔다. 바로 다시 띄우고, 실패해도 워치독이 5분 안에 띄운다.
await new Promise(r => setTimeout(r, 5000));
const vbs = path.join(DIR, 'saip-watch.vbs');
if (fs.existsSync(vbs) && !watchPids().length) {
  spawn('wscript.exe', [vbs], { detached: true, stdio: 'ignore', cwd: DIR }).unref();
  log('▶ saip-watch.vbs로 다시 띄움');
} else log('▶ 워치독(Jarvis-Saip-Watch-Guard)이 다시 띄우기를 기다림');
clearState();
