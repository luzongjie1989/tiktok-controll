from datetime import datetime
from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Device(Base):
    """安卓实体手机设备表"""

    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    serial: Mapped[str] = mapped_column(String(128), unique=True, index=True, comment="ADB 设备序列号")
    name: Mapped[str] = mapped_column(String(128), default="", comment="设备备注名称，如 手机001")
    market_group: Mapped[str] = mapped_column(String(64), default="US", index=True, comment="市场分组：US/SEA/EU")
    model: Mapped[str] = mapped_column(String(128), default="Android", comment="设备型号")
    android_version: Mapped[str] = mapped_column(String(32), default="", comment="安卓版本")
    connection_type: Mapped[str] = mapped_column(String(16), default="usb", comment="控制连接方式：usb/wifi")
    status: Mapped[str] = mapped_column(String(32), default="offline", index=True, comment="online/offline/busy")
    battery_level: Mapped[int] = mapped_column(Integer, default=100, comment="电量百分比")
    temperature: Mapped[int] = mapped_column(Integer, default=30, comment="温度(℃)")
    lan_ip: Mapped[str] = mapped_column(String(64), default="", comment="OpenWrt DHCP 固定内网IP")
    exit_ip: Mapped[str] = mapped_column(String(64), default="", comment="对应独立代理出口IP")
    stf_url: Mapped[str] = mapped_column(String(255), default="", comment="DeviceFarmer STF 远程控制链接")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
