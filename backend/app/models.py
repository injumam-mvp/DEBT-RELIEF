from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    borrower_name: Mapped[str] = mapped_column(String(120), default="Borrower")
    lender_name: Mapped[str] = mapped_column(String(120), index=True)
    loan_type: Mapped[str] = mapped_column(String(80), default="Personal Loan")
    outstanding_amount: Mapped[float] = mapped_column(Float)
    emi: Mapped[float] = mapped_column(Float)
    overdue_months: Mapped[int] = mapped_column(Integer)
    monthly_income: Mapped[float] = mapped_column(Float)
    essential_expenses: Mapped[float] = mapped_column(Float, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    negotiations: Mapped[list["Negotiation"]] = relationship(
        back_populates="loan", cascade="all, delete-orphan"
    )


class Negotiation(Base):
    __tablename__ = "negotiations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    loan_id: Mapped[int] = mapped_column(ForeignKey("loans.id"))
    strategy: Mapped[str] = mapped_column(Text)
    letter: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    loan: Mapped[Loan] = relationship(back_populates="negotiations")

