import enum
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.db.models import SellerProfile, RestrictionStatus, ProductKey

class CTAActionType(str, enum.Enum):
    BUY_NOW = "buy_now"
    FOLLOW_SELLER = "follow_seller"
    ADD_TO_CHECKLIST = "add_to_checklist"

@dataclass
class AdFeedItem:
    seller_id: int
    store_name: str
    green_flags: int
    red_flags: int
    visibility_score: float
    video_ad_url: str
    price_usd: float

def fetch_for_you_ad_feed(db: Session, limit: int = 20) -> List[AdFeedItem]:
    sellers = db.query(SellerProfile).filter(
        SellerProfile.green_flags >= 10,
        SellerProfile.restriction_status == RestrictionStatus.ACTIVE
    ).all()

    feed = []
    for s in sellers:
        score = float(s.green_flags - (s.red_flags * 1.5))
        if score > 0:
            sample_key = db.query(ProductKey).filter(ProductKey.seller_id == s.id, ProductKey.is_activated == False).first()
            feed.append(AdFeedItem(
                seller_id=s.id,
                store_name=s.store_name,
                green_flags=s.green_flags,
                red_flags=s.red_flags,
                visibility_score=score,
                video_ad_url=f"https://cdn.reputation.com/ads/seller_{s.id}_20s.mp4",
                price_usd=sample_key.price_usd if sample_key else 0.0
            ))
    feed.sort(key=lambda x: x.visibility_score, reverse=True)
    return feed[:limit]

def process_ad_cta_action(db: Session, buyer_id: int, seller_id: int, action: CTAActionType, product_key_id: Optional[int] = None) -> Dict[str, Any]:
    return {"status": "success", "action": action.value, "seller_id": seller_id}