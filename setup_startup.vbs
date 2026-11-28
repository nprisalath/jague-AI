Set WshShell = CreateObject("WScript.Shell")
strStartup = WshShell.SpecialFolders("Startup")
strShortcut = strStartup & "\JarvisCyberUI.lnk"

Set oShortcut = WshShell.CreateShortcut(strShortcut)
oShortcut.TargetPath = "c:\Users\MOHAMMED RISSALATH\Desktop\jague-AI\run_jarvis_silent.vbs"
oShortcut.WorkingDirectory = "c:\Users\MOHAMMED RISSALATH\Desktop\jague-AI"
oShortcut.Save

' Remove old tray shortcut if it exists
Set fso = CreateObject("Scripting.FileSystemObject")
oldPath = strStartup & "\tray - Shortcut.lnk"
If fso.FileExists(oldPath) Then
    fso.DeleteFile oldPath
End If
