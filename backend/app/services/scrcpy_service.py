import shutil
import subprocess

from app.core.config import get_settings


class ScrcpyService:
    """scrcpy 低延迟投屏进程管理器（用于本地实体手机单控/预览）。"""

    def __init__(self) -> None:
        self._bin = get_settings().scrcpy_bin
        self._processes: dict[str, subprocess.Popen[bytes]] = {}

    @property
    def is_available(self) -> bool:
        return shutil.which(self._bin) is not None

    def start_mirror(self, serial: str, max_size: int = 720, bit_rate: str = "2M") -> dict[str, str | bool]:
        if not self.is_available:
            return {"ok": False, "message": f"scrcpy binary '{self._bin}' not found in PATH"}
        if serial in self._processes and self._processes[serial].poll() is None:
            return {"ok": True, "message": f"scrcpy already running for {serial}"}
        proc = subprocess.Popen(
            [
                self._bin,
                "-s",
                serial,
                "--max-size",
                str(max_size),
                "--video-bit-rate",
                bit_rate,
                "--window-title",
                f"TikTokCtrl - {serial}",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self._processes[serial] = proc
        return {"ok": True, "message": f"Started scrcpy for {serial} (pid={proc.pid})"}

    def stop_mirror(self, serial: str) -> dict[str, str | bool]:
        proc = self._processes.pop(serial, None)
        if proc and proc.poll() is None:
            proc.terminate()
            return {"ok": True, "message": f"Stopped scrcpy for {serial}"}
        return {"ok": False, "message": f"No active scrcpy session for {serial}"}


scrcpy_service = ScrcpyService()
