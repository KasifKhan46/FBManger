import sqlite3
from contextlib import contextmanager


class PostStore:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._initialize()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()

    def _initialize(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reposted_posts (
                    source_post_id TEXT PRIMARY KEY,
                    source_page_id TEXT NOT NULL,
                    destination_post_id TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def already_reposted(self, source_post_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT 1 FROM reposted_posts WHERE source_post_id = ?",
                (source_post_id,),
            )
            return cursor.fetchone() is not None

    def mark_reposted(
        self,
        source_post_id: str,
        source_page_id: str,
        destination_post_id: str | None,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO reposted_posts
                (source_post_id, source_page_id, destination_post_id)
                VALUES (?, ?, ?)
                """,
                (source_post_id, source_page_id, destination_post_id),
            )
            conn.commit()
