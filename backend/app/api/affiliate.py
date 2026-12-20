from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.affiliate import AffiliateProduct, VideoMaterial
from app.schemas import MaterialCreate, MaterialOut, ProductCreate, ProductOut

router = APIRouter(prefix="/affiliate", tags=["TikTok 精选联盟（商品与素材）"])


@router.get("/products", response_model=list[ProductOut])
def list_products(category: str | None = None, db: Session = Depends(get_db)):
    query = db.query(AffiliateProduct)
    if category:
        query = query.filter(AffiliateProduct.category == category)
    return query.order_by(AffiliateProduct.id.desc()).all()


@router.post("/products", response_model=ProductOut)
def create_product(body: ProductCreate, db: Session = Depends(get_db)):
    product = AffiliateProduct(**body.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/materials", response_model=list[MaterialOut])
def list_materials(category: str | None = None, stage: str | None = None, db: Session = Depends(get_db)):
    query = db.query(VideoMaterial)
    if category:
        query = query.filter(VideoMaterial.category == category)
    if stage:
        query = query.filter(VideoMaterial.stage == stage)
    return query.order_by(VideoMaterial.id.desc()).all()


@router.post("/materials", response_model=MaterialOut)
def create_material(body: MaterialCreate, db: Session = Depends(get_db)):
    material = VideoMaterial(**body.model_dump())
    db.add(material)
    db.commit()
    db.refresh(material)
    return material
