Set WshShell = CreateObject("WScript.Shell")
strStartup = WshShell.SpecialFolders("Startup")
strScriptPath = WScript.ScriptFullName
strShortcutPath = strStartup & "\RestReminder.lnk"

Set oShellLink = WshShell.CreateShortcut(strShortcutPath)
oShellLink.TargetPath = "pythonw.exe"
oShellLink.Arguments = """" & strScriptPath & "\rest_reminder.py"""
oShellLink.WorkingDirectory = strScriptPath
oShellLink.Description = "Rest Reminder Auto Start"
oShellLink.WindowStyle = 1
oShellLink.Save

MsgBox "Auto-start shortcut created successfully!" & vbCrLf & vbCrLf & "Path: " & strShortcutPath, vbInformation, "Rest Reminder"
