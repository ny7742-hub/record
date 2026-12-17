' 창 없이 saip-watch-stall.mjs 실행 (작업 스케줄러 Jarvis-Saip-Watch-Stall, 5분마다)
Set sh = CreateObject("WScript.Shell")
d = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = d
sh.Run "cmd /c node """ & d & "\saip-watch-stall.mjs"" >> """ & d & "\logs\saip-watch-stall-err.log"" 2>&1", 0, False
