# NEXUS (core-2)

Cyberpunk-styled dashboard for tracking online accounts, email addresses and free trials, with JWT auth and a dashboard stats view. Built with FastAPI + MongoDB (backend) and React/CRA + Tailwind (frontend).

## Setup

Backend:
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set MONGO_URL, DB_NAME, JWT_SECRET_KEY
uvicorn server:app --reload --port 8001
```

Frontend:
```bash
cd frontend
npm install
npm start
```

## Tests
`backend_test.py` is an HTTP integration suite against a running backend:
```bash
NEXUS_API_URL=http://localhost:8001/api NEXUS_TEST_PASSWORD=<any> python backend_test.py
```

## Security
Always set `JWT_SECRET_KEY` and `CORS_ORIGINS` in production; the code falls back to insecure defaults otherwise.

## License
MIT, see LICENSE.
