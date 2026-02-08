import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    app_port: int
    app_host: str
    graph_api_version: str
    graph_api_base_url: str
    source_page_ids: list[str]
    source_page_token: str
    destination_page_id: str
    destination_page_token: str
    sync_interval_minutes: int
    max_posts_per_page: int
    sqlite_path: str


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def load_settings() -> Settings:
    source_ids = _split_csv(os.getenv("SOURCE_PAGE_IDS", ""))
    return Settings(
        app_port=int(os.getenv("APP_PORT", "8080")),
        app_host=os.getenv("APP_HOST", "0.0.0.0"),
        graph_api_version=os.getenv("GRAPH_API_VERSION", "v20.0"),
        graph_api_base_url=os.getenv(
            "GRAPH_API_BASE_URL", "https://graph.facebook.com"
        ),
        source_page_ids=source_ids,
        source_page_token=os.getenv("SOURCE_PAGE_TOKEN", ""),
        destination_page_id=os.getenv("DESTINATION_PAGE_ID", ""),
        destination_page_token=os.getenv("DESTINATION_PAGE_TOKEN", ""),
        sync_interval_minutes=int(os.getenv("SYNC_INTERVAL_MINUTES", "15")),
        max_posts_per_page=int(os.getenv("MAX_POSTS_PER_PAGE", "5")),
        sqlite_path=os.getenv("SQLITE_PATH", "reposter.db"),
    )
