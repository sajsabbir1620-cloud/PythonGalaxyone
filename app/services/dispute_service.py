import secrets
from datetime import datetime, timezone
from typing import Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.db.models import Dispute, Review, SellerProfile, RestrictionStatus

def create_dispute_and_trigger_key_release(db: Session, review_id: int, buyer_id: int, seller_id: int, reason: str) -> Dict[str, Any]:
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found.")

    dispute = Dispute(
        review_id=review_id,
        buyer_id=buyer_id,
        seller_id=seller_id,
        reason=reason,
        decryption_key_released=True,
        status="open"
    )
    db.add(dispute)
    db.commit()
    db.refresh(dispute)

    return {
        "dispute_id": dispute.id,
        "e2ee_key_released": True,
        "temp_decryption_key": f"E2EE-KEY-{secrets.token_hex(16)}"
    }

def process_seller_restriction_appeal(db: Session, seller_id: int, legal_proof_document_url: str, appeal_explanation: str) -> Dict[str, Any]:
    seller = db.query(SellerProfile).filter(SellerProfile.id == seller_id).first()
    if not seller or seller.restriction_status != RestrictionStatus.RESTRICTED_50_DAYS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Seller is not under 50-day restriction.")

    return {"seller_id": seller_id, "appeal_status": "pending_admin_audit"}