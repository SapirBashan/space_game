#!/bin/bash
set -e

# Extract version
VERSION=$(grep '__version__' /workspace/visual_diagnostic/radar_diagnostics/app/__init__.py | cut -d '"' -f 2)

echo "========================================"
echo " 🚀 Updating PSP Radar Diagnostics Builds (v$VERSION)"
echo "========================================"

echo ""
echo "[1/3] Updating Linux Build (PSP_Radar_Release)..."
cd /workspace/visual_diagnostic/radar_diagnostics
# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi
# Run PyInstaller for Linux using the spec file
pyinstaller PSP_Radar_Diagnostics.spec --noconfirm

# Copy the built Linux executable to the release folder
cp dist/PSP_Radar_Diagnostics /workspace/builds/PSP_Radar_Release/
# Copy the Operator Manual for the end-user
cp USER_GUIDE.md /workspace/builds/PSP_Radar_Release/

echo ""
echo "[2/3] Updating Windows Build Kit..."
# Clean the old app code inside the Windows Build Kit
rm -rf /workspace/builds/Windows_Build_Kit/radar_diagnostics
mkdir -p /workspace/builds/Windows_Build_Kit/radar_diagnostics
# Copy the latest code and manuals into the Windows Build Kit
cp -r /workspace/visual_diagnostic/radar_diagnostics/app /workspace/builds/Windows_Build_Kit/radar_diagnostics/
cp /workspace/visual_diagnostic/radar_diagnostics/run_app.py /workspace/builds/Windows_Build_Kit/radar_diagnostics/
cp /workspace/visual_diagnostic/radar_diagnostics/run_mock_server.py /workspace/builds/Windows_Build_Kit/radar_diagnostics/
cp /workspace/visual_diagnostic/radar_diagnostics/requirements.txt /workspace/builds/Windows_Build_Kit/radar_diagnostics/
cp /workspace/visual_diagnostic/radar_diagnostics/USER_GUIDE.md /workspace/builds/Windows_Build_Kit/

# The bat file should run INSIDE the radar_diagnostics folder where the code actually lives
cat << 'BAT' > /workspace/builds/Windows_Build_Kit/Build_Windows_Executables.bat
@echo off
cd /d "%~dp0\radar_diagnostics"
echo ===========================================================
echo  PSP Radar Diagnostics - Windows Executable Builder
echo ===========================================================
echo.
echo Checking for Python...
python --version >nul 2>&1
IF ERRORLEVEL 1 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python 3.10+ and check "Add Python to PATH".
    pause
    exit /b
)

echo.
echo [1/3] Installing Required Packages...
:: Use python -m pip to avoid PATH issues and add trusted-host to avoid SSL certificate errors on Windows
python -m pip install --trusted-host artifactory.gcp.elta.co.il -i https://artifactory.gcp.elta.co.il/artifactory/api/pypi/pypi.org/simple -r requirements.txt
python -m pip install --trusted-host artifactory.gcp.elta.co.il -i https://artifactory.gcp.elta.co.il/artifactory/api/pypi/pypi.org/simple pyinstaller

echo.
echo Finding nicegui package path...
FOR /F "tokens=*" %%i IN ('python -c "import nicegui, os; print(os.path.dirname(nicegui.__file__))"') DO SET NICEGUI_PATH=%%i

echo.
echo [2/3] Building Dashboard Executable...
:: Use python -m PyInstaller to bypass Windows PATH limitations
python -m PyInstaller --name "PSP_Radar_Diagnostics" --onefile --icon="app\static\icon.ico" ^
  --hidden-import fastapi --hidden-import uvicorn --hidden-import nicegui ^
  --add-data "%NICEGUI_PATH%;nicegui" ^
  --add-data "app\static;app\static" ^
  --add-data "app\game;app\game" ^
  run_app.py

echo.
echo [3/3] Building Mock Server Executable...
python -m PyInstaller --name "PSP_Radar_Mock_Server" --onefile --icon="app\static\server_icon.ico" run_mock_server.py

echo.
echo ===========================================================
echo  Finished. Check the text above for any ERROR messages!
echo ===========================================================
pause
BAT

echo ""
echo "[3/3] Zipping up new packages..."
cd /workspace/builds
rm -f PSP_Radar_Release*.tar.gz Windows_Build_Kit*.tar.gz
tar -czf PSP_Radar_Release_v${VERSION}.tar.gz PSP_Radar_Release
tar -czf Windows_Build_Kit_v${VERSION}.tar.gz Windows_Build_Kit

echo ""
echo "✅ Done! Your updated .tar.gz files are ready in /workspace/builds/"
