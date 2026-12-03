@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo ============================================================
echo   Eclipse Compiler for Java (ECJ) 3.21.0
echo   命令行 Java 编译器（不是图形化 IDE）
echo ============================================================
echo.
echo 本机 Java 为 JRE 1.8，没有 javac；本编译器用于编译本项目
echo 的可选本地服务器 ZodiacServer.java。
echo.
echo 基本用法：
echo   java -jar "%~dp0ecj-3.21.0.jar" -1.8 -encoding UTF-8 -d 输出目录 源文件.java
echo.
echo 本项目服务器编译示例（在项目根目录执行）：
echo   java -jar "%~dp0ecj-3.21.0.jar" -1.8 -encoding UTF-8 -d server server\ZodiacServer.java
echo.
echo 说明文件：%~dp0ECJ说明.txt
echo 编译器目录：%~dp0
echo.
echo 按任意键打开编译器所在文件夹...
pause >nul
start "" explorer.exe "%~dp0"
