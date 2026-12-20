"""
Redis 任务调度 Worker（DeviceFarmer STF + uiautomator2 双底座执行引擎）

启动方式（在 backend 目录下）：
    python -m app.workers.runner
"""

import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor

from app.core.database import SessionLocal, init_db
from app.core.redis_client import queue_client
from app.models.task import Task
from app.services.adb_service import adb_service
from app.services.stf_client import stf_client
from app.services.uiautomator_service import uiautomator_service

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("tiktok.worker")


def _execute_single(serial: str, task_type: str, payload: dict) -> dict:
    use_stf = bool(payload.get("use_stf", False))
    target = serial
    claimed = False

    if use_stf and stf_client.is_configured:
        conn = stf_client.claim_and_remote_connect_sync(serial)
        if not conn.get("ok") or not conn.get("remote_connect_url"):
            return {"serial": serial, "ok": False, "message": f"STF remoteConnect failed: {conn}"}
        target = conn["remote_connect_url"]
        claimed = True

    try:
        if task_type.startswith("rpa_"):
            return uiautomator_service.run_rpa_flow(target, task_type, payload)

        action = task_type.replace("sync_", "")
        if uiautomator_service.is_available:
            return uiautomator_service.execute_action(target, action, payload)

        res = adb_service.execute_action(target, action, payload)
        return {"serial": serial, "ok": res.ok, "stdout": res.stdout, "stderr": res.stderr}
    finally:
        if claimed:
            stf_client.release_device_sync(serial)


def process_job(job: dict) -> None:
    task_id = job.get("task_id")
    task_type = job.get("task_type", "")
    serials: list[str] = job.get("target_serials", [])
    payload: dict = job.get("payload", {})

    db = SessionLocal()
    try:
        task = db.get(Task, task_id)
        if not task:
            logger.warning("Task %s not found in DB", task_id)
            return
        task.status = "running"
        db.commit()

        if serials:
            with ThreadPoolExecutor(max_workers=min(16, len(serials))) as pool:
                futures = [pool.submit(_execute_single, s, task_type, payload) for s in serials]
                results = [f.result() for f in futures]
        else:
            results = [{"ok": False, "message": "No target devices specified"}]

        all_ok = all(r.get("ok", False) for r in results)
        task.status = "completed" if all_ok else "failed"
        task.result_log = json.dumps(results, ensure_ascii=False)
        db.commit()
        logger.info("Task %s finished with status=%s", task_id, task.status)
    except Exception as exc:
        logger.exception("Task %s crashed: %s", task_id, exc)
        task = db.get(Task, task_id)
        if task:
            task.status = "failed"
            task.result_log = str(exc)
            db.commit()
    finally:
        db.close()


def run_forever() -> None:
    init_db()
    logger.info(
        "Worker started (redis=%s, uiautomator2=%s, stf=%s). Waiting for tasks...",
        queue_client.is_redis_connected,
        uiautomator_service.is_available,
        stf_client.is_configured,
    )
    while True:
        job = queue_client.dequeue(timeout=3)
        if job:
            process_job(job)
        else:
            time.sleep(0.5)


if __name__ == "__main__":
    run_forever()
