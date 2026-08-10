Set oW = CreateObject("WScript.Shell")
Dim py, script, cmd
py = "C:\Users\DT User\AppData\Local\Python\pythoncore-3.14-64\python.exe"
script = "C:\Users\DT User\HERMES\boot_all.py"
cmd = """" & py & """ """ & script & """"
oW.Run cmd, 0, False
Set oW = Nothing
