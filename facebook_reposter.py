from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import requests

from config import Settings
from storage import PostStore

logger = logging.getLogger(__name__)


@dataclass
class SourcePost:
    post_id: str
    page_id: str
    message: str
    permalink_url: str | None
    created_time: str | None


class FacebookReposter:
    def __init__(self, settings: Settings, store: PostStore):
        self.settings = settings
        self.store = store

    @property
    def _graph_url(self) -> str:
        return f"{self.settings.graph_api_base_url}/{self.settings.graph_api_version}"

    def sync_once(self) -> dict[str, Any]:
        if not self.settings.source_page_ids:
            return {"status": "skipped", "reason": "No SOURCE_PAGE_IDS configured."}

        synced = 0
        skipped = 0
        errors: list[str] = []

        for source_page_id in self.settings.source_page_ids:
            try:
                posts = self._get_posts_from_source_page(source_page_id)
            except Exception as exc:  # noqa: BLE001
                message = f"Failed to fetch posts from {source_page_id}: {exc}"
                errors.append(message)
                logger.exception(message)
                continue

            for post in posts:
                if self.store.already_reposted(post.post_id):
                    skipped += 1
                    continue

                try:
                    destination_post_id = self._publish_to_destination(post)
                    self.store.mark_reposted(
                        source_post_id=post.post_id,
                        source_page_id=post.page_id,
                        destination_post_id=destination_post_id,
                    )
                    synced += 1
                except Exception as exc:  # noqa: BLE001
                    message = f"Failed to repost {post.post_id}: {exc}"
                    errors.append(message)
                    logger.exception(message)

        return {
            "status": "completed",
            "synced": synced,
            "skipped": skipped,
            "errors": errors,
        }

    def _get_posts_from_source_page(self, page_id: str) -> list[SourcePost]:
        url = f"{self._graph_url}/{page_id}/posts"
        params = {
            "fields": "id,message,permalink_url,created_time",
            "limit": self.settings.max_posts_per_page,
            "access_token": self.settings.source_page_token,
        }
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        data = payload.get("data", [])

        posts: list[SourcePost] = []
        for item in data:
            post_id = item.get("id")
            if not post_id:
                continue
            posts.append(
                SourcePost(
                    post_id=post_id,
                    page_id=page_id,
                    message=item.get("message", "").strip(),
                    permalink_url=item.get("permalink_url"),
                    created_time=item.get("created_time"),
                )
            )
        posts.sort(key=lambda p: p.created_time or "")
        return posts

    def _publish_to_destination(self, post: SourcePost) -> str | None:
        if not self.settings.destination_page_id:
            raise ValueError("Missing DESTINATION_PAGE_ID")
        if not self.settings.destination_page_token:
            raise ValueError("Missing DESTINATION_PAGE_TOKEN")

        url = f"{self._graph_url}/{self.settings.destination_page_id}/feed"
        message = post.message or ""
        if post.permalink_url:
            suffix = f"\n\nOriginal post: {post.permalink_url}"
            message = f"{message}{suffix}".strip()

        params = {
            "message": message,
            "access_token": self.settings.destination_page_token,
        }
        response = requests.post(url, data=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        return payload.get("id")
