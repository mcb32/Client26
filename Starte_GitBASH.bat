
@REM @echo off
@REM  start "" "C:\Program Files\Git\git-bash.exe"

@REM  geht nicht wegen Das liegt an dem abschliessenden Backslash \ am Ende des Pfads (...Client_V01\").
@REM @echo ON
@REM start "" "C:\Program Files\Git\git-bash.exe" --cd="%~dp0"
@REM pause

@echo off
@echo "Starte Git Bash im ArbeitsDirectory"
@echo "***********************************"
cd /d "%~dp0"
start "" "C:\Program Files\Git\git-bash.exe" --cd=.
@REM pause

@REM Suche alle mögliche Pfade ab.
@REM @echo off
@REM cd /d "%~dp0"
@REM 
@REM if exist "C:\Program Files\Git\git-bash.exe" (
@REM     start "" "C:\Program Files\Git\git-bash.exe" --cd=.
@REM ) else if exist "%LOCALAPPDATA%\Programs\Git\git-bash.exe" (
@REM     start "" "%LOCALAPPDATA%\Programs\Git\git-bash.exe" --cd=.
@REM ) else if exist "C:\Program Files (x86)\Git\git-bash.exe" (
@REM     start "" "C:\Program Files (x86)\Git\git-bash.exe" --cd=.
@REM ) else (
@REM     echo Git Bash wurde nicht unter den Standardpfaden gefunden!
@REM     pause
)
