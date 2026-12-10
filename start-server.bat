@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Serving this folder at http://127.0.0.1:8818/  (Ctrl+C to stop)
python -m http.server 8818 --bind 127.0.0.1
if errorlevel 1 (
  echo.
  echo Python not found in PATH. Install Python, or use: npx serve .
  pause
)
