@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================================
echo   KiCad Git Backup - %CD%
echo ========================================================
echo.

:: Prüfen, ob überhaupt Änderungen vorhanden sind
git status -s
echo.
git status -s | findstr . >nul
if errorlevel 1 (
    echo [INFO] Keine Aenderungen zum Sichern gefunden.
    echo Hast du in KiCad schon mit Strg+S gespeichert?
    echo.
    pause
    exit /b
)

:: Commit-Nachricht abfragen
set /p "msg=Commit-Nachricht eingeben (leer = automatischer Zeitstempel): "
if "%msg%"=="" set "msg=KiCad Backup %date% %time:~0,5%"

echo.
echo [1/3] Dateien vormerken (git add)...
git add .

echo [2/3] Speicherpunkt erstellen (git commit)...
git commit -m "%msg%"
if errorlevel 1 (
    echo.
    echo [FEHLER] Commit fehlgeschlagen.
    pause
    exit /b
)

echo [3/3]  Auf Server hochladen   (git push)...
git push
echo [3/3B] Auf Server hochgeladen (git push)... Prüfe auf Fehler
pause
if errorlevel 1 (
    echo .
    echo [WARNUNG] Lokal gespeichert, aber Push fehlgeschlagen!
    echo (Pruefe Internetverbindung oder Remote-Einstellungen)
    pause
    exit /b
)
pause
echo  A ========================================================
echo .
echo ========================================================
echo   ERFOLGREICH GESICHERT UND HOCHGELADEN!
echo ========================================================
echo .
pause
