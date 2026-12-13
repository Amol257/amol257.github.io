Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c uv run ""C:\Users\acer\Desktop\Antigravity\amol257.github.io\resume\sync_weekly_resume.py"" --auto > ""C:\Users\acer\Desktop\Antigravity\amol257.github.io\resume\weekly_sync.log"" 2>&1", 0, False
