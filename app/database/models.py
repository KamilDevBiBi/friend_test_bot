from sqlalchemy import Integer, BigInteger, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase, relationship
from sqlalchemy.ext.asyncio import AsyncAttrs

class Base(DeclarativeBase, AsyncAttrs):
    pass

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    answers: Mapped[str] = mapped_column(String(10), nullable=True)
    referrals = relationship("Referral", back_populates="user", foreign_keys="Referral.user_id")

class Referral(Base):
    __tablename__ = "referrals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    referral_id: Mapped[int] = mapped_column(BigInteger)

    user = relationship("User", back_populates="referrals", foreign_keys=[user_id])

