import json
import logging
from collections import deque
from typing import Any

import redis

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class TaskQueueClient:
    """Redis 任务队列客户端；当本地未启动 Redis 时自动降级到内存队列，便于开发联调。"""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._memory_queue: deque[str] = deque()
        self._client: redis.Redis | None = None
        self._connect()

    def _connect(self) -> None:
        try:
            client = redis.Redis.from_url(
                self._settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=1.5,
            )
            client.ping()
            self._client = client
            logger.info("Connected to Redis at %s", self._settings.redis_url)
        except Exception as exc:
            self._client = None
            logger.warning("Redis unavailable (%s); falling back to in-memory queue.", exc)

    @property
    def is_redis_connected(self) -> bool:
        if self._client is None:
            return False
        try:
            self._client.ping()
            return True
        except Exception:
            self._client = None
            return False

    def enqueue(self, payload: dict[str, Any]) -> str:
        raw = json.dumps(payload, ensure_ascii=False)
        if self.is_redis_connected and self._client is not None:
            self._client.rpush(self._settings.task_queue_key, raw)
            return "redis"
        self._memory_queue.append(raw)
        return "memory"

    def dequeue(self, timeout: int = 3) -> dict[str, Any] | None:
        if self.is_redis_connected and self._client is not None:
            item = self._client.blpop(self._settings.task_queue_key, timeout=timeout)
            if item:
                return json.loads(item[1])
            return None
        if self._memory_queue:
            return json.loads(self._memory_queue.popleft())
        return None

    def queue_length(self) -> int:
        if self.is_redis_connected and self._client is not None:
            return int(self._client.llen(self._settings.task_queue_key))
        return len(self._memory_queue)


queue_client = TaskQueueClient()
