# TikTok 跨境电商群控与矩阵运营平台

基于 **DeviceFarmer STF + uiautomator2** 作为基础设备管理与自动化底座，配合 **Vue3 + FastAPI + Redis** 搭建的多设备多账号运营管理平台：

```text
Vue3 管理后台 (Element Plus + Vite + TypeScript)
        │
Python FastAPI (REST API + WebSocket)
        │
Redis 任务调度 (队列生产 + 独立 Worker 消费，本地支持内存降级)
        │
┌───────┴───────┐
│               │
DeviceFarmer    业务管理
(STF REST API)  ├── 账号管理（多账号矩阵、设备绑定）
│               ├── 任务管理（同步群控、独立 RPA 任务）
ADB / remoteADB ├── 精选联盟（商品选品库、视频素材库）
│               └── 数据统计（日报录入、看板总览）
uiautomator2 + scrcpy
│
安卓实体手机设备集群（USB 控屏 + OpenWrt 一机一 IP WiFi 上网）
```

## 已下载的开源项目底座（`vendor/`）

- `vendor/stf`：[DeviceFarmer/stf](https://github.com/DeviceFarmer/stf) — 多台安卓手机 Web 集中管理、远程控屏、设备占用与 `remoteConnect` 远程 ADB 桥接。
- `vendor/uiautomator2`：[openatx/uiautomator2](https://github.com/openatx/uiautomator2) — Python 控件级安卓自动化引擎（按文本/XPath 定位、实时截屏、UI XML 层级导出）。
- `vendor/scrcpy`：[Genymobile/scrcpy](https://github.com/Genymobile/scrcpy) — 低延迟本地 USB/WiFi 投屏控制。

## DeviceFarmer STF + uiautomator2 协同流程

1. **设备同步**：调用 `POST /api/v1/devices/sync-stf` 从 DeviceFarmer STF 拉取设备列表、电量、安卓版本与控屏链接。
2. **人工远程控屏**：在管理后台点击「STF 控屏」直达 `http://<STF_HOST>:7100/#!/control/<serial>`。
3. **自动化桥接执行**：下发任务勾选「经由 STF 桥接」时，Worker 自动调用 STF `POST /api/v1/user/devices` 独占设备 → `remoteConnect` 获取远程 ADB 地址 → `uiautomator2.connect()` 执行控件级 RPA → 任务结束自动释放设备归还设备池。
4. **本地直连模式**：不经 STF 时，直接通过 `adbutils` / `uiautomator2` 控制本机 USB 或 WiFi ADB 手机。

## 快速启动（本地开发）

### 1. 启动后端 API
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
访问 Swagger 接口文档：`http://localhost:8000/docs`

### 2. 启动 Redis 任务调度 Worker（新终端）
```powershell
cd backend
.\.venv\Scripts\python.exe -m app.workers.runner
```

### 3. 启动 Vue3 管理后台（新终端）
```powershell
cd frontend
npm install
npm run dev
```
访问管理后台：`http://localhost:5173`
