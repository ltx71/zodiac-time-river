@echo off
chcp 65001 >nul
cd /d "C:\Users\luo15\Desktop\罗天祥 张绍康的小组作业"
set "PY=C:\Users\luo15\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=python"
echo 正在重新生成网页...
"%PY%" tools\build.py
if errorlevel 1 (
  echo 生成失败，请检查 Python 环境。
) else (
  echo 生成完成。
)
pause
