import os
import shutil
import subprocess
from dataclasses import dataclass
from typing import Any

from app.core.config import get_settings


@dataclass
class AdbResult:
    ok: bool
    stdout: str
    stderr: str


class AdbService:
    """
    ADB 底层设备通信封装。
    优先使用系统 PATH 中的 adb；若未安装，自动回退到 adbutils 内置的 adb 可执行文件。
    """

    def __init__(self) -> None:
        self._configured_adb = get_settings().adb_bin

    def _resolve_adb_bin(self) -> str | None:
        found = shutil.which(self._configured_adb)
        if found:
            return found
        try:
            from adbutils import adb_path  # type: ignore

            return adb_path()
        except Exception:
            return None

    @property
    def is_available(self) -> bool:
        return self._resolve_adb_bin() is not None

    def _run(self, args: list[str], timeout: int = 15) -> AdbResult:
        adb_bin = self._resolve_adb_bin()
        if not adb_bin:
            return AdbResult(ok=False, stdout="", stderr="ADB binary not found (system PATH & adbutils)")
        try:
            clean_env = {
                k: v
                for k, v in os.environ.items()
                if k.lower() not in {"http_proxy", "https_proxy", "all_proxy"}
            }
            clean_env["NO_PROXY"] = "127.0.0.1,localhost,192.168.0.0/16,10.0.0.0/8"
            proc = subprocess.run(
                [adb_bin, *args],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
                env=clean_env,
            )
            return AdbResult(ok=proc.returncode == 0, stdout=proc.stdout.strip(), stderr=proc.stderr.strip())
        except Exception as exc:
            return AdbResult(ok=False, stdout="", stderr=str(exc))

    def list_devices_with_debug(self) -> dict[str, Any]:
        adb_bin = self._resolve_adb_bin() or ""
        res = self._run(["devices", "-l"])
        devices: list[dict[str, str]] = []
        if res.ok:
            for line in res.stdout.splitlines():
                line = line.strip()
                if not line or line.startswith("List of devices") or line.startswith("*"):
                    continue
                parts = line.split()
                if len(parts) < 2:
                    continue
                serial, state = parts[0], parts[1]
                meta = dict(item.split(":", 1) for item in parts[2:] if ":" in item)
                devices.append(
                    {
                        "serial": serial,
                        "status": "online" if state == "device" else state,
                        "model": meta.get("model", "Android"),
                        "connection_type": "wifi" if ":" in serial else "usb",
                    }
                )
        return {
            "adb_bin": adb_bin,
            "ok": res.ok,
            "raw_stdout": res.stdout,
            "raw_stderr": res.stderr,
            "devices": devices,
        }

    def list_devices(self) -> list[dict[str, str]]:
        return self.list_devices_with_debug()["devices"]

    def pair_wifi(self, pair_address: str, pair_code: str) -> AdbResult:
        return self._run(["pair", pair_address.strip(), pair_code.strip()], timeout=20)

    def connect_wifi(self, address: str) -> AdbResult:
        return self._run(["connect", address.strip()], timeout=15)

    def execute_action(self, serial: str, action: str, params: dict[str, Any]) -> AdbResult:
        if action == "tap":
            x, y = int(params.get("x", 500)), int(params.get("y", 500))
            return self._run(["-s", serial, "shell", "input", "tap", str(x), str(y)])
        if action == "swipe":
            x1, y1 = int(params.get("x1", 500)), int(params.get("y1", 1500))
            x2, y2 = int(params.get("x2", 500)), int(params.get("y2", 500))
            dur = int(params.get("duration_ms", 300))
            return self._run(["-s", serial, "shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), str(dur)])
        if action == "input_text":
            text = str(params.get("text", "")).replace(" ", "%s")
            return self._run(["-s", serial, "shell", "input", "text", text])
        if action == "open_app":
            pkg = str(params.get("package", "com.zhiliaoapp.musically"))
            return self._run(["-s", serial, "shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"])
        if action == "home":
            return self._run(["-s", serial, "shell", "input", "keyevent", "3"])
        if action == "screenshot":
            remote_path = str(params.get("remote_path", "/sdcard/tiktok_ctrl_screen.png"))
            return self._run(["-s", serial, "shell", "screencap", "-p", remote_path])
        if action == "install_apk":
            apk_path = str(params.get("apk_path", ""))
            return self._run(["-s", serial, "install", "-r", apk_path], timeout=120)
        return AdbResult(ok=False, stdout="", stderr=f"Unsupported action: {action}")


adb_service = AdbService()
