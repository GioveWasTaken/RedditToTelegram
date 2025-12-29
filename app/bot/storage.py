"""Persistenza dati per il bot."""
import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional


class PostRepository:
    """Gestisce la persistenza dei post inviati e del contatore."""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.sent_posts_path = self.data_dir / "sent_posts.json"
        self.tracker_path = self.data_dir / "tracker.json"
        self._lock = asyncio.Lock()
        self._sent_posts: Dict[str, str] = {}
        self._counter: int = 0
        self._last_cleanup: Optional[datetime] = None

    async def load(self):
        """Carica i dati da file."""
        async with self._lock:
            # Carica post inviati
            if self.sent_posts_path.exists():
                try:
                    with open(self.sent_posts_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if isinstance(data, dict):
                            self._sent_posts = data
                except (json.JSONDecodeError, IOError):
                    self._sent_posts = {}

            # Carica contatore
            if self.tracker_path.exists():
                try:
                    with open(self.tracker_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        self._counter = data.get("count", 0)
                except (json.JSONDecodeError, IOError):
                    self._counter = 0

    async def _save_sent_posts(self):
        """Salva i post inviati su file."""
        with open(self.sent_posts_path, "w", encoding="utf-8") as f:
            json.dump(self._sent_posts, f)

    async def _save_tracker(self):
        """Salva il contatore su file."""
        with open(self.tracker_path, "w", encoding="utf-8") as f:
            json.dump({"count": self._counter}, f)

    async def is_recently_sent(self, url: str, reuse_days: int) -> bool:
        """Controlla se l'URL è stato inviato di recente."""
        if url not in self._sent_posts:
            return False

        last_sent_str = self._sent_posts[url]
        try:
            last_sent = datetime.fromisoformat(last_sent_str)
            return datetime.utcnow() - last_sent < timedelta(days=reuse_days)
        except ValueError:
            return False

    async def mark_sent(self, url: str):
        """Segna un URL come inviato."""
        async with self._lock:
            self._sent_posts[url] = datetime.utcnow().isoformat()
            await self._save_sent_posts()

    async def get_sent_urls(self, reuse_days: int) -> set:
        """Ritorna gli URL inviati di recente (non riutilizzabili)."""
        now = datetime.utcnow()
        recent = set()

        for url, sent_str in self._sent_posts.items():
            try:
                sent_date = datetime.fromisoformat(sent_str)
                if now - sent_date < timedelta(days=reuse_days):
                    recent.add(url)
            except ValueError:
                pass

        return recent

    async def cleanup_old_posts(self, days: int = 30):
        """Rimuove i post più vecchi di N giorni."""
        async with self._lock:
            now = datetime.utcnow()
            cutoff = now - timedelta(days=days)

            old_count = len(self._sent_posts)
            self._sent_posts = {
                url: sent_str
                for url, sent_str in self._sent_posts.items()
                if self._is_after_cutoff(sent_str, cutoff)
            }
            new_count = len(self._sent_posts)

            if old_count != new_count:
                await self._save_sent_posts()
                print(f"Pulizia: rimossi {old_count - new_count} post vecchi")

            self._last_cleanup = now

    def _is_after_cutoff(self, date_str: str, cutoff: datetime) -> bool:
        """Controlla se una data è dopo il cutoff."""
        try:
            date = datetime.fromisoformat(date_str)
            return date > cutoff
        except ValueError:
            return False

    async def get_counter(self) -> int:
        """Ritorna il contatore corrente."""
        return self._counter

    async def increment_counter(self) -> int:
        """Incrementa e ritorna il nuovo valore del contatore."""
        async with self._lock:
            self._counter += 1
            await self._save_tracker()
            return self._counter

    async def get_stats(self) -> dict:
        """Ritorna statistiche per l'API."""
        return {
            "total_posts_sent": self._counter,
            "tracked_urls": len(self._sent_posts),
            "last_cleanup": self._last_cleanup.isoformat() if self._last_cleanup else None,
        }


# Istanza globale
repository = PostRepository()
