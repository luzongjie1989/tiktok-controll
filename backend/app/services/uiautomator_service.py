import base64
import io
import time
from typing import Any


class UIAutomatorService:
    """
    基于 openatx/uiautomator2 的核心安卓设备自动化引擎。
    支持：
    1. 直连本机 USB/WiFi ADB 设备，或桥接 DeviceFarmer STF 的 remoteConnectUrl。
    2. 控件级操作（text/xpath 定位、应用启停、实时截屏、UI 层级导出）。
    3. 内置 TikTok 运营辅助 RPA 流程与自定义步骤编排（rpa_custom_steps）。
    """

    def __init__(self) -> None:
        try:
            import uiautomator2 as u2  # type: ignore

            self._u2 = u2
        except ImportError:
            self._u2 = None

        try:
            from adbutils import adb as adbutils_adb  # type: ignore

            self._adb = adbutils_adb
        except ImportError:
            self._adb = None

    @property
    def is_available(self) -> bool:
        return self._u2 is not None

    def connect(self, target: str):
        if self._u2 is None:
            raise RuntimeError("uiautomator2 未安装，请在 backend 虚拟环境中执行 pip install -r requirements.txt")
        if ":" in target and self._adb is not None:
            try:
                self._adb.connect(target, timeout=5.0)
            except Exception:
                pass
        return self._u2.connect(target)

    def get_device_info(self, target: str) -> dict[str, Any]:
        try:
            d = self.connect(target)
            return {
                "ok": True,
                "target": target,
                "info": d.info,
                "device_info": d.device_info,
                "current_app": d.app_current(),
            }
        except Exception as exc:
            return {"ok": False, "target": target, "message": str(exc)}

    def screenshot_base64(self, target: str) -> dict[str, Any]:
        try:
            d = self.connect(target)
            img = d.screenshot()
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            return {"ok": True, "target": target, "image_base64": f"data:image/png;base64,{b64}"}
        except Exception as exc:
            return {"ok": False, "target": target, "message": str(exc)}

    def dump_hierarchy(self, target: str) -> dict[str, Any]:
        try:
            d = self.connect(target)
            xml = d.dump_hierarchy(compressed=True)
            return {"ok": True, "target": target, "xml": xml}
        except Exception as exc:
            return {"ok": False, "target": target, "message": str(exc)}

    def execute_action(self, target: str, action: str, params: dict[str, Any]) -> dict[str, Any]:
        try:
            d = self.connect(target)
            if action == "open_app":
                pkg = str(params.get("package", "com.zhiliaoapp.musically"))
                d.app_start(pkg)
            elif action == "stop_app":
                pkg = str(params.get("package", "com.zhiliaoapp.musically"))
                d.app_stop(pkg)
            elif action == "home":
                d.press("home")
            elif action == "back":
                d.press("back")
            elif action == "tap":
                d.click(float(params.get("x", 0.5)), float(params.get("y", 0.5)))
            elif action == "swipe":
                d.swipe(
                    float(params.get("x1", 0.5)),
                    float(params.get("y1", 0.8)),
                    float(params.get("x2", 0.5)),
                    float(params.get("y2", 0.2)),
                    duration=float(params.get("duration", 0.3)),
                )
            elif action == "click_text":
                text = str(params.get("text", ""))
                timeout = float(params.get("timeout", 5.0))
                el = d(textContains=text)
                if not el.exists(timeout=timeout):
                    return {"ok": False, "target": target, "message": f"未找到文本控件: {text}"}
                el.click()
            elif action == "click_xpath":
                xpath = str(params.get("xpath", ""))
                timeout = float(params.get("timeout", 5.0))
                el = d.xpath(xpath)
                if not el.wait(timeout=timeout):
                    return {"ok": False, "target": target, "message": f"未找到 XPath 控件: {xpath}"}
                el.click()
            elif action == "input_text":
                d.send_keys(str(params.get("text", "")), clear=bool(params.get("clear", False)))
            elif action == "wait":
                time.sleep(float(params.get("seconds", 1.0)))
            elif action == "screenshot":
                save_path = str(params.get("save_path", f"screen_{target.replace(':', '_')}.png"))
                d.screenshot(save_path)
                return {"ok": True, "target": target, "action": action, "saved_to": save_path}
            elif action == "install_apk":
                d.app_install(str(params.get("apk_path", "")))
            else:
                return {"ok": False, "target": target, "message": f"Unsupported uiautomator2 action: {action}"}
            return {"ok": True, "target": target, "action": action}
        except Exception as exc:
            return {"ok": False, "target": target, "action": action, "message": str(exc)}

    def run_rpa_flow(self, target: str, flow_name: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.is_available:
            return {
                "ok": False,
                "target": target,
                "flow": flow_name,
                "message": "uiautomator2 未安装，请先安装 backend/requirements.txt。",
            }
        try:
            if flow_name == "rpa_device_health_check":
                return self.get_device_info(target)

            if flow_name == "rpa_check_messages":
                package = str(params.get("package", "com.zhiliaoapp.musically"))
                steps = [
                    {"action": "open_app", "params": {"package": package}},
                    {"action": "wait", "params": {"seconds": 3}},
                    {"action": "click_text", "params": {"text": "Inbox", "timeout": 6}},
                ]
                return self.run_custom_steps(target, steps)

            if flow_name == "rpa_custom_steps":
                steps = params.get("steps", [])
                return self.run_custom_steps(target, steps)

            return {"ok": False, "target": target, "flow": flow_name, "message": f"Unknown RPA flow: {flow_name}"}
        except Exception as exc:
            return {"ok": False, "target": target, "flow": flow_name, "message": str(exc)}

    def run_custom_steps(self, target: str, steps: list[dict[str, Any]]) -> dict[str, Any]:
        trace = []
        for idx, step in enumerate(steps, start=1):
            action = step.get("action", "")
            step_params = step.get("params", {})
            res = self.execute_action(target, action, step_params)
            trace.append({"step": idx, **res})
            if not res.get("ok"):
                return {"ok": False, "target": target, "trace": trace}
        return {"ok": True, "target": target, "trace": trace}


uiautomator_service = UIAutomatorService()
