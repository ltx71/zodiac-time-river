@echo off
chcp 65001 >nul
cd /d "C:\Users\luo15\Desktop\罗天祥 张绍康的小组作业"
set "PY=C:\Users\luo15\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
set "NODE=C:\Users\luo15\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
if not exist "%PY%" set "PY=python"
if not exist "%NODE%" set "NODE=node"
echo ===== 静态结构验收 =====
"%PY%" tools\validate.py
echo.
echo ===== 关键交互验收 =====
"%NODE%" tools\interaction-test.js
echo.
pause
