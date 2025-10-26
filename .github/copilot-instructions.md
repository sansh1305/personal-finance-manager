## Repo overview — what matters

- Frontend: `frontend/` — Create React App (react-scripts). Key files:
  - `frontend/package.json` — start/build/test scripts (use `npm install` then `npm start`).
  - `frontend/src/App.jsx` — central theming (MUI ThemeProvider), router (react-router-dom v6), and layout wiring (Navbar + Sidebar + pages).
  - `frontend/src/pages/*` — page components (Dashboard, AddExpense, ExpenseHistory, Chatbot, Profile). Use these for feature placements.
  - `frontend/src/components/*` — shared UI (Navbar, Sidebar). `Sidebar` exports `drawerWidth` used across layout.
  - `frontend/src/utils/colorUtils.js` — small project utility used by components (follow existing helpers rather than re-implementing palette logic).

- Backend: `backend/` — Python / Flask service with SQLAlchemy (see `backend/requirements.txt`). There is no committed run-script here; typical workflow is to create and activate a venv, `pip install -r requirements.txt`, then run the Flask app (look for the Flask entrypoint — e.g. `app.py` or `wsgi.py`). If no entry exists, confirm the server entrypoint with maintainers.

## Big-picture architecture

- Single-page React frontend (CRA) communicates with a Flask backend (RESTful APIs are expected). Frontend uses React Router (v6) for routes and Material UI (MUI v7) for theming and components. Charts use `recharts` and date handling uses `dayjs`.
- State and data flow: pages fetch run-time data from backend endpoints (not included in the frontend code shown). UI files under `pages/` are the primary places to wire API calls and map server responses to charts/cards.

## Agent instructions — what to do first

1. Don't change CRA build plumbing unless the user asks to `eject` — `frontend/package.json` uses `react-scripts` (5.x). Keep modifications inside `src/`.
2. When adding UI code, follow the existing layout pattern: add a file under `frontend/src/pages/` and export a React component; register its route in `frontend/src/App.jsx`.
   - Example: to add `/settings`, create `frontend/src/pages/Settings.jsx`, then add `<Route path="/settings" element={<Settings/>} />` in `App.jsx`.
3. Use MUI theming values from `App.jsx` (palette, typography, component overrides). Prefer `useTheme()` where appropriate and `resolveColor(theme, 'key')` from `utils/colorUtils.js` for consistent colors.
4. Follow present component conventions: small, focused components in `components/`, page-level composition in `pages/`. Reuse `Sidebar` and `Navbar` patterns for layout consistency.

## Build, run, and test (developer workflows)

- Frontend (developer):
  - Install dependencies: `cd frontend; npm ci` (or `npm install` if you need to add packages).
  - Run dev server: `npm start` (CRA serves at http://localhost:3000 by default).
  - Run tests: `npm test` (uses react-scripts test runner).
  - Build for production: `npm run build` (outputs `frontend/build`).

- Backend (developer):
  - Create venv and install: `python -m venv .venv; .\\.venv\\Scripts\\Activate.ps1; pip install -r backend/requirements.txt` (Windows PowerShell example).
  - Find the Flask entrypoint (search for `app = Flask(` or a file named `app.py`/`wsgi.py`). If found, set `FLASK_APP` and run `flask run` or run the entry module directly (e.g. `python backend/app.py`). If you can't find it, ask the repo owner which file starts the server.

## Patterns & conventions specific to this repo

- Routing: react-router-dom v6 (use `element` prop and `Routes` wrapper). See `App.jsx`.
- The project centralizes theme customizations in `App.jsx` (do not duplicate palette values elsewhere).
- Components are MUI-first: prefer MUI building blocks (AppBar, Toolbar, Paper, Card, etc.). Recharts is used for charts — follow existing chart props (ResponsiveContainer, CartesianGrid, Tooltip) as in `Dashboard.jsx`.
- Avoid committed virtual environments: a `backend/venv/` appears present. Do not modify or rely on committed venv binaries; create a fresh venv locally.

## Integration points & external dependencies

- Frontend: MUI, Recharts, React Router v6, Day.js.
- Backend: Flask, Flask-CORS, Flask-SQLAlchemy, SQLAlchemy. DB models and migrations (if present) will live in `backend/` (search for `models`, `migrations`, or `alembic` if needed).

## Useful code pointers (search targets)

- Find layout and routes: `frontend/src/App.jsx`.
- Find shared UI: `frontend/src/components/` (Navbar, Sidebar).
- Find charts and data-mapping examples: `frontend/src/pages/Dashboard.jsx`.
- Check backend dependencies: `backend/requirements.txt`.
- Look for server entrypoint: grep for `app = Flask` in `backend/`.

## When in doubt — ask these quick questions

- Where is the Flask app entrypoint (file name)?
- Are there any environment variables required to call backend APIs (base URL, API keys)?
- Is the committed `backend/venv/` intended to be present, or should it be ignored? (If ignored, update `.gitignore`.)

---
If this looks good I will commit it. Tell me any missing files or conventions you want surfaced (e.g., API endpoint examples, DB locations, or CI commands) and I will update the instructions.
