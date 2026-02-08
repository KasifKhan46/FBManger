# Facebook Page Reposter

A simple app that reads posts from **3 source Facebook pages** and reposts them to your destination Facebook page.

## What this app does

- Polls posts from the pages listed in `SOURCE_PAGE_IDS`.
- Keeps a local SQLite history to avoid reposting the same source post twice.
- Reposts text content to your page and appends the source permalink for traceability.
- Exposes:
  - `GET /health`
  - `POST /sync-now` (manual trigger)
- Also syncs on a timer (`SYNC_INTERVAL_MINUTES`).

## Important Facebook API limitations

For production, you must use a Meta app in **Live mode**, valid page tokens, and approved permissions.

Typical permissions you may need:
- `pages_read_engagement`
- `pages_read_user_content`
- `pages_manage_posts`

Depending on your account/app setup, additional review/permissions may be required by Meta.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy env template:
   ```bash
   cp .env.example .env
   ```
4. Fill `.env` with real page IDs and tokens.
5. Run:
   ```bash
   python app.py
   ```

## Usage

- Health check:
  ```bash
  curl http://localhost:8080/health
  ```
- Run sync now:
  ```bash
  curl -X POST http://localhost:8080/sync-now
  ```

## Notes

- This starter implementation reposts text + source link. Exact media duplication (photos/videos/reels) may need extra API endpoints and handling per media type.
- Store secrets only in environment variables, never in source control.
