@echo off
cd /d "%~dp0"
set PYCMD=py -3
where python >nul 2>nul
if %errorlevel%==0 set PYCMD=python
echo 正在构建最新 Orbit 静态页面...
%PYCMD% build.py
if errorlevel 1 (
  echo 构建失败，请检查 Python 3 是否已安装。
  pause
  exit /b 1
)
start "" "http://localhost:8765/"
%PYCMD% -m http.server 8765
pause
