from typing import Any
import httpx

from app.core.config import get_settings


class DeviceFarmerSTFClient:
    """
    DeviceFarmer STF REST API 客户端。
    对照 vendor/stf/lib/units/api/controllers/{devices,user}.ts 实现完整设备生命周期：
    - 查询设备列表与单机详情
    - 占用设备 (POST /api/v1/user/devices)
    - 开启远程 ADB 调试通道 (POST /api/v1/user/devices/{serial}/remoteConnect)
    - 关闭远程通道并释放设备 (DELETE /api/v1/user/devices/{serial})
    """

    def __init__(self) -> None:
        settings = get_settings()
        self._base_url = settings.stf_base_url.rstrip("/")
        self._token = settings.stf_api_token

    @property
    def is_configured(self) -> bool:
        return bool(self._base_url and self._token)

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def build_control_url(self, serial: str) -> str:
        return f"{self._base_url}/#!/control/{serial}"

    def _not_configured(self) -> dict[str, Any]:
        return {
            "ok": False,
            "connected": False,
            "message": "STF_API_TOKEN 未配置，请在 .env 中配置 DeviceFarmer STF 访问令牌。",
        }

    async def fetch_devices(self) -> dict[str, Any]:
        if not self._token:
            return {**self._not_configured(), "devices": []}
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(f"{self._base_url}/api/v1/devices", headers=self._headers())
                resp.raise_for_status()
                data = resp.json()
                return {"ok": True, "connected": True, "devices": data.get("devices", [])}
        except Exception as exc:
            return {"ok": False, "connected": False, "message": str(exc), "devices": []}

    async def get_device(self, serial: str) -> dict[str, Any]:
        if not self._token:
            return self._not_configured()
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(f"{self._base_url}/api/v1/devices/{serial}", headers=self._headers())
                resp.raise_for_status()
                data = resp.json()
                return {"ok": True, "device": data.get("device")}
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

    async def claim_device(self, serial: str, timeout_ms: int = 900_000) -> dict[str, Any]:
        """向 STF 申请独占控制某台设备（避免人工与自动化并发冲突）。"""
        if not self._token:
            return self._not_configured()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self._base_url}/api/v1/user/devices",
                    headers=self._headers(),
                    json={"serial": serial, "timeout": timeout_ms},
                )
                resp.raise_for_status()
                return {"ok": True, "data": resp.json()}
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

    async def remote_connect(self, serial: str) -> dict[str, Any]:
        """
        为已占用的 STF 设备开启远程 ADB 连接，返回 remoteConnectUrl（如 192.168.1.10:7401），
        供 uiautomator2.connect(remoteConnectUrl) 直接执行控件级自动化。
        """
        if not self._token:
            return self._not_configured()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self._base_url}/api/v1/user/devices/{serial}/remoteConnect",
                    headers=self._headers(),
                )
                resp.raise_for_status()
                data = resp.json()
                return {
                    "ok": bool(data.get("success", True)),
                    "remote_connect_url": data.get("remoteConnectUrl", ""),
                    "data": data,
                }
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

    async def remote_disconnect(self, serial: str) -> dict[str, Any]:
        if not self._token:
            return self._not_configured()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.delete(
                    f"{self._base_url}/api/v1/user/devices/{serial}/remoteConnect",
                    headers=self._headers(),
                )
                resp.raise_for_status()
                return {"ok": True, "data": resp.json()}
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

    async def release_device(self, serial: str) -> dict[str, Any]:
        """释放 STF 设备归还给设备池。"""
        if not self._token:
            return self._not_configured()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.delete(
                    f"{self._base_url}/api/v1/user/devices/{serial}",
                    headers=self._headers(),
                )
                resp.raise_for_status()
                return {"ok": True, "data": resp.json()}
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

    def claim_and_remote_connect_sync(self, serial: str) -> dict[str, Any]:
        """供同步 Worker 线程调用：申请 STF 设备并获取远程 ADB 地址。"""
        if not self._token:
            return self._not_configured()
        try:
            with httpx.Client(timeout=10.0) as client:
                r1 = client.post(
                    f"{self._base_url}/api/v1/user/devices",
                    headers=self._headers(),
                    json={"serial": serial, "timeout": 600_000},
                )
                r1.raise_for_status()
                r2 = client.post(
                    f"{self._base_url}/api/v1/user/devices/{serial}/remoteConnect",
                    headers=self._headers(),
                )
                r2.raise_for_status()
                data = r2.json()
                return {
                    "ok": bool(data.get("success", True)),
                    "remote_connect_url": data.get("remoteConnectUrl", ""),
                }
        except Exception as exc:
            return {"ok": False, "message": str(exc)}

    def release_device_sync(self, serial: str) -> None:
        if not self._token:
            return
        try:
            with httpx.Client(timeout=8.0) as client:
                client.delete(
                    f"{self._base_url}/api/v1/user/devices/{serial}/remoteConnect",
                    headers=self._headers(),
                )
                client.delete(
                    f"{self._base_url}/api/v1/user/devices/{serial}",
                    headers=self._headers(),
                )
        except Exception:
            pass


stf_client = DeviceFarmerSTFClient()
