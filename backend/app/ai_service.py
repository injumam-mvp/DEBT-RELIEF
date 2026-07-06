import os
import textwrap

from .models import Loan


def build_recommendation(loan: Loan) -> dict:
    monthly_surplus = max(loan.monthly_income - loan.essential_expenses - loan.emi, 0)
    emi_ratio = (loan.emi / loan.monthly_income) * 100 if loan.monthly_income else 0
    overdue_pressure = min(loan.overdue_months * 8, 40)
    emi_pressure = min(emi_ratio, 45)
    surplus_pressure = 20 if monthly_surplus <= 0 else max(0, 20 - (monthly_surplus / loan.monthly_income) * 100)
    debt_stress_score = round(min(100, overdue_pressure + emi_pressure + surplus_pressure))

    if debt_stress_score >= 75:
        stress_level = "Critical"
        settlement_percentage = 42
    elif debt_stress_score >= 55:
        stress_level = "High"
        settlement_percentage = 55
    elif debt_stress_score >= 35:
        stress_level = "Moderate"
        settlement_percentage = 68
    else:
        stress_level = "Manageable"
        settlement_percentage = 82

    suggested_settlement_amount = round(loan.outstanding_amount * settlement_percentage / 100, 2)
    recommended_monthly_offer = round(min(max(monthly_surplus * 0.65, loan.emi * 0.35), loan.emi), 2)

    insights = [
        f"EMI ratio is {emi_ratio:.1f}% of income.",
        f"Estimated monthly surplus after EMI and essentials is {monthly_surplus:.2f}.",
        f"Overdue duration of {loan.overdue_months} month(s) increases settlement urgency.",
    ]
    actions = [
        "Request waiver or reduction of penal charges before final settlement.",
        "Offer a realistic lump-sum or staged repayment amount backed by income proof.",
        "Ask the lender to provide written closure terms before making payment.",
    ]

    return {
        "monthly_surplus": round(monthly_surplus, 2),
        "emi_ratio": round(emi_ratio, 2),
        "debt_stress_score": debt_stress_score,
        "stress_level": stress_level,
        "settlement_percentage": settlement_percentage,
        "suggested_settlement_amount": suggested_settlement_amount,
        "recommended_monthly_offer": recommended_monthly_offer,
        "insights": insights,
        "actions": actions,
    }


def generate_negotiation_text(loan: Loan, recommendation: dict) -> tuple[str, str]:
    prompt = f"""
    Create a professional lender negotiation strategy and settlement request email.
    Borrower: {loan.borrower_name}
    Lender: {loan.lender_name}
    Loan type: {loan.loan_type}
    Outstanding: {loan.outstanding_amount}
    EMI: {loan.emi}
    Overdue months: {loan.overdue_months}
    Monthly income: {loan.monthly_income}
    Essential expenses: {loan.essential_expenses}
    Suggested settlement: {recommendation['suggested_settlement_amount']}
    Recommended monthly offer: {recommendation['recommended_monthly_offer']}
    Stress level: {recommendation['stress_level']}
    Return concise sections named Strategy and Letter.
    """

    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        try:
            import google.generativeai as genai

            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(prompt)
            text = response.text.strip()
            if "Letter" in text:
                strategy, letter = text.split("Letter", 1)
                return strategy.replace("Strategy", "").strip(" :\n"), letter.strip(" :\n")
            return "AI-generated negotiation approach based on borrower affordability.", text
        except Exception:
            pass

    strategy = textwrap.dedent(
        f"""
        Request a hardship-based settlement with {loan.lender_name}. Lead with verified income,
        overdue duration, and willingness to resolve the account. Target a settlement near
        {recommendation['settlement_percentage']}% of the outstanding balance, or a monthly
        repayment offer of {recommendation['recommended_monthly_offer']:.2f} if the lender
        refuses a lump-sum settlement.
        """
    ).strip()

    letter = textwrap.dedent(
        f"""
        Subject: Request for Settlement Assistance - {loan.loan_type}

        Dear {loan.lender_name} Team,

        I am writing to request your support in resolving my {loan.loan_type} account. Due to
        financial pressure, my current monthly income is {loan.monthly_income:.2f}, with essential
        expenses of {loan.essential_expenses:.2f}. I am currently overdue by {loan.overdue_months}
        month(s), and I want to settle this responsibly.

        Based on my repayment capacity, I request your consideration for a settlement amount of
        {recommendation['suggested_settlement_amount']:.2f}, or an affordable repayment arrangement
        close to {recommendation['recommended_monthly_offer']:.2f} per month.

        I request waiver or reduction of penal charges and written confirmation of the final closure
        terms before payment. I am committed to cooperating and resolving this account at the earliest.

        Sincerely,
        {loan.borrower_name}
        """
    ).strip()
    return strategy, letter

