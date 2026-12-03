@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   《十二生肖 · 灵兽星河》可选本地服务器
echo   网页可直接双击 index.html 离线浏览；
echo   若需要 http:// 环境，可使用本服务器。
echo.
if not exist "server\ZodiacServer.class" (
  where javac >nul 2>nul
  if errorlevel 1 (
    echo   未检测到已编译服务器，且当前可能只安装了 JRE。
    echo   你仍可直接打开 index.html，所有功能均可离线使用。
    echo   如需服务器，请安装 JDK 8+ 后再次运行本文件。
    echo.
    pause
    exit /b 1
  )
  echo   正在编译本地服务器...
  javac -encoding UTF-8 -d server server\ZodiacServer.java
  if errorlevel 1 (
    echo   编译失败，请检查 JDK 环境。
    pause
    exit /b 1
  )
)
echo   正在启动 http://127.0.0.1:8080/ ...
start "" /b java -cp server ZodiacServer
timeout /t 2 >nul
start "" http://127.0.0.1:8080/
echo.
echo   服务器已启动。请保持本窗口开启，按 Ctrl+C 可停止。
echo   网页本身也可直接双击 index.html 离线浏览。
echo.
pause
