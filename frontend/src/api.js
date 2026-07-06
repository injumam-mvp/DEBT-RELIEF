const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || "Request failed");
  }

  return response.json();
}

export const api = {
  getLoans: () => request("/loans"),
  createLoan: (payload) => request("/loans", { method: "POST", body: JSON.stringify(payload) }),
  getRecommendation: (loanId) => request(`/loans/${loanId}/recommendation`),
  createNegotiation: (loanId) => request(`/loans/${loanId}/negotiation`, { method: "POST" }),
  getNegotiations: () => request("/negotiations"),
};

