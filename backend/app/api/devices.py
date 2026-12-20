from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.device import Device
from app.schemas import BatchActionRequest, DeviceCreate, DeviceOut, DeviceUpdate
from app.services.adb_service import adb_service
from app.services.scrcpy_service import scrcpy_service
from app.services.stf_client import stf_client
from app.services.uiautomator_service import uiautomator_service

router = APIRouter(prefix="/devices", tags=["设备集群与群控 (STF + uiautomator2)"])


class RpaStepsRequest(BaseModel):
    steps: list[dict[str, Any]] = Field(default_factory=list)
    use_stf: bool = False


class WifiConnectRequest(BaseModel):
    address: str = Field(..., examples=["192.168.3.38:37173"])
    pair_address: str = ""
    pair_code: str = ""


@router.get("", response_model=list[DeviceOut])
def list_devices(market_group: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Device)
    if market_group:
        query = query.filter(Device.market_group == market_group)
    return query.order_by(Device.id.desc()).all()


@router.post("", response_model=DeviceOut)
def create_device(body: DeviceCreate, db: Session = Depends(get_db)):
    exists = db.query(Device).filter(Device.serial == body.serial).first()
    if exists:
        raise HTTPException(status_code=400, detail="Device serial already exists")
    device = Device(
        **body.model_dump(),
        stf_url=stf_client.build_control_url(body.serial),
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


@router.patch("/{device_id}", response_model=DeviceOut)
def update_device(device_id: int, body: DeviceUpdate, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    for k, v in body.model_dump(exclude_none=True).items():
        setattr(device, k, v)
    db.commit()
    db.refresh(device)
    return device


@router.delete("/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    db.delete(device)
    db.commit()
    return {"deleted": True, "id": device_id}


@router.post("/scan-adb")
def scan_adb_devices(db: Session = Depends(get_db)):
    """扫描本机 ADB 已连接的实体安卓手机并同步入库。"""
    debug = adb_service.list_devices_with_debug()
    discovered = debug["devices"]
    synced = 0
    for item in discovered:
        dev = db.query(Device).filter(Device.serial == item["serial"]).first()
        if dev:
            dev.status = item["status"]
            dev.model = item["model"]
            dev.connection_type = item["connection_type"]
            if ":" in item["serial"] and not dev.lan_ip:
                dev.lan_ip = item["serial"].split(":", 1)[0]
        else:
            dev = Device(
                serial=item["serial"],
                name=f"手机-{item['model']}-{item['serial'][-4:]}",
                model=item["model"],
                status=item["status"],
                connection_type=item["connection_type"],
                lan_ip=item["serial"].split(":", 1)[0] if ":" in item["serial"] else "",
                stf_url=stf_client.build_control_url(item["serial"]),
            )
            db.add(dev)
        synced += 1
    db.commit()
    return {
        "adb_available": adb_service.is_available,
        "adb_bin": debug["adb_bin"],
        "discovered": len(discovered),
        "synced": synced,
        "raw_stdout": debug["raw_stdout"],
        "raw_stderr": debug["raw_stderr"],
    }


@router.post("/adb-connect")
def adb_connect_wifi(body: WifiConnectRequest, db: Session = Depends(get_db)):
    """在后台直接执行 adb pair（可选）+ adb connect 无线连接并同步入库。"""
    pair_output = ""
    if body.pair_address and body.pair_code:
        pair_res = adb_service.pair_wifi(body.pair_address, body.pair_code)
        pair_output = pair_res.stdout or pair_res.stderr
    conn_res = adb_service.connect_wifi(body.address)
    scan_res = scan_adb_devices(db)
    return {
        "ok": conn_res.ok and ("connected" in (conn_res.stdout or "").lower()),
        "pair_output": pair_output,
        "connect_output": conn_res.stdout or conn_res.stderr,
        "scan": scan_res,
    }


@router.post("/sync-stf")
async def sync_stf_devices(db: Session = Depends(get_db)):
    """从 DeviceFarmer STF 同步设备集群（型号、安卓版本、电量、在线状态、控屏 URL）到本地数据库。"""
    res = await stf_client.fetch_devices()
    if not res.get("connected"):
        return {**res, "synced": 0}

    synced = 0
    for item in res.get("devices", []):
        serial = item.get("serial")
        if not serial:
            continue
        present = bool(item.get("present"))
        ready = bool(item.get("ready"))
        using = bool(item.get("using"))
        status = "busy" if using else ("online" if (present and ready) else "offline")
        battery = item.get("battery") or {}
        level = int(battery.get("level", 100)) if isinstance(battery, dict) else 100
        temp = int(battery.get("temp", 30)) if isinstance(battery, dict) else 30

        dev = db.query(Device).filter(Device.serial == serial).first()
        if dev:
            dev.status = status
            dev.model = item.get("model") or dev.model
            dev.android_version = str(item.get("version") or dev.android_version)
            dev.battery_level = level
            dev.temperature = temp
            dev.stf_url = stf_client.build_control_url(serial)
        else:
            dev = Device(
                serial=serial,
                name=item.get("marketName") or f"STF-{serial[-4:]}",
                model=item.get("model") or "Android",
                android_version=str(item.get("version") or ""),
                status=status,
                battery_level=level,
                temperature=temp,
                stf_url=stf_client.build_control_url(serial),
            )
            db.add(dev)
        synced += 1
    db.commit()
    return {"ok": True, "connected": True, "synced": synced, "total": len(res.get("devices", []))}


@router.post("/{serial}/stf/claim")
async def claim_stf_device(serial: str):
    """在 DeviceFarmer STF 中占用设备并开启远程 ADB 连接通道，返回 remote_connect_url。"""
    claim_res = await stf_client.claim_device(serial)
    if not claim_res.get("ok"):
        return claim_res
    conn_res = await stf_client.remote_connect(serial)
    return {"ok": conn_res.get("ok", False), "serial": serial, "remote_connect_url": conn_res.get("remote_connect_url", ""), "detail": conn_res}


@router.post("/{serial}/stf/release")
async def release_stf_device(serial: str):
    """关闭 STF 远程 ADB 并释放设备归还设备池。"""
    await stf_client.remote_disconnect(serial)
    return await stf_client.release_device(serial)


@router.get("/{serial}/u2/info")
def get_u2_info(serial: str):
    """通过 uiautomator2 获取设备实时详情与当前前台应用。"""
    return uiautomator_service.get_device_info(serial)


@router.get("/{serial}/u2/screenshot")
def get_u2_screenshot(serial: str):
    """通过 uiautomator2 获取实时截屏（Base64 PNG），用于后台画面预览。"""
    return uiautomator_service.screenshot_base64(serial)


@router.get("/{serial}/u2/hierarchy")
def get_u2_hierarchy(serial: str):
    """通过 uiautomator2 导出当前页面控件 XML 层级（辅助编写 RPA 脚本）。"""
    return uiautomator_service.dump_hierarchy(serial)


@router.post("/{serial}/u2/run-steps")
async def run_u2_steps(serial: str, body: RpaStepsRequest):
    """在指定设备上直接执行 uiautomator2 控件级 RPA 步骤序列（可选经由 STF remoteConnect 桥接）。"""
    target = serial
    claimed = False
    if body.use_stf:
        claim_res = await stf_client.claim_device(serial)
        if not claim_res.get("ok"):
            return claim_res
        conn_res = await stf_client.remote_connect(serial)
        if not conn_res.get("ok") or not conn_res.get("remote_connect_url"):
            await stf_client.release_device(serial)
            return conn_res
        target = conn_res["remote_connect_url"]
        claimed = True

    try:
        return uiautomator_service.run_custom_steps(target, body.steps)
    finally:
        if claimed:
            await stf_client.remote_disconnect(serial)
            await stf_client.release_device(serial)


@router.post("/batch-action")
def batch_execute_action(body: BatchActionRequest):
    """同步群控快捷入口：优先通过 uiautomator2 执行，若不可用则回退 ADB。"""
    results = []
    for serial in body.serials:
        if uiautomator_service.is_available:
            results.append(uiautomator_service.execute_action(serial, body.action, body.params))
        else:
            res = adb_service.execute_action(serial, body.action, body.params)
            results.append({"serial": serial, "ok": res.ok, "stdout": res.stdout, "stderr": res.stderr})
    return {"action": body.action, "engine": "uiautomator2" if uiautomator_service.is_available else "adb", "results": results}


@router.post("/{serial}/scrcpy/start")
def start_scrcpy(serial: str):
    return scrcpy_service.start_mirror(serial)


@router.post("/{serial}/scrcpy/stop")
def stop_scrcpy(serial: str):
    return scrcpy_service.stop_mirror(serial)
