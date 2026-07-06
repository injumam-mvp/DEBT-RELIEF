import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { AlertCircle, FileText, Gauge, IndianRupee, Landmark, Plus, Sparkles } from "lucide-react";

import { api } from "./api";
import "./styles.css";

const money = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

const initialForm = {
  borrower_name: "Borrower",
  lender_name: "",
  loan_type: "Personal Loan",
  outstanding_amount: "",
  emi: "",
  overdue_months: "",
  monthly_income: "",
  essential_expenses: "",
};

function Metric({ icon: Icon, label, value, tone }) {
  return (
    <div className={`metric ${tone || ""}`}>
      <Icon size={20} />
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function App() {
  const [form, setForm] = useState(initialForm);
  const [loans, setLoans] = useState([]);
  const [selectedLoanId, setSelectedLoanId] = useState("");
  const [recommendation, setRecommendation] = useState(null);
  const [negotiation, setNegotiation] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const selectedLoan = useMemo(
    () => loans.find((loan) => loan.id === Number(selectedLoanId)),
    [loans, selectedLoanId]
  );

  async function refreshData() {
    const [loanList, negotiationList] = await Promise.all([api.getLoans(), api.getNegotiations()]);
    setLoans(loanList);
    setHistory(negotiationList);
    if (!selectedLoanId && loanList.length) setSelectedLoanId(String(loanList[0].id));
  }

  useEffect(() => {
    refreshData().catch((err) => setError(err.message));
  }, []);

  useEffect(() => {
    if (!selectedLoanId) return;
    api
      .getRecommendation(selectedLoanId)
      .then(setRecommendation)
      .catch((err) => setError(err.message));
  }, [selectedLoanId]);

  function updateForm(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  async function submitLoan(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = {
        ...form,
        outstanding_amount: Number(form.outstanding_amount),
        emi: Number(form.emi),
        overdue_months: Number(form.overdue_months),
        monthly_income: Number(form.monthly_income),
        essential_expenses: Number(form.essential_expenses || 0),
      };
      const loan = await api.createLoan(payload);
      setForm(initialForm);
      await refreshData();
      setSelectedLoanId(String(loan.id));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function generateNegotiation() {
    if (!selectedLoanId) return;
    setError("");
    setLoading(true);
    try {
      const result = await api.createNegotiation(selectedLoanId);
      setNegotiation(result);
      await refreshData();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <header className="topbar">
        <div>
          <p className="eyebrow">Financial Recovery Workspace</p>
          <h1>AI Powered Debt Relief Platform</h1>
        </div>
        <div className="status-pill">
          <Sparkles size={18} />
          AI-assisted settlement planning
        </div>
      </header>

      {error && (
        <div className="alert">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      <section className="layout">
        <form className="panel" onSubmit={submitLoan}>
          <div className="panel-title">
            <Plus size={20} />
            <h2>Add Loan Details</h2>
          </div>
          <div className="field-grid">
            <label>
              Borrower name
              <input name="borrower_name" value={form.borrower_name} onChange={updateForm} required />
            </label>
            <label>
              Lender name
              <input name="lender_name" value={form.lender_name} onChange={updateForm} required />
            </label>
            <label>
              Loan type
              <input name="loan_type" value={form.loan_type} onChange={updateForm} required />
            </label>
            <label>
              Outstanding amount
              <input name="outstanding_amount" type="number" min="1" value={form.outstanding_amount} onChange={updateForm} required />
            </label>
            <label>
              EMI
              <input name="emi" type="number" min="0" value={form.emi} onChange={updateForm} required />
            </label>
            <label>
              Overdue months
              <input name="overdue_months" type="number" min="0" value={form.overdue_months} onChange={updateForm} required />
            </label>
            <label>
              Monthly income
              <input name="monthly_income" type="number" min="1" value={form.monthly_income} onChange={updateForm} required />
            </label>
            <label>
              Essential expenses
              <input name="essential_expenses" type="number" min="0" value={form.essential_expenses} onChange={updateForm} />
            </label>
          </div>
          <button className="primary" disabled={loading}>
            <Plus size={18} />
            Save and Analyze
          </button>
        </form>

        <section className="panel">
          <div className="panel-title">
            <Landmark size={20} />
            <h2>Loan Analysis</h2>
          </div>
          <label>
            Select loan
            <select value={selectedLoanId} onChange={(event) => setSelectedLoanId(event.target.value)}>
              <option value="">No loan selected</option>
              {loans.map((loan) => (
                <option key={loan.id} value={loan.id}>
                  {loan.lender_name} - {loan.loan_type}
                </option>
              ))}
            </select>
          </label>

          {recommendation && selectedLoan ? (
            <>
              <div className="metrics">
                <Metric icon={IndianRupee} label="Monthly surplus" value={money.format(recommendation.monthly_surplus)} />
                <Metric icon={Gauge} label="EMI ratio" value={`${recommendation.emi_ratio}%`} />
                <Metric icon={AlertCircle} label="Stress level" value={recommendation.stress_level} tone="warning" />
                <Metric icon={Landmark} label="Suggested settlement" value={money.format(recommendation.suggested_settlement_amount)} />
              </div>
              <div className="recommendation">
                <h3>{recommendation.settlement_percentage}% settlement target</h3>
                <p>
                  Recommended monthly offer: <strong>{money.format(recommendation.recommended_monthly_offer)}</strong>
                </p>
                <ul>
                  {recommendation.insights.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
              <button className="secondary" onClick={generateNegotiation} disabled={loading}>
                <FileText size={18} />
                Generate Negotiation Letter
              </button>
            </>
          ) : (
            <p className="empty">Add a loan to view settlement recommendations.</p>
          )}
        </section>
      </section>

      <section className="layout lower">
        <section className="panel wide">
          <div className="panel-title">
            <FileText size={20} />
            <h2>AI Negotiation Output</h2>
          </div>
          {negotiation ? (
            <div className="letter">
              <h3>Strategy</h3>
              <p>{negotiation.strategy}</p>
              <h3>Settlement Request Letter</h3>
              <pre>{negotiation.letter}</pre>
            </div>
          ) : (
            <p className="empty">Choose a saved loan and generate a lender-ready negotiation draft.</p>
          )}
        </section>

        <section className="panel history">
          <div className="panel-title">
            <Gauge size={20} />
            <h2>History</h2>
          </div>
          {history.length ? (
            history.map((item) => (
              <article key={item.id}>
                <strong>Loan #{item.loan_id}</strong>
                <span>{new Date(item.created_at).toLocaleString()}</span>
              </article>
            ))
          ) : (
            <p className="empty">No negotiation history yet.</p>
          )}
        </section>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);

