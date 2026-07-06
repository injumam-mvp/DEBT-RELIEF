# AI Powered Debt Relief & Financial Recovery Platform

Full-stack local web app for borrower debt management, settlement recommendation, AI-assisted negotiation letters, financial health tracking, and negotiation history.

## Tech Stack

- React.js with Vite
- FastAPI and Python
- SQLite
- SQLAlchemy ORM
- Google Gemini API, optional for local AI text generation

## Project Structure

```text
backend/
  app/
    main.py
    database.py
    models.py
    schemas.py
    ai_service.py
  requirements.txt
  .env.example
frontend/
  src/
    main.jsx
    api.js
    styles.css
  package.json
  .env.example
```

## Local Setup

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The backend runs at `http://127.0.0.1:8000`.

To enable Gemini, add your key in `backend/.env`:

```env
GEMINI_API_KEY=your_key_here
```

Without a key, the platform still runs locally and uses built-in settlement and letter-generation logic.

### Frontend

Open a second terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

The frontend runs at `http://127.0.0.1:5173`.

## Core Features

- Add borrower and loan details
- Analyze EMI ratio, monthly surplus, debt stress, and settlement targets
- Generate settlement recommendations
- Generate lender negotiation strategy and settlement request letter
- Store loan records and negotiation history in SQLite

## API Endpoints

- `GET /health`
- `POST /loans`
- `GET /loans`
- `GET /loans/{loan_id}/recommendation`
- `POST /loans/{loan_id}/negotiation`
- `GET /negotiations`
