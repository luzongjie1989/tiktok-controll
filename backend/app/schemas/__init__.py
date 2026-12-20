from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class DeviceCreate(BaseModel):
    serial: str = Field(..., examples=["emulator-5554"])
    name: str = ""
    market_group: str = "US"
    model: str = "Android"
    android_version: str = ""
    connection_type: str = "usb"
    lan_ip: str = ""
    exit_ip: str = ""


class DeviceUpdate(BaseModel):
    name: str | None = None
    market_group: str | None = None
    lan_ip: str | None = None
    exit_ip: str | None = None
    status: str | None = None


class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    serial: str
    name: str
    market_group: str
    model: str
    android_version: str
    connection_type: str
    status: str
    battery_level: int
    temperature: int
    lan_ip: str
    exit_ip: str
    stf_url: str
    created_at: datetime


class BatchActionRequest(BaseModel):
    serials: list[str]
    action: str = Field(..., examples=["tap", "swipe", "input_text", "open_app", "home", "screenshot"])
    params: dict[str, Any] = Field(default_factory=dict)


class AccountCreate(BaseModel):
    platform: str = "TikTok"
    username: str
    country: str = "US"
    category: str = "美妆"
    device_id: int | None = None
    followers: int = 0
    status: str = "active"
    operator: str = ""
    notes: str = ""


class AccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    platform: str
    username: str
    country: str
    category: str
    device_id: int | None
    followers: int
    status: str
    operator: str
    notes: str
    created_at: datetime


class TaskCreate(BaseModel):
    name: str
    task_type: str = Field(..., examples=["open_app", "sync_tap", "rpa_check_messages", "screenshot"])
    mode: str = "independent"
    target_serials: list[str] = Field(default_factory=list)
    payload: dict[str, Any] = Field(default_factory=dict)


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    task_type: str
    mode: str
    target_serials: str
    payload: str
    status: str
    result_log: str
    created_at: datetime


class ProductCreate(BaseModel):
    title: str
    category: str = "美妆"
    product_url: str = ""
    price_usd: float = 0.0
    commission_rate: float = 0.0
    sales_count: int = 0
    promoted_by_account_id: int | None = None


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str
    product_url: str
    price_usd: float
    commission_rate: float
    sales_count: int
    promoted_by_account_id: int | None
    created_at: datetime


class MaterialCreate(BaseModel):
    title: str
    category: str = "美妆"
    stage: str = "raw"
    file_path: str = ""
    product_id: int | None = None
    account_id: int | None = None


class MaterialOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: str
    stage: str
    file_path: str
    product_id: int | None
    account_id: int | None
    created_at: datetime


class StatCreate(BaseModel):
    account_id: int
    stat_date: str
    videos_published: int = 0
    views: int = 0
    likes: int = 0
    comments: int = 0
    product_clicks: int = 0
    orders: int = 0
    estimated_commission_usd: float = 0.0
    settled_commission_usd: float = 0.0


class StatOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: int
    stat_date: str
    videos_published: int
    views: int
    likes: int
    comments: int
    product_clicks: int
    orders: int
    estimated_commission_usd: float
    settled_commission_usd: float
