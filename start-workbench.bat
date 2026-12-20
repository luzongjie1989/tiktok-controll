@echo off
chcp 65001 >nul
setlocal
set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

echo ==================================================
echo   一键启动 TikTok 群控工作台 (FastAPI + Vue3 + ADB)
echo ==================================================

echo [1/3] 正在启动宿主机 ADB 服务 (0.0.0.0:5037，供 STF 容器共享)...
start "TikTok-ADB-Server" cmd /k "cd /d "%ROOT%" && set HTTP_PROXY=&& set HTTPS_PROXY=&& set ALL_PROXY=&& set NO_PROXY=127.0.0.1,localhost,192.168.0.0/16,10.0.0.0/8 && "%ROOT%\backend\.venv\Lib\site-packages\adbutils\binaries\adb.exe" -a -P 5037 nodaemon server"

echo [2/3] 正在启动 FastAPI 后端 (http://localhost:8000，已禁用代理干扰)...
start "TikTok-Backend-FastAPI" cmd /k "cd /d "%ROOT%" && set HTTP_PROXY=&& set HTTPS_PROXY=&& set ALL_PROXY=&& set NO_PROXY=127.0.0.1,localhost,192.168.0.0/16,10.0.0.0/8 && "%ROOT%\backend\.venv\Scripts\uvicorn.exe" app.main:app --app-dir backend --reload --host 0.0.0.0 --port 8000"

echo [3/3] 正在启动 Vue3 工作台 (http://localhost:5173)...
start "TikTok-Frontend-Vue3" cmd /k "cd /d "%ROOT%\frontend" && npm run dev"

timeout /t 3 /nobreak >nul
start "" "http://localhost:5173/devices"

echo.
echo 启动完成！
echo   - 工作台地址: http://localhost:5173/devices
echo   - 后端文档  : http://localhost:8000/docs
echo   - STF 控屏  : http://localhost:7100
echo.
pause
