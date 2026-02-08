import logging

from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, jsonify

from config import load_settings
from facebook_reposter import FacebookReposter
from storage import PostStore

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

settings = load_settings()
store = PostStore(settings.sqlite_path)
reposter = FacebookReposter(settings=settings, store=store)

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/sync-now")
def sync_now():
    result = reposter.sync_once()
    return jsonify(result)


scheduler = BackgroundScheduler()
scheduler.add_job(reposter.sync_once, "interval", minutes=settings.sync_interval_minutes)
scheduler.start()


if __name__ == "__main__":
    app.run(host=settings.app_host, port=settings.app_port)
