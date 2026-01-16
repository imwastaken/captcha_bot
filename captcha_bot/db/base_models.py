from sqlalchemy import BigInteger, String, Integer, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional, List


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    balance: Mapped[int] = mapped_column(Integer, default=0)
    total_earned: Mapped[int] = mapped_column(Integer, default=0)
    captchas_solved: Mapped[int] = mapped_column(Integer, default=0)
    refr_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True)
    ref_link_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("ref_links.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    referrals: Mapped[List["User"]] = relationship("User", backref="referrer", remote_side=[id])
    withdrawals: Mapped[List["Withdrawal"]] = relationship("Withdrawal", back_populates="user")


class Withdrawal(Base):
    __tablename__ = "withdrawals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    amount: Mapped[int] = mapped_column(Integer)
    card_number: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship("User", back_populates="withdrawals")


class RefLink(Base):
    __tablename__ = "ref_links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    code: Mapped[str] = mapped_column(String(50), unique=True)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    registrations: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Channel(Base):
    __tablename__ = "channels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    channel_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    channel_name: Mapped[str] = mapped_column(String(200))
    channel_url: Mapped[str] = mapped_column(String(200))


class BotSettings(Base):
    __tablename__ = "bot_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    captcha_reward: Mapped[int] = mapped_column(Integer, default=10)
    min_withdrawal: Mapped[int] = mapped_column(Integer, default=1000)
    min_referrals: Mapped[int] = mapped_column(Integer, default=5)
    ad_1000_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ad_1000_photo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ad_1000_buttons: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ad_withdrawal_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ad_withdrawal_photo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ad_withdrawal_buttons: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CaptchaCache(Base):
    __tablename__ = "captcha_cache"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    file_id: Mapped[str] = mapped_column(String(200), unique=True)
    answer: Mapped[str] = mapped_column(String(10))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)