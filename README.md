# SkillLens

SkillLens is one place for placement preparation. It shows where you stand in the six areas a placement asks for, what you lack for the kind of company you are aiming at, and what to do today. You can practise, take mocks and learn on the site, and your work on other coding sites counts too.

| Area | Where the score comes from |
|------|----------------------------|
| DSA | Quizzes, coding problems with real tests, and an estimate from what you solved on other sites |
| Core CS | Quizzes and SQL queries on DBMS, operating systems, networks and OOP |
| Aptitude | Quantitative, logical and verbal quizzes |
| Projects | A checklist per project (self-reported) |
| Interview | AI-scored mock interviews, or your own rating of practice answers (counts for up to 70%) |
| Profile | Resume checklist and connected accounts |

## What is in it

**See where you are**

- **Dashboard**: a map with one line per area and one stop per skill, today's tasks, the biggest gaps, solved counts and ratings from every site, activity, and what is coming up
- **Gap analysis**: every gap in order of the points it adds, with the reason and the page that fixes it
- **Coding profiles**: LeetCode, Codeforces and GitHub sync from public data, by topic, difficulty and rating history. CodeChef, HackerRank and GeeksforGeeks have no public API, so you type those numbers in
- **Contests**: upcoming rounds, with a calendar file to download

**Prepare**

- **Study plan**: give a date, minutes a day and study days. Daily tasks come from your own gaps and refill as scores change
- **Learn**: a lesson for each skill: the idea, code to remember, a worked example, common mistakes, and questions to check yourself
- **Practice**: 200 coding problems in Python, Java, C++ and JavaScript against real tests, 40 SQL problems on a live SQLite database, and about 1,000 quiz questions, all in the browser
- **Problem sheet**: 170 well-known interview problems in learning order, each with a version to solve here. Solves here tick the sheet, and so do recent ones on LeetCode
- **Online tests**: timed coding, aptitude and core CS sections, in the style of 14 companies, with a verdict on whether you would likely clear the round. Untimed checks measure what is still unknown
- **Revision**: what you got wrong comes back on a widening schedule

**Get hired**

- **Companies**: usual rounds for 14 companies or company types, and how ready you are for each
- **Mock interview**: asks a question, reads your answer, follows up, and gives feedback. With an Anthropic key it scores content, structure and clarity. Without one, it uses a checklist and gives no score
- **Question bank**: what the interviewer is listening for, a two-minute timer, and a recording that never leaves the tab
- **Projects**: import a GitHub repo and check whether you can defend it
- **Resume check**: reads a PDF in the browser and compares it with a job description. Nothing is uploaded
- **Applications**: a board from wishlist to offer, with the next date and the result of each real round

**With your college**

- **Batches**: a placement officer starts a batch and shares a code. Students see exactly what is shared before they join, and can leave at any time
- **Weekly report**: on the Gap analysis page, and by email for those who ask

Press Ctrl K (or Cmd K) anywhere to jump to a page, topic or problem.

## How scoring works

```mermaid
flowchart LR
  A[Answer or solve] --> B[Evidence]
  B --> C[Skill score]
  C --> D[Area score]
  D --> E[Placement score]
  C --> F[What to do next]
```

- A skill score is the share of results you got right. Recent results count more (21-day half-life), and a small prior stops one lucky answer from looking like mastery.
- Two direct results are enough for a skill score. Three measured skills are enough for an area score.
- A skill with no results here gets an estimate from the problems you solved elsewhere. Estimates stop at 75%, are marked as such, and fade as your own results come in.
- The placement score weights each area for your target. An unmeasured area counts as 0 and shows a dash, so it is never mistaken for a low score.
- The score is split into points that are proven (answers marked here, timed tests, AI-scored interviews) and points that rest on your word or an estimate.
- Every rule is deterministic, with one exception: a learner can choose to have an AI model rate interview answers from 1 to 5.
- Learners can record how real rounds went. `python -m app.tools.calibration` compares those results with the score on the day, as totals only. Until enough results come in, the test verdicts and weights are our estimates.

## Architecture

```mermaid
flowchart TB
  Browser[Browser / Next.js App Router]
  Next[Next.js rewrite /api/*]
  FastAPI[FastAPI routers]
  Services[Service layer]
  Domain[Domain logic]
  Repos[Repository layer]
  PG[(PostgreSQL)]

  Browser --> Next --> FastAPI --> Services --> Repos --> PG
  Services --> Domain
```

| Layer | Responsibility |
|-------|----------------|
| Routers | HTTP, auth deps, response models |
| Services | Orchestration, transactions |
| Domain | Pure scoring: evidence, mastery, recommendations |
| Repositories | SQLAlchemy queries |
| Models | ORM + PostgreSQL schema |

## Tech stack

| Area | Technology |
|------|------------|
| Frontend | Next.js 15, React, TypeScript, Tailwind CSS |
| Backend | Python 3.12+, FastAPI |
| Database | PostgreSQL 16 (Docker Compose) |
| Auth | JWT in httpOnly cookies (access + refresh rotation) |
| Migrations | Alembic |
| Testing | pytest, Vitest, Testing Library |
| Linting | Ruff, ESLint |

## Target profiles

`product-sde`, `service-sde` and `startup-fullstack` are SkillLens models, not any company's official criteria. Weights and minimum bars live in `backend/app/seed/readiness_data.py`.

## Running code

`frontend/public/runner.js` runs solutions in a Web Worker in the learner's own browser. JavaScript runs directly and Python runs through Pyodide, which is downloaded from jsDelivr on first use. C++ is compiled by Clang (from jsDelivr) and Java by a Java compiler (served from this site), both as WebAssembly. The first C++ run downloads about 40 MB and the first Java run about 8 MB; the browser may keep them. Java needs Chrome 119, Firefox 120 or Safari 18.2, or newer. SQL runs on sql.js, served from this site (`npm run dev` and `npm run build` copy it into `public/`). Nothing is executed on the server. The result is reported by the browser, so treat it as practice and not as a proctored test.

## Security

- httpOnly cookies for tokens; `Secure` flag in production
- Production startup fails if `JWT_SECRET_KEY` is missing or insecure
- User-scoped queries for attempts, evidence, mastery, recommendations
- Login is limited to 8 failed tries per email and address in 15 minutes
- Reset links work once, for an hour. Changing the password signs out every other device
- Learners can delete their account and everything in it
- Nothing is sent to an AI service unless the learner chooses the AI interviewer for that interview. Their name and email are never included
- Correct answers and explanations are sent only after an answer is submitted
- Global 500 handler returns generic message (no stack traces to clients)
- Structured logging without passwords or tokens

## Testing

```powershell
# Backend (requires PostgreSQL)
cd backend
pytest

# Frontend
cd frontend
npm test
npx tsc --noEmit
npm run lint
npm run build
```

The backend suite includes a reference solution for every coding and SQL problem, checked against its test cases. Expected answers for newer problems and for aptitude, scheduling and network sums are computed by code, not typed.

## Local setup

### Prerequisites

- Docker Desktop (PostgreSQL)
- Python 3.12+
- Node.js 22.13+

### 1. Environment

```powershell
Copy-Item .env.example .env
```

### 2. Database

```powershell
docker compose up -d
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m alembic upgrade head
python -m app.seed
```

### 3. Backend

```powershell
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Health: `GET http://localhost:8000/api/health` → `{ "status": "ok" }`

### 4. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Next.js rewrites `/api/*` to the backend.

## Deploy (CV / live demo)

One Render web service. No Blueprint. No Hugging Face. Database is Neon (Render no longer has free Postgres).

Site: https://sl-manish1671.onrender.com. The older `skilllens-manish1671-web` address forwards there.

Login after deploy: `demo@skilllens.local` / `demo12345`

Each start runs the database migrations, then brings the questions and lessons up to date. Learner data is kept.

**Back up first when a release adds a migration.** An older version will not start on a newer database, so going back needs both:

1. In Neon, create a branch of the production branch before you deploy. That is the backup.
2. To go back, set `DATABASE_URL` in Render to the backup branch's connection string, then roll back to the earlier deploy. Anything learners did after the backup stays in the newer database.

### Production Docker (any VPS)

```powershell
# 32+ character secret
$env:JWT_SECRET_KEY = "replace-with-a-long-random-secret-value"
$env:SKILLENS_DEMO_PASSWORD = "the-password-you-will-put-on-your-cv"

docker compose -f docker-compose.prod.yml up --build -d
```

Site: [http://localhost:3000](http://localhost:3000)

Demo login: `demo@skilllens.local` / `$env:SKILLENS_DEMO_PASSWORD`

Put HTTPS in front of port 3000 (Caddy, nginx, Cloudflare Tunnel, or a PaaS). Production cookies are `Secure` and will not work on plain HTTP.

## Demo account

SkillLens can seed a deterministic interviewer demo learner. History is created through the real attempt → evidence → mastery → recommendation pipeline — it is not inserted as fake scores.

Set a password in the environment (do not commit a real password):

```powershell
$env:SKILLENS_DEMO_PASSWORD = "your-local-demo-password"
```

```bash
export SKILLENS_DEMO_PASSWORD="your-local-demo-password"
```

The command fails clearly if `SKILLENS_DEMO_PASSWORD` is missing.

Seed (idempotent; resets only the demo user's learner data):

```powershell
cd backend
python -m app.seed.demo
```

Then log in as:

- **Email:** `demo@skilllens.local`
- **Display name:** Alex
- **Password:** the value of `SKILLENS_DEMO_PASSWORD`

Re-running the command wipes that user's attempts, evidence, mastery, snapshots, and recommendations, then replays the same scripted history. Catalog problems, skills, topics, and other users are left intact.

## Optional services

The site works without these. Pages say so when one is missing.

| Turns on | Set |
|----------|-----|
| AI interviewer | `ANTHROPIC_API_KEY` from the Claude Console. Every scored answer is billed to you, so `AI_DAILY_PER_LEARNER` (20) and `AI_DAILY_TOTAL` (200) cap it. The default model, Claude Opus 5.6, needs an organization with 30-day data retention |
| Password reset and email confirmation | `EMAIL_FROM` (an address your provider has verified) and `BREVO_API_KEY`, or `SMTP_HOST` and its login. Set `PUBLIC_URL` unless you are on Render |
| Weekly reports and reminders | The email settings, `JOBS_SECRET`, and something that calls `POST /api/jobs/digest` daily. `.github/workflows/digest.yml` does it once you add `SITE_URL` and `JOBS_SECRET` to the repository |

Render's free plan blocks SMTP ports, so use the Brevo key there. It also sleeps when idle, so the first visit takes up to a minute. Use a paid plan before a real batch joins.

Without email, reset a password with `python -m app.tools.reset_link student@example.com` and give the link to its owner.

## Environment variables

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `TEST_DATABASE_URL` | Test database URL |
| `JWT_SECRET_KEY` | **Required in production** (32+ chars) |
| `APP_ENV` | `development` or `production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token TTL (default 15) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token TTL (default 7) |
| `CORS_ORIGINS` | Comma-separated origins for split deploys |
| `NEXT_PUBLIC_API_URL` | Backend URL for Next.js rewrite |
| `GITHUB_TOKEN` | Optional. A token with no scopes raises GitHub's limit from 60 to 5,000 lookups an hour |
| `LOG_LEVEL` | Logging level (default INFO) |
| `SKILLENS_DEMO_PASSWORD` | Password for the local demo account (`python -m app.seed.demo`) |

## Production commands

```powershell
# Migrate
cd backend && python -m alembic upgrade head

# Seed catalog (local). Production Docker uses `python -m app.seed.bootstrap`
# which updates content in place and never deletes learner data.
python -m app.seed

# Backend
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Frontend
cd frontend && npm run build && npm start
```

## Trade-offs

- **Synchronous recommendations** — simple and transactional; no Redis/workers
- **Direct prerequisite checks only** — no full-graph propagation per request
- **Code runs in the browser** — free and safe for the server, but a learner could fake a result
- **No list of single sessions** — a password change ends all of them, but one device cannot be signed out alone

## Future improvements

- Server-side judging
- Organization / admin CMS
- Recommendation pruning / archival

## License

Not specified — add a `LICENSE` file when you choose one.
