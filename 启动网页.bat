@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   《十二生肖 · 灵兽星河》
echo   正在打开离线网页...
echo.
start "" "%~dp0index.html"
echo   如果浏览器没有自动打开，请双击本文件夹中的 index.html。
timeout /t 3 >nul
