@echo off
chcp 65001 >nul
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
  python tools\sync_content.py
) else (
  py -3 tools\sync_content.py
)
if errorlevel 1 (
  echo.
  echo 同步失败，请把上面的错误发给维护者。
) else (
  echo.
  echo 同步完成：网站已重建并通过校验。
)
pause
