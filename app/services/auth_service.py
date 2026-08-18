import random
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db.models import User, UserRole, SellerProfile, BuyerProfile
# 1. Import the hashing functions from security.py
from app.core.security import hash_password, verify_password


def send_sms_verification_code(phone_number: str) -> str:
    """Generates a mock 6-digit SMS verification code."""
    return str(random.randint(100000, 999999))


def register_user(
        db: Session,
        phone_number: str,
        password: str,
        role: UserRole,
        verification_code: str,
        store_name: Optional[str] = None
) -> User:
    """Registers a new user and hashes their password before saving."""
    existing_user = db.query(User).filter(User.phone_number == phone_number).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered."
        )

    # 2. Convert plain-text password to a secure bcrypt hash
    hashed_pwd = hash_password(password)

    # 3. Store hashed_pwd in the database
    new_user = User(
        phone_number=phone_number,
        password_hash=hashed_pwd,
        role=role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Attach profile depending on role
    role_str = role.value if hasattr(role, "value") else str(role)
    if role_str == "seller":
        seller_prof = SellerProfile(user_id=new_user.id, store_name=store_name or "My Store")
        db.add(seller_prof)
    elif role_str == "buyer":
        buyer_prof = BuyerProfile(user_id=new_user.id)
        db.add(buyer_prof)

    db.commit()
    return new_user


def authenticate_user(db: Session, phone_number: str, password: str) -> Optional[User]:
    """Authenticates a user by checking their password hash."""
    user = db.query(User).filter(User.phone_number == phone_number).first()
    if not user:
        return None

    # 4. Verify entered password against the stored password hash
    if not verify_password(password, user.password_hash):
        return None

    return user