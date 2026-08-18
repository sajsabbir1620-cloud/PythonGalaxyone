import secrets
from datetime import datetime, timedelta, timezone
from typing import Tuple, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.db.models import ProductKey


def generate_secure_key_code() -> str:
    return secrets.token_hex(32)


def create_and_dispatch_product_key(
        db: Session,
        seller_id: int,
        buyer_email: str,
        price_usd: float,
        buyer_id: Optional[int] = None
) -> Tuple[ProductKey, str]:
    now = datetime.now(timezone.utc)
    key_code = generate_secure_key_code()

    product_key = ProductKey(
        key_code=key_code,
        seller_id=seller_id,
        buyer_id=buyer_id,
        buyer_email=buyer_email,
        price_usd=price_usd,
        created_at=now,
        expires_at=now + timedelta(days=10)
    )

    db.add(product_key)
    db.commit()
    db.refresh(product_key)

    review_link = f"https://reputation.com/review?key={key_code}"
    return product_key, review_link


def validate_key_for_review(db: Session, key_code: str) -> ProductKey:
    product_key = db.query(ProductKey).filter(ProductKey.key_code == key_code).first()
    if not product_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid Product Key.")

    if product_key.is_activated:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Key already used.")

    now = datetime.now(timezone.utc)
    if now > product_key.expires_at.replace(tzinfo=timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Key has expired.")

    return product_key