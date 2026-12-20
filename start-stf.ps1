# 启动 DeviceFarmer STF（Windows 宿主机 ADB 监听 0.0.0.0:5037 + Docker STF）
$adb = "C:\Users\86137\Desktop\tiktok-control\backend\.venv\Lib\site-packages\adbutils\binaries\adb.exe"

Write-Host "1/2 重启宿主机 ADB 并开启全网卡监听 (0.0.0.0:5037)，供 STF 容器访问..." -ForegroundColor Cyan
& $adb kill-server
& $adb -a -P 5037 start-server
& $adb devices -l

Write-Host "2/2 启动 DeviceFarmer STF 容器 (http://localhost:7100)..." -ForegroundColor Cyan
docker compose -f infra/stf/docker-compose.stf.yml up -d
docker compose -f infra/stf/docker-compose.stf.yml ps
