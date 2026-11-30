# Asra's AI Assistant

A full-stack career-learning assistant built with FastAPI, MongoDB, and a static HTML/CSS/JavaScript frontend.

## Project structure

- `backend/` — FastAPI routes, MongoDB persistence, resume analysis, tutoring, tests, job tracking and learning features.
- `frontend/` — profile setup, dashboard, AI tutor, practice tests, performance analytics, resume/ATS tools, jobs, interviews, planner, learning plans, notes and achievements.
- `render.yaml` — Render web-service configuration.

## Local setup (Windows)

1. Install Python 3.13.
2. Open a terminal in the project folder and run:

   ```powershell
   py -3.13 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Copy `backend/.env.example` to `backend/.env` and enter your own MongoDB URI and Gemini API key. Never commit this file.
4. Start the app by double-clicking `start_website.bat`.
5. Open `http://localhost:5501/`. API documentation is at `http://127.0.0.1:8018/docs`.

The shared `frontend/api-config.js` points local frontend pages to port 8018 and uses the same-origin API on Render. Local CORS also handles Chrome private-network preflight requests. The `/api/health` endpoint checks MongoDB availability and is used by Render health checks.

## Render deployment

The `render.yaml` file configures the FastAPI service. In the Render service environment, set:

- `MONGODB_URI` — your MongoDB Atlas connection string.
- `MONGODB_DB_NAME` — defaults to `Asra_ai_assistant` in the blueprint.
- `GEMINI_API_KEY` — your Gemini API key.

The MongoDB driver and CA bundle are pinned/installed in `requirements.txt` for Python 3.13 compatibility and Atlas TLS verification. If `/api/health` reports `database: unavailable`, check the Render service logs and Atlas connection/network settings before relying on saved user data.

Do not put secrets in source files or commit `.env` files. The backend serves the frontend static files from the same Render origin.

## Security and uploaded files

Resume uploads are private user data. The `backend/uploads/` directory is excluded from source control and deployment packages. Keep backups of user documents separately and securely.
