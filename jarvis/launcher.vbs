' JARVIS dashboard auto-launcher (hidden). Runs at Windows login.
' If the server is already up, the bind fails gracefully and we exit.
Set oW = CreateObject("WScript.Shell")
Dim py, dir, cmd
py = "C:\Users\DT User\AppData\Roaming\uv\python\cpython-3.11.15-windows-x86_64-none\python.exe"
dir = "C:\Users\DT User\HERMES\jarvis"
cmd = """" & py & """ """ & dir & "\server.py"""
oW.Run cmd, 0, False
Set oW = Nothing
