from datetime import datetime
from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Task(Base):
    """Redis 调度的群控/自动化任务表"""

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(128), comment="任务名称")
    task_type: Mapped[str] = mapped_column(
        String(64),
        index=True,
        comment="任务类型：sync_tap/sync_swipe/sync_text/open_app/screenshot/install_apk/rpa_check_messages",
    )
    mode: Mapped[str] = mapped_column(String(32), default="independent", comment="sync(同步群控) / independent(独立任务)")
    target_serials: Mapped[str] = mapped_column(Text, default="[]", comment="JSON 数组：目标设备序列号列表")
    payload: Mapped[str] = mapped_column(Text, default="{}", comment="JSON 参数载荷")
    status: Mapped[str] = mapped_column(
        String(32),
        default="queued",
        index=True,
        comment="queued/running/completed/failed",
    )
    result_log: Mapped[str] = mapped_column(Text, default="", comment="执行结果与异常日志")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
