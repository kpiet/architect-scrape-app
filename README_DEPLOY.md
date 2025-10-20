# Architects Web App (RIBA & ARB)

A Flask web app to scrape architects from **RIBA** (practices) and **ARB** (individuals), aiming to extract **decision-maker names** from RIBA practice profiles when available.

## Run locally
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
# open http://localhost:5000
```

## Deploy on Render (free/cheap)
1. Push these files to a GitHub repo.
2. Create a new **Web Service** on Render:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
3. Set environment `PYTHON_VERSION=3.11.9` (optional).

## Compliance & Politeness
- Always check each site's **Terms of Use** and **robots.txt**.
- Use polite delays and avoid overloading servers.
- You are responsible for lawful use and GDPR compliance.

## Notes
- RIBA HTML/structure may change; the scraper includes fallback selectors and TODOs for quick tweaks.
- For heavy/JS-rendered pages or rate limits, consider switching to Playwright/Selenium and adding a task queue (e.g., RQ/Celery) in the future.
