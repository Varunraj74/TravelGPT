# Smart Travel Planner AI

A Flask-based AI travel planner powered by IBM watsonx.ai (Granite models).

---

## Quick Start (Local)

```bash
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
copy .env.example .env       # Windows
# cp .env.example .env       # macOS / Linux
# Then edit .env with your IBM watsonx credentials

# 4. Run
python app.py
# → http://localhost:5000
```

---

## Deployment

> **Key rule:** never commit the `venv/` folder or `.env` file.  
> Set all secrets as environment variables in the platform dashboard.

### Why was it crashing?

| Root Cause | Fix Applied |
|---|---|
| `ibm-watsonx-ai` pulls numpy/pandas/scipy → ~600 MB, OOM on free tier | Added `psycopg2-binary`; app already lazy-loads the SDK so it boots fine |
| No `Procfile` — platforms couldn't start the app | Created `Procfile` with gunicorn |
| `postgres://` URL from Render rejected by SQLAlchemy 2.x | `config.py` now rewrites it to `postgresql://` automatically |
| `FLASK_ENV=development` defaulting in prod → debug restarts | `app.py` now validates the env value and maps correctly |
| `venv/` directory committed → install conflicts | Added `.gitignore` |

---

### Deploy to Render (Recommended Free Option)

1. Push your code to GitHub (**without** `venv/` and `.env`).
2. Go to [render.com](https://render.com) → **New Web Service** → connect your repo.
3. Render will detect `render.yaml` automatically. Click **Apply**.
4. In **Environment Variables**, add:
   - `WATSONX_API_KEY` — your IBM Cloud API key
   - `WATSONX_PROJECT_ID` — your watsonx project ID
5. Deploy. Render provisions a free PostgreSQL database automatically.

**Manual settings (if not using render.yaml):**

| Setting | Value |
|---|---|
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120 --preload` |
| FLASK_ENV | `production` |
| FLASK_DEBUG | `false` |

---

### Deploy to Railway

1. Push to GitHub (**without** `venv/` and `.env`).
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**.
3. Add a **PostgreSQL** plugin — Railway auto-sets `DATABASE_URL`.
4. In **Variables**, add:
   - `FLASK_ENV` = `production`
   - `FLASK_DEBUG` = `false`
   - `SECRET_KEY` = any long random string
   - `WATSONX_API_KEY` = your IBM Cloud API key
   - `WATSONX_PROJECT_ID` = your watsonx project ID
   - `WATSONX_URL` = `https://us-south.ml.cloud.ibm.com`
   - `WATSONX_MODEL_ID` = `ibm/granite-3-8b-instruct`
5. Deploy. `railway.toml` sets the start command automatically.

---

### Deploy to Vercel

Vercel is primarily for static/serverless — **not recommended** for this Flask app (SQLAlchemy + long-running gunicorn). Use Render or Railway instead.

---

### Memory / Plan Notes

`ibm-watsonx-ai` installs numpy, pandas, and IBM COS SDK as transitive dependencies (~550 MB installed). This means:

- **Render free tier (512 MB RAM)** — may be tight. If it OOMs, upgrade to the $7/month Starter plan.
- **Railway Starter ($5 credit/month)** — typically enough.
- The app boots and falls back to rule-based responses if watsonx credentials are missing, so it will always start even without API keys.

---

## Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `FLASK_ENV` | Yes | `production` on hosted platforms |
| `SECRET_KEY` | Yes | Long random string for session signing |
| `DATABASE_URL` | Yes (prod) | PostgreSQL URL (set automatically by Render/Railway) |
| `WATSONX_API_KEY` | For AI | IBM Cloud API key |
| `WATSONX_PROJECT_ID` | For AI | watsonx project ID |
| `WATSONX_URL` | No | Defaults to `https://us-south.ml.cloud.ibm.com` |
| `WATSONX_MODEL_ID` | No | Defaults to `ibm/granite-3-8b-instruct` |

---

## Project Structure

```
smart_travel_planner/
├── app.py              # Flask app factory + entry point
├── config.py           # Config classes (dev / production)
├── extensions.py       # db + login_manager singletons
├── Procfile            # gunicorn start command (Render/Heroku)
├── render.yaml         # Render IaC config
├── railway.toml        # Railway config
├── runtime.txt         # Python version pin
├── requirements.txt    # Dependencies
├── models/             # SQLAlchemy models
├── routes/             # Flask blueprints
├── utils/
│   ├── watsonx_ai.py   # IBM Granite integration
│   ├── weather.py      # Open-Meteo weather
│   └── pdf_generator.py
├── templates/          # Jinja2 HTML templates
└── static/             # CSS, JS, images
```
