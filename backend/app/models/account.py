from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Account(Base):
    """TikTok / 跨境电商多账号矩阵表"""

    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    platform: Mapped[str] = mapped_column(String(32), default="TikTok", index=True, comment="平台：TikTok/Shopee等")
    username: Mapped[str] = mapped_column(String(128), unique=True, index=True, comment="账号名称")
    country: Mapped[str] = mapped_column(String(32), default="US", index=True, comment="所属国家/市场")
    category: Mapped[str] = mapped_column(String(64), default="General", comment="带货类目：美妆/家居/3C/宠物")
    device_id: Mapped[int | None] = mapped_column(ForeignKey("devices.id"), nullable=True, comment="绑定设备ID")
    followers: Mapped[int] = mapped_column(Integer, default=0, comment="粉丝数")
    status: Mapped[str] = mapped_column(String(32), default="active", index=True, comment="active/warming/restricted/banned")
    operator: Mapped[str] = mapped_column(String(64), default="", comment="运营负责人")
    notes: Mapped[str] = mapped_column(String(512), default="", comment="备注")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
