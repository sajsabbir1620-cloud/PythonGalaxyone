from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.db.models import Review, ProductKey, SellerProfile, RestrictionStatus

def create_review_entry(
    db: Session,
    product_key: ProductKey,
    buyer_id: int,
    seller_id: int,
    star_rating: int,
    feedback_text: Optional[str] = None
) -> Review:
    if not (-5 <= star_rating <= 5):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rating must be between -5 and +5.")

    now = datetime.now(timezone.utc)
    review = Review(
        key_id=product_key.id,
        buyer_id=buyer_id,
        seller_id=seller_id,
        star_rating=star_rating,
        feedback_text=feedback_text,
        submitted_at=now,
        grace_period_ends_at=now + timedelta(hours=12)
    )
    product_key.is_activated = True
    db.add(review)

    seller = db.query(SellerProfile).filter(SellerProfile.id == seller_id).first()
    if seller:
        if star_rating > 0:
            seller.green_flags += 1
        elif star_rating < 0:
            seller.red_flags += 1
            if seller.red_flags >= 18:
                seller.restriction_status = RestrictionStatus.RESTRICTED_50_DAYS
                seller.restricted_until = now + timedelta(days=50)

    db.commit()
    db.refresh(review)
    return review