# 一键启动 TikTok 群控工作台（在宿主机运行，共享本机 ADB 与浏览器网络）
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "1/2 正在启动 FastAPI 后端 (http://localhost:8000，已禁用代理干扰)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root'; `$env:HTTP_PROXY=''; `$env:HTTPS_PROXY=''; `$env:ALL_PROXY=''; `$env:NO_PROXY='127.0.0.1,localhost,192.168.0.0/16,10.0.0.0/8'; .\backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --host 0.0.0.0 --port 8000"

Write-Host "2/2 正在启动 Vue3 工作台 (http://localhost:5173)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\frontend'; npm run dev"

Start-Sleep -Seconds 3
Start-Process "http://localhost:5173/devices"
Write-Host "启动完成！请在打开的页面点击「扫描本机 ADB 设备」同步你的 Pixel 2 XL。" -ForegroundColor Green
