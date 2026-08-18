from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import UserRole, User
from app.services import auth_service, review_service, economy_service, ad_service, dispute_service
from app.core import key_generator
from app.core.security import create_access_token, get_current_user

api_router = APIRouter()


# --- Schemas ---
class RegisterRequest(BaseModel):
    phone_number: str
    password: str
    role: UserRole
    verification_code: str
    store_name: Optional[str] = None


class LoginRequest(BaseModel):
    phone_number: str
    password: str


# Updated: seller_id removed because we grab it automatically from JWT
class MintKeyRequest(BaseModel):
    buyer_email: str
    price_usd: float
    buyer_id: Optional[int] = None


# Updated: buyer_id removed because we grab it automatically from JWT
class SubmitReviewRequest(BaseModel):
    key_code: str
    seller_id: int
    star_rating: int = Field(..., ge=-5, le=5)
    feedback_text: Optional[str] = None


class CheckoutRedeemRequest(BaseModel):
    buyer_id: int
    tokens_to_redeem: int
    order_total_usd: float


class DisputeRequest(BaseModel):
    review_id: int
    buyer_id: int
    seller_id: int
    reason: str


# --- Auth Routes ---
@api_router.post("/auth/send-sms", tags=["Auth"])
def send_sms(phone_number: str):
    code = auth_service.send_sms_verification_code(phone_number)
    return {"status": "success", "code": code}


@api_router.post("/auth/register", tags=["Auth"])
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    user = auth_service.register_user(db, req.phone_number, req.password, req.role, req.verification_code,
                                      req.store_name)
    return {"status": "success", "user_id": user.id}


@api_router.post("/auth/login", tags=["Auth"])
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = auth_service.authenticate_user(db, req.phone_number, req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid phone number or password"
        )

    token = create_access_token(
        data={"sub": str(user.id), "role": user.role.value if hasattr(user.role, "value") else str(user.role)})

    return {
        "access_token": token,
        "token_type": "bearer"
    }


@api_router.get("/users/me", tags=["Auth"])
def get_user_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "phone_number": current_user.phone_number,
        "role": current_user.role
    }


# --- Keys Routes (Protected: Sellers Only) ---
@api_router.post("/keys/mint", tags=["Keys"])
def mint_key(
        req: MintKeyRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    # Ensure only sellers can mint keys
    user_role = current_user.role.value if hasattr(current_user.role, "value") else str(current_user.role)
    if user_role != "seller":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only sellers are authorized to mint product keys."
        )

    # Use logged-in current_user.id as seller_id
    key, link = key_generator.create_and_dispatch_product_key(
        db,
        seller_id=current_user.id,
        buyer_email=req.buyer_email,
        price_usd=req.price_usd,
        buyer_id=req.buyer_id
    )
    return {"key_code": key.key_code, "review_link": link}


# --- Reviews & Economy Routes (Protected: Logged-in Users) ---
@api_router.post("/reviews/submit", tags=["Reviews & Economy"])
def submit_review(
        req: SubmitReviewRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    key = key_generator.validate_key_for_review(db, req.key_code)

    # Use logged-in current_user.id as buyer_id
    review = review_service.create_review_entry(
        db,
        key=key,
        buyer_id=current_user.id,
        seller_id=req.seller_id,
        star_rating=req.star_rating,
        feedback_text=req.feedback_text
    )
    buyer = key.buyer
    rewards = economy_service.process_review_rewards(db, buyer) if buyer else {}
    return {"status": "success", "review_id": review.id, "rewards": rewards}


@api_router.post("/economy/redeem-checkout", tags=["Reviews & Economy"])
def redeem_checkout(req: CheckoutRedeemRequest, db: Session = Depends(get_db)):
    from app.db.models import BuyerProfile
    buyer = db.query(BuyerProfile).filter(BuyerProfile.id == req.buyer_id).first()
    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer profile not found.")
    final_total, tokens_used = economy_service.redeem_tokens_at_checkout(db, buyer, req.tokens_to_redeem,
                                                                         req.order_total_usd)
    return {"final_total_usd": final_total, "tokens_redeemed": tokens_used}


# --- Discovery & Ads ---
@api_router.get("/feed/for-you", tags=["Discovery & Ads"])
def get_feed(limit: int = 20, db: Session = Depends(get_db)):
    return {"feed": ad_service.fetch_for_you_ad_feed(db, limit=limit)}


# --- Governance ---
@api_router.post("/disputes/create", tags=["Admin & Governance"])
def create_dispute(req: DisputeRequest, db: Session = Depends(get_db)):
    return dispute_service.create_dispute_and_trigger_key_release(db, req.review_id, req.buyer_id, req.seller_id,
                                                                  req.reason)