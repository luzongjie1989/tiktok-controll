from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.account import Account
from app.schemas import AccountCreate, AccountOut

router = APIRouter(prefix="/accounts", tags=["账号管理"])


@router.get("", response_model=list[AccountOut])
def list_accounts(
    platform: str | None = None,
    country: str | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Account)
    if platform:
        query = query.filter(Account.platform == platform)
    if country:
        query = query.filter(Account.country == country)
    if category:
        query = query.filter(Account.category == category)
    return query.order_by(Account.id.desc()).all()


@router.post("", response_model=AccountOut)
def create_account(body: AccountCreate, db: Session = Depends(get_db)):
    exists = db.query(Account).filter(Account.username == body.username).first()
    if exists:
        raise HTTPException(status_code=400, detail="Account username already exists")
    account = Account(**body.model_dump())
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


@router.delete("/{account_id}")
def delete_account(account_id: int, db: Session = Depends(get_db)):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    db.delete(account)
    db.commit()
    return {"deleted": True, "id": account_id}
