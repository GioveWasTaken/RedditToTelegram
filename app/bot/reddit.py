"""Client Reddit async."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional
import random

import httpx


@dataclass
class RedditPost:
    """Rappresenta un post Reddit."""
    url: str
    title: str
    subreddit: str
    created_utc: float
    post_data: dict  # Dati completi per estrazione v.redd.it


class RedditClient:
    """Client async per Reddit API."""

    def __init__(self):
        self.client: Optional[httpx.AsyncClient] = None
        self.user_agent = "RTT/2.0 (Reddit-To-Telegram Bot)"

    async def _get_client(self) -> httpx.AsyncClient:
        """Ottiene o crea il client HTTP."""
        if self.client is None or self.client.is_closed:
            self.client = httpx.AsyncClient(
                timeout=15.0,
                headers={"User-Agent": self.user_agent}
            )
        return self.client

    async def close(self):
        """Chiude il client HTTP."""
        if self.client and not self.client.is_closed:
            await self.client.aclose()

    async def get_top_posts(
        self,
        subreddit: str,
        limit: int = 100,
        time_filter: str = "day"
    ) -> List[RedditPost]:
        """
        Ottiene i top post da un subreddit.

        Args:
            subreddit: Nome del subreddit
            limit: Numero massimo di post
            time_filter: Periodo (hour, day, week, month, year, all)
        """
        url = f"https://www.reddit.com/r/{subreddit}/top/.json"
        params = {"t": time_filter, "limit": limit}

        try:
            client = await self._get_client()
            response = await client.get(url, params=params)

            if response.status_code != 200:
                return []

            data = response.json()
            posts = []

            for child in data.get("data", {}).get("children", []):
                post_data = child.get("data", {})
                posts.append(RedditPost(
                    url=post_data.get("url", ""),
                    title=post_data.get("title", ""),
                    subreddit=subreddit,
                    created_utc=post_data.get("created_utc", 0),
                    post_data=post_data
                ))

            return posts

        except Exception:
            return []

    async def get_random_post_from_subreddits(
        self,
        subreddits: List[str],
        exclude_urls: set,
        max_age_hours: int = 24
    ) -> Optional[RedditPost]:
        """
        Ottiene un post casuale dai subreddit specificati.

        Args:
            subreddits: Lista di subreddit
            exclude_urls: URL da escludere (già inviati)
            max_age_hours: Età massima del post in ore
        """
        now = datetime.utcnow()
        min_time = now - timedelta(hours=max_age_hours)

        # Mischia i subreddit per varietà
        shuffled = random.sample(subreddits, len(subreddits))

        for subreddit in shuffled:
            posts = await self.get_top_posts(subreddit)

            # Filtra e mischia i post validi
            valid_posts = [
                p for p in posts
                if datetime.utcfromtimestamp(p.created_utc) > min_time
                and p.url not in exclude_urls
            ]

            if valid_posts:
                random.shuffle(valid_posts)
                return valid_posts[0]

        return None


# Istanza globale
reddit_client = RedditClient()
