from datetime import datetime

from pydantic import BaseModel, Field


class LoanCreate(BaseModel):
    borrower_name: str = Field(default="Borrower", min_length=1, max_length=120)
    lender_name: str = Field(..., min_length=1, max_length=120)
    loan_type: str = Field(default="Personal Loan", max_length=80)
    outstanding_amount: float = Field(..., gt=0)
    emi: float = Field(..., ge=0)
    overdue_months: int = Field(..., ge=0)
    monthly_income: float = Field(..., gt=0)
    essential_expenses: float = Field(default=0, ge=0)


class LoanOut(LoanCreate):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class Recommendation(BaseModel):
    monthly_surplus: float
    emi_ratio: float
    debt_stress_score: int
    stress_level: str
    settlement_percentage: int
    suggested_settlement_amount: float
    recommended_monthly_offer: float
    insights: list[str]
    actions: list[str]


class NegotiationOut(BaseModel):
    id: int
    loan_id: int
    strategy: str
    letter: str
    created_at: datetime

    model_config = {"from_attributes": True}

