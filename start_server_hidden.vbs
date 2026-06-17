Set WshShell = CreateObject("WScript.Shell")
' Get the directory where this script is located
strPath = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
' Run the batch file hidden (0)
WshShell.Run chr(34) & strPath & "\start_server.bat" & Chr(34), 0
Set WshShell = Nothing
