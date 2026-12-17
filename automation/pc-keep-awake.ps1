# 자동화 PC 계속 켜 두기 (2026-12-17 영업2팀 "계속 켜져 있게해주면 안되나요?")
# 자동화 PC(DESKTOP-7T08ABJ)의 automation 폴더에 이 파일과 saip-watch-stall.mjs·saip-watch-stall.vbs를 넣고
# 이 파일을 오른쪽 클릭 → "PowerShell에서 실행" (한 번만, 다시 실행해도 괜찮다)
# 하는 일
#  1) 전원 연결·배터리 모두 '절전·최대 절전 안 함' (화면만 꺼져도 된다 — 화면 끄기는 그대로)
#  2) 랜카드·USB가 전기 아끼려고 꺼지지 않게(네트워크가 끊기면 신호도 끊긴다)
#  3) 작업 스케줄러 Jarvis-Saip-Watch-Stall: 5분마다 saip-watch가 '프로세스는 있는데 30분 넘게 신호 없음'이면 끄고 다시 띄움
#  4) Jarvis-Saip-Watch-Guard(꺼지면 다시 띄우기)가 켜져 있는지 확인
# 자비스 [PC 끄기] 단추로 일부러 재우는 것은 그대로 된다.

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
  Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
  exit
}
$ok = @(); $bad = @()
function Step($name, [scriptblock]$b) { try { & $b; $script:ok += $name } catch { $script:bad += "$name — $($_.Exception.Message)" } }

Write-Host "`n== 1) 절전·최대 절전 끄기 ==" -ForegroundColor Cyan
Step "절전 안 함(전원·배터리)" {
  powercfg /change standby-timeout-ac 0
  powercfg /change standby-timeout-dc 0
  powercfg /change hibernate-timeout-ac 0
  powercfg /change hibernate-timeout-dc 0
  # 덮개를 닫아도(노트북) 아무것도 안 함
  powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0 2>$null | Out-Null
  powercfg /setdcvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0 2>$null | Out-Null
  # USB 선택적 절전 끄기
  powercfg /setacvalueindex SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0 2>$null | Out-Null
  powercfg /setactive SCHEME_CURRENT | Out-Null
}
powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE | Select-String '현재 AC|Current AC' | ForEach-Object { Write-Host "   $($_.Line.Trim())" }

Write-Host "== 2) 랜카드 절전 끄기 ==" -ForegroundColor Cyan
foreach ($a in (Get-NetAdapter -Physical -ErrorAction SilentlyContinue | Where-Object { $_.Status -eq 'Up' })) {
  Step "랜카드 계속 켜 두기($($a.Name))" { Set-NetAdapterPowerManagement -Name $a.Name -AllowComputerToTurnOffDevice Disabled -ErrorAction Stop }
}

Write-Host "== 3) 작업 스케줄러 Jarvis-Saip-Watch-Stall ==" -ForegroundColor Cyan
$vbs = Join-Path $PSScriptRoot 'saip-watch-stall.vbs'
$mjs = Join-Path $PSScriptRoot 'saip-watch-stall.mjs'
if (-not (Test-Path $vbs) -or -not (Test-Path $mjs)) { $bad += "saip-watch-stall.mjs·.vbs가 이 폴더($PSScriptRoot)에 없습니다 — 같이 넣고 다시 실행" }
elseif (-not (Test-Path (Join-Path $PSScriptRoot 'jarvis-rest.mjs'))) { $bad += "jarvis-rest.mjs가 이 폴더에 없습니다 — saip-watch가 있는 automation 폴더에서 실행해야 합니다" }
else {
  Step "멈춤 풀기 작업 등록(5분마다)" {
    $user = (Get-CimInstance Win32_ComputerSystem).UserName
    if (-not $user) { $user = "$env:USERDOMAIN\$env:USERNAME" }
    $act = New-ScheduledTaskAction -Execute 'wscript.exe' -Argument "`"$vbs`"" -WorkingDirectory $PSScriptRoot
    $trg = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
    $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 4)
    $pri = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName 'Jarvis-Saip-Watch-Stall' -Action $act -Trigger $trg -Settings $set -Principal $pri -Force | Out-Null
    Write-Host "   등록: 5분마다 · 사용자 $user"
  }
}

Write-Host "== 4) 워치독 확인 ==" -ForegroundColor Cyan
$g = Get-ScheduledTask -TaskName 'Jarvis-Saip-Watch-Guard' -ErrorAction SilentlyContinue
if (-not $g) { $bad += "Jarvis-Saip-Watch-Guard 작업이 없습니다 — saip-watch가 꺼지면 다시 띄울 것이 없습니다" }
elseif ($g.State -eq 'Disabled') { Step "워치독 다시 켜기" { Enable-ScheduledTask -TaskName 'Jarvis-Saip-Watch-Guard' | Out-Null } }
else { Write-Host "   Jarvis-Saip-Watch-Guard: $($g.State)" }
$off = Join-Path $PSScriptRoot 'logs\saip-watch.off'
if (Test-Path $off) { Write-Host "   ※ logs\saip-watch.off 파일이 있어 saip-watch를 일부러 꺼 둔 상태입니다 — 계속 켜 두려면 이 파일을 지우세요" -ForegroundColor Yellow }

Write-Host "`n== 결과 ==" -ForegroundColor Cyan
$ok | ForEach-Object { Write-Host "  ✓ $_" -ForegroundColor Green }
$bad | ForEach-Object { Write-Host "  ✗ $_" -ForegroundColor Red }
Write-Host "`n기록: logs\saip-watch-stall-날짜.log (멈춤을 보거나 다시 띄웠을 때만)"
Read-Host "`n엔터를 누르면 닫힙니다"
