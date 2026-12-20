from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.redis_client import queue_client
from app.models.account import Account
from app.models.affiliate import AffiliateProduct, VideoMaterial
from app.models.device import Device
from app.models.stats import AccountDailyStat
from app.models.task import Task
from app.schemas import StatCreate, StatOut
from app.services.adb_service import adb_service
from app.services.scrcpy_service import scrcpy_service
from app.services.stf_client import stf_client
from app.services.uiautomator_service import uiautomator_service

router = APIRouter(prefix="/analytics", tags=["数据统计与系统总览"])


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    total_devices = db.query(func.count(Device.id)).scalar() or 0
    online_devices = db.query(func.count(Device.id)).filter(Device.status == "online").scalar() or 0
    total_accounts = db.query(func.count(Account.id)).scalar() or 0
    total_tasks = db.query(func.count(Task.id)).scalar() or 0
    total_products = db.query(func.count(AffiliateProduct.id)).scalar() or 0
    total_materials = db.query(func.count(VideoMaterial.id)).scalar() or 0
    total_orders = db.query(func.coalesce(func.sum(AccountDailyStat.orders), 0)).scalar() or 0
    total_commission = db.query(func.coalesce(func.sum(AccountDailyStat.estimated_commission_usd), 0.0)).scalar() or 0.0

    return {
        "metrics": {
            "total_devices": total_devices,
            "online_devices": online_devices,
            "total_accounts": total_accounts,
            "total_tasks": total_tasks,
            "total_products": total_products,
            "total_materials": total_materials,
            "total_orders": int(total_orders),
            "estimated_commission_usd": round(float(total_commission), 2),
        },
        "infrastructure": {
            "redis_connected": queue_client.is_redis_connected,
            "queue_pending": queue_client.queue_length(),
            "stf_configured": stf_client.is_configured,
            "adb_available": adb_service.is_available,
            "scrcpy_available": scrcpy_service.is_available,
            "uiautomator2_available": uiautomator_service.is_available,
        },
    }


@router.get("/stats", response_model=list[StatOut])
def list_stats(db: Session = Depends(get_db)):
    return db.query(AccountDailyStat).order_by(AccountDailyStat.stat_date.desc(), AccountDailyStat.id.desc()).all()


@router.post("/stats", response_model=StatOut)
def create_stat(body: StatCreate, db: Session = Depends(get_db)):
    stat = AccountDailyStat(**body.model_dump())
    db.add(stat)
    db.commit()
    db.refresh(stat)
    return stat
