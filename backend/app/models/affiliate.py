from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AffiliateProduct(Base):
    """TikTok 精选联盟商品选品库"""

    __tablename__ = "affiliate_products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), comment="商品名称")
    category: Mapped[str] = mapped_column(String(64), index=True, default="美妆", comment="所属类目")
    product_url: Mapped[str] = mapped_column(String(512), default="", comment="商品链接")
    price_usd: Mapped[float] = mapped_column(Float, default=0.0, comment="商品售价(USD)")
    commission_rate: Mapped[float] = mapped_column(Float, default=0.0, comment="佣金比例(%)")
    sales_count: Mapped[int] = mapped_column(Integer, default=0, comment="销量")
    promoted_by_account_id: Mapped[int | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class VideoMaterial(Base):
    """视频素材库：原始素材 -> 剪辑版本 -> 已发布视频"""

    __tablename__ = "video_materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), comment="素材标题")
    category: Mapped[str] = mapped_column(String(64), index=True, default="美妆", comment="类目")
    stage: Mapped[str] = mapped_column(
        String(32),
        default="raw",
        index=True,
        comment="raw(原始素材) / edited(剪辑版本) / published(已发布)",
    )
    file_path: Mapped[str] = mapped_column(String(512), default="", comment="本地或对象存储路径")
    product_id: Mapped[int | None] = mapped_column(ForeignKey("affiliate_products.id"), nullable=True)
    account_id: Mapped[int | None] = mapped_column(ForeignKey("accounts.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
