# 자동화 PC 원격 켜기 설정 (2026-12-13 영업2팀 "켜기 누르면 바로 켜졌으면")
# 자동화 PC(DESKTOP-7T08ABJ)에서 한 번만 실행: 파일 오른쪽 클릭 → "PowerShell에서 실행"
# 하는 일
#  1) 절전 해제 타이머 허용(전원 연결·배터리) — 꺼져 있으면 잠든 PC가 스스로 깨지 못해 [☀ PC 켜기]가 안 먹는다
#  2) 작업 스케줄러 PC-Wake-Check: "컴퓨터 깨우기" 켜고 반복 간격 1분(전에는 5분)
#  3) 윈도우 업데이트가 로그인 중에 멋대로 재시작하지 않게
#  4) Wake-on-LAN 준비(랜카드 매직 패킷 켜기 · 빠른 시작 끄기) + MAC 주소 표시(공유기 원격 켜기에 씀)
#  5) pc-sleep-loop.ps1·pc-power.mjs 안에 5분 간격이 적혀 있으면 그 줄을 보여 준다(고치지는 않음)
# 다시 실행해도 괜찮다.

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
  Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
  exit
}
$ok = @(); $bad = @()
function Step($name, [scriptblock]$b) { try { & $b; $script:ok += $name } catch { $script:bad += "$name — $($_.Exception.Message)" } }

Write-Host "`n== 1) 절전 해제 타이머 허용 ==" -ForegroundColor Cyan
Step "절전 해제 타이머" {
  powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP RTCWAKE 1 | Out-Null
  powercfg /setdcvalueindex SCHEME_CURRENT SUB_SLEEP RTCWAKE 1 | Out-Null
  powercfg /setactive SCHEME_CURRENT | Out-Null
}

Write-Host "== 2) 작업 스케줄러 PC-Wake-Check ==" -ForegroundColor Cyan
$t = Get-ScheduledTask -TaskName 'PC-Wake-Check' -ErrorAction SilentlyContinue
if (-not $t) { $bad += "PC-Wake-Check 작업이 없습니다 — 이게 없으면 잠든 PC가 켜기 요청을 확인하지 못합니다(설치가 빠졌을 수 있음)" }
else {
  Step "PC-Wake-Check 깨우기·1분" {
    $t.Settings.WakeToRun = $true
    $t.Settings.DisallowStartIfOnBatteries = $false
    $t.Settings.StopIfGoingOnBatteries = $false
    foreach ($tr in $t.Triggers) { if ($tr.Repetition) { $tr.Repetition.Interval = 'PT1M' } }
    Set-ScheduledTask -InputObject $t | Out-Null
    $n = Get-ScheduledTask -TaskName 'PC-Wake-Check'
    Write-Host ("   깨우기: " + $n.Settings.WakeToRun + " · 간격: " + (($n.Triggers | ForEach-Object { $_.Repetition.Interval }) -join ', ') + " · 상태: " + $n.State)
    if (-not ($n.Triggers | Where-Object { $_.Repetition.Interval })) { Write-Host "   ※ 반복 트리거가 없습니다 — 간격은 아래 5)의 스크립트 안에서 정하는 것 같습니다" -ForegroundColor Yellow }
  }
}

Write-Host "== 3) 윈도우 업데이트 자동 재시작 막기 ==" -ForegroundColor Cyan
Step "업데이트 자동 재시작 막기" {
  $k = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'
  New-Item -Path $k -Force | Out-Null
  Set-ItemProperty -Path $k -Name NoAutoRebootWithLoggedOnUsers -Type DWord -Value 1
}

Write-Host "== 4) Wake-on-LAN 준비 ==" -ForegroundColor Cyan
Step "빠른 시작 끄기" { Set-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Power' -Name HiberbootEnabled -Type DWord -Value 0 }
$nics = Get-NetAdapter -Physical -ErrorAction SilentlyContinue | Where-Object { $_.Status -eq 'Up' -and $_.MediaType -eq '802.3' }
if (-not $nics) { $bad += "유선 랜이 연결돼 있지 않습니다 — Wake-on-LAN은 유선 랜에서만 됩니다" }
foreach ($a in $nics) {
  Step "랜카드 매직 패킷($($a.Name))" { Set-NetAdapterPowerManagement -Name $a.Name -WakeOnMagicPacket Enabled -ErrorAction Stop }
  Write-Host ("   랜카드: " + $a.InterfaceDescription + " · MAC 주소: " + $a.MacAddress) -ForegroundColor Green
}

Write-Host "== 5) 스크립트 안 5분 간격 찾기 ==" -ForegroundColor Cyan
$roots = @("$PSScriptRoot", "$env:USERPROFILE") | Select-Object -Unique
$files = foreach ($r in $roots) { Get-ChildItem -Path $r -Recurse -Depth 4 -Include 'pc-sleep-loop.ps1','pc-power.mjs','pc-wake-check.mjs' -ErrorAction SilentlyContinue }
$files = $files | Sort-Object FullName -Unique
if (-not $files) { Write-Host "   pc-sleep-loop.ps1·pc-power.mjs·pc-wake-check.mjs를 찾지 못했습니다" }
foreach ($f in $files) {
  Write-Host "   $($f.FullName)"
  Select-String -Path $f.FullName -Pattern 'PT5M|AddMinutes\(\s*5\s*\)|\b300\b|5\s*\*\s*60|300000|5분' | ForEach-Object { Write-Host ("     " + $_.LineNumber + ": " + $_.Line.Trim()) -ForegroundColor Yellow }
}

Write-Host "`n== 결과 ==" -ForegroundColor Cyan
$ok | ForEach-Object { Write-Host "  ✓ $_" -ForegroundColor Green }
$bad | ForEach-Object { Write-Host "  ✗ $_" -ForegroundColor Red }
Write-Host "`n남은 일(사람이 해야 함)"
Write-Host "  · 완전히 꺼진 PC도 켜려면 BIOS에서 Wake on LAN(또는 Power On By PCI-E) 켜기 — 재부팅 때 F2/Del"
Write-Host "  · 공유기 원격 PC 켜기에 위 MAC 주소 등록"
Write-Host "  · 노란 줄(5분 간격)이 보이면 그 숫자를 1분으로 고치기"
Read-Host "`n엔터를 누르면 닫힙니다"
