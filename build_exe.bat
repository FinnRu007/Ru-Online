@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   Ru-Online - EXE Build
echo ============================================
echo Arbeitsordner: %cd%
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python wurde nicht gefunden.
    echo Bitte installiere Python von https://www.python.org/downloads/
    echo und setze beim Setup das Haekchen bei "Add Python to PATH".
    goto :ende_fehler
)
echo [OK] Python gefunden:
python --version

echo.
echo [1/3] Installiere Abhaengigkeiten (customtkinter, pyinstaller)...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo FEHLER: pip install ist fehlgeschlagen. Siehe Fehlermeldung oben.
    goto :ende_fehler
)
echo [OK] Abhaengigkeiten installiert.

echo.
echo [2/3] Erstelle die EXE mit PyInstaller...
python -m PyInstaller --noconfirm --onefile --windowed ^
    --name "Ru-Online" ^
    --icon "icon.ico" ^
    --add-data "icon.ico;." ^
    ru_online.py
if errorlevel 1 (
    echo.
    echo FEHLER: PyInstaller konnte die EXE nicht erstellen. Siehe oben.
    goto :ende_fehler
)

if not exist "dist\Ru-Online.exe" (
    echo.
    echo FEHLER: Build ist durchgelaufen, aber die EXE wurde nicht gefunden.
    goto :ende_fehler
)

echo.
echo [3/3] Fertig!
echo Die EXE-Datei liegt jetzt in: %cd%\dist\Ru-Online.exe
echo.
pause
exit /b 0

:ende_fehler
echo.
echo Build wurde ABGEBROCHEN. Bitte den Fehler oben lesen/beheben
echo und dieses Skript erneut ausfuehren.
pause
exit /b 1
