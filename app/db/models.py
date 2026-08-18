import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.db.database import Base

class UserRole(str, enum.Enum):
    BUYER = "buyer"
    SELLER = "seller"
    ADMIN = "admin"

class RestrictionStatus(str, enum.Enum):
    ACTIVE = "active"
    RESTRICTED_50_DAYS = "restricted_50_days"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False)

    buyer_profile = relationship("BuyerProfile", back_populates="user", uselist=False)
    seller_profile = relationship("SellerProfile", back_populates="user", uselist=False)

class BuyerProfile(Base):
    __tablename__ = "buyer_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    celestial_xp = Column(Integer, default=0)
    token_balance = Column(Integer, default=0)

    user = relationship("User", back_populates="buyer_profile")

class SellerProfile(Base):
    __tablename__ = "seller_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    store_name = Column(String, nullable=False)
    green_flags = Column(Integer, default=0)
    red_flags = Column(Integer, default=0)
    restriction_status = Column(Enum(RestrictionStatus), default=RestrictionStatus.ACTIVE)
    restricted_until = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="seller_profile")
    product_keys = relationship("ProductKey", back_populates="seller")

class ProductKey(Base):
    __tablename__ = "product_keys"

    id = Column(Integer, primary_key=True, index=True)
    key_code = Column(String, unique=True, index=True, nullable=False)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("buyer_profiles.id"), nullable=True)
    buyer_email = Column(String, nullable=False)
    price_usd = Column(Float, nullable=False)
    is_activated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime, nullable=False)

    seller = relationship("SellerProfile", back_populates="product_keys")
    buyer = relationship("BuyerProfile")

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    key_id = Column(Integer, ForeignKey("product_keys.id"), unique=True, nullable=False)
    buyer_id = Column(Integer, ForeignKey("buyer_profiles.id"), nullable=False)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=False)
    star_rating = Column(Integer, nullable=False)  # -5 to +5
    feedback_text = Column(String, nullable=True)
    submitted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    grace_period_ends_at = Column(DateTime, nullable=False)

class Dispute(Base):
    __tablename__ = "disputes"

    id = Column(Integer, primary_key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("buyer_profiles.id"), nullable=False)
    seller_id = Column(Integer, ForeignKey("seller_profiles.id"), nullable=False)
    reason = Column(String, nullable=False)
    decryption_key_released = Column(Boolean, default=False)
    status = Column(String, default="open")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))