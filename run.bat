@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
if not defined COFFEE_BOT_RUN_ARGS set "COFFEE_BOT_RUN_ARGS=%*"

whoami /groups | findstr /C:"S-1-16-12288" >nul
if errorlevel 1 (
    echo 正在请求管理员权限，请在弹出的 UAC 窗口选择“是”...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Start-Process -FilePath '%~f0' -Verb RunAs } catch { Write-Host 'UAC elevation cancelled or failed.'; Start-Sleep -Seconds 3 }"
    exit /b
)

rem 默认使用 PATH 中的本机 python；如需指定，设置环境变量 PYTHON_EXE。
if not defined PYTHON_EXE set "PYTHON_EXE=python"

"%PYTHON_EXE%" -c "import sys" >nul 2>nul
if errorlevel 1 (
    echo [ERROR] 未找到可用的本机 Python。
    echo 请确认已安装 Python 3.10+ 并加入 PATH，
    echo 或设置环境变量 PYTHON_EXE 为 python.exe 的完整路径。
    pause
    exit /b 1
)

"%PYTHON_EXE%" main.py %COFFEE_BOT_RUN_ARGS%
set "RC=%ERRORLEVEL%"
echo.
echo 进程退出码：%RC%
pause
exit /b %RC%
