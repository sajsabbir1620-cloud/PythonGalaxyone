import enum
from typing import Tuple, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.db.models import BuyerProfile


class CelestialRank(str, enum.Enum):
    STAR = "Star"
    MOON = "Moon"
    MERCURY = "Mercury"
    VENUS = "Venus"
    EARTH = "Earth"
    MARS = "Mars"
    JUPITER = "Jupiter"
    SATURN = "Saturn"
    URANUS = "Uranus"
    NEPTUNE = "Neptune"


RANK_CONFIG: Dict[CelestialRank, Tuple[int, int]] = {
    CelestialRank.STAR: (0, 50),
    CelestialRank.MOON: (50, 100),
    CelestialRank.MERCURY: (100, 150),
    CelestialRank.VENUS: (150, 200),
    CelestialRank.EARTH: (200, 250),
    CelestialRank.MARS: (250, 300),
    CelestialRank.JUPITER: (300, 350),
    CelestialRank.SATURN: (350, 400),
    CelestialRank.URANUS: (400, 450),
    CelestialRank.NEPTUNE: (450, 500),
}

ORDERED_RANKS = list(CelestialRank)


def get_rank_from_xp(xp: int) -> CelestialRank:
    current_rank = CelestialRank.STAR
    for rank in ORDERED_RANKS:
        required_xp, _ = RANK_CONFIG[rank]
        if xp >= required_xp:
            current_rank = rank
        else:
            break
    return current_rank


def process_review_rewards(db: Session, buyer_profile: BuyerProfile) -> Dict[str, Any]:
    old_rank = get_rank_from_xp(buyer_profile.celestial_xp)
    buyer_profile.celestial_xp += 10
    buyer_profile.token_balance += 10

    new_rank = get_rank_from_xp(buyer_profile.celestial_xp)
    level_up = new_rank != old_rank and ORDERED_RANKS.index(new_rank) > ORDERED_RANKS.index(old_rank)

    if level_up:
        buyer_profile.token_balance += 20

    db.commit()
    db.refresh(buyer_profile)

    return {
        "xp_awarded": 10,
        "tokens_awarded": 30 if level_up else 10,
        "level_up_occurred": level_up,
        "current_rank": new_rank.value,
        "total_xp": buyer_profile.celestial_xp,
        "total_tokens": buyer_profile.token_balance
    }


def redeem_tokens_at_checkout(db: Session, buyer_profile: BuyerProfile, tokens_to_redeem: int,
                              order_total_usd: float) -> Tuple[float, int]:
    if tokens_to_redeem <= 0:
        return order_total_usd, 0
    if tokens_to_redeem > buyer_profile.token_balance:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient tokens.")

    rank = get_rank_from_xp(buyer_profile.celestial_xp)
    _, max_cap = RANK_CONFIG[rank]

    if tokens_to_redeem > max_cap:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Discount exceeds rank cap ({max_cap} TK).")

    discount = min(float(tokens_to_redeem), order_total_usd)
    actual_tokens = int(discount)

    buyer_profile.token_balance -= actual_tokens
    db.commit()
    return order_total_usd - discount, actual_tokens