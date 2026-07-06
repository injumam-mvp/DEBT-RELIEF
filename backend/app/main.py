import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai_service import build_recommendation, generate_negotiation_text
from .database import Base, engine, get_db
from .models import Loan, Negotiation
from .schemas import LoanCreate, LoanOut, NegotiationOut, Recommendation

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Powered Debt Relief & Financial Recovery Platform")

frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin, "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/loans", response_model=LoanOut)
def create_loan(payload: LoanCreate, db: Session = Depends(get_db)):
    loan = Loan(**payload.model_dump())
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan


@app.get("/loans", response_model=list[LoanOut])
def list_loans(db: Session = Depends(get_db)):
    return db.query(Loan).order_by(Loan.created_at.desc()).all()


@app.get("/loans/{loan_id}/recommendation", response_model=Recommendation)
def recommendation(loan_id: int, db: Session = Depends(get_db)):
    loan = db.get(Loan, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    return build_recommendation(loan)


@app.post("/loans/{loan_id}/negotiation", response_model=NegotiationOut)
def create_negotiation(loan_id: int, db: Session = Depends(get_db)):
    loan = db.get(Loan, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")

    recommendation = build_recommendation(loan)
    strategy, letter = generate_negotiation_text(loan, recommendation)
    negotiation = Negotiation(loan_id=loan.id, strategy=strategy, letter=letter)
    db.add(negotiation)
    db.commit()
    db.refresh(negotiation)
    return negotiation


@app.get("/negotiations", response_model=list[NegotiationOut])
def list_negotiations(db: Session = Depends(get_db)):
    return db.query(Negotiation).order_by(Negotiation.created_at.desc()).all()

