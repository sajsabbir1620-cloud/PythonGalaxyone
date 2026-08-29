import random
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db.models import User, UserRole, SellerProfile, BuyerProfile
from app.core.security import hash_password, verify_password

# Temporary in-memory database to hold verification codes
verification_codes_db = {}


def send_sms_verification_code(phone_number: str) -> str:
    """Generates a 6-digit SMS verification code and stores it in memory."""
    code = str(random.randint(100000, 999999))
    verification_codes_db[phone_number] = code

    # Printed to console for testing/debugging
    print(f"🔑 [SMS SENT TO {phone_number}]: {code}")
    return code


def register_user(
        db: Session,
        phone_number: str,
        password: str,
        role: UserRole,
        verification_code: str,
        store_name: Optional[str] = None
) -> User:
    """Verifies SMS code, checks phone uniqueness, and registers new user."""

    # 1. Validate SMS verification code
    stored_code = verification_codes_db.get(phone_number)
    if not stored_code or stored_code != verification_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification code."
        )

    # 2. Check if phone number is already registered
    existing_user = db.query(User).filter(User.phone_number == phone_number).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered."
        )

    # 3. Hash password and save user
    hashed_pwd = hash_password(password)

    new_user = User(
        phone_number=phone_number,
        password_hash=hashed_pwd,
        role=role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Attach profile based on role
    role_str = role.value if hasattr(role, "value") else str(role)
    if role_str == "seller":
        seller_prof = SellerProfile(user_id=new_user.id, store_name=store_name or "My Store")
        db.add(seller_prof)
    elif role_str == "buyer":
        buyer_prof = BuyerProfile(user_id=new_user.id)
        db.add(buyer_prof)

    db.commit()

    # Clear code from memory after registration
    verification_codes_db.pop(phone_number, None)

    return new_user


def authenticate_user(db: Session, phone_number: str, password: str) -> Optional[User]:
    """Authenticates a user by checking their password hash."""
    user = db.query(User).filter(User.phone_number == phone_number).first()
    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user