"""Gestione configurazione per RTT."""
import os
from pathlib import Path
from typing import List

import yaml
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Settings caricati da variabili d'ambiente (.env)."""

    telegram_token: str
    telegram_chat_id: str
    reddit_client_id: str | None = None
    reddit_secret: str | None = None
    web_port: int = 1131
    data_dir: str = "data"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


class BotConfig:
    """Configurazione runtime caricata da YAML, modificabile a runtime."""

    def __init__(self, config_path: str = "data/config.yaml"):
        self.path = Path(config_path)
        self._ensure_config_exists()
        self.reload()

    def _ensure_config_exists(self):
        """Crea config di default se non esiste."""
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            default_config = {
                "subreddits": [
                    "cats", "catpictures", "CatsInSinks", "Floof",
                    "TuckedInKitties", "CatsVsTechnology", "woof_irl",
                    "doggos", "rarepuppers", "blop", "dogswearinghats",
                    "blackcats", "catbellies", "Catloaf"
                ],
                "intervals": {
                    "min_seconds": 900,
                    "max_seconds": 3600
                },
                "tracking": {
                    "reuse_days": 7,
                    "cleanup_days": 30
                }
            }
            with open(self.path, "w", encoding="utf-8") as f:
                yaml.dump(default_config, f, default_flow_style=False, allow_unicode=True)

    def reload(self):
        """Ricarica la configurazione dal file."""
        with open(self.path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        self.subreddits: List[str] = data.get("subreddits", [])
        intervals = data.get("intervals", {})
        self.min_interval: int = intervals.get("min_seconds", 900)
        self.max_interval: int = intervals.get("max_seconds", 3600)

        tracking = data.get("tracking", {})
        self.reuse_days: int = tracking.get("reuse_days", 7)
        self.cleanup_days: int = tracking.get("cleanup_days", 30)

    def save(self):
        """Salva la configurazione corrente nel file."""
        data = {
            "subreddits": self.subreddits,
            "intervals": {
                "min_seconds": self.min_interval,
                "max_seconds": self.max_interval
            },
            "tracking": {
                "reuse_days": self.reuse_days,
                "cleanup_days": self.cleanup_days
            }
        }
        with open(self.path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

    def _normalize_subreddit(self, name: str) -> str:
        """Normalizza il nome del subreddit rimuovendo prefissi come r/ o /r/."""
        name = name.strip()
        while name.startswith(('r/', '/r/', '/')):
            if name.startswith('/r/'):
                name = name[3:]
            elif name.startswith('r/'):
                name = name[2:]
            elif name.startswith('/'):
                name = name[1:]
        return name.strip()

    def add_subreddit(self, name: str) -> bool:
        """Aggiunge un subreddit. Ritorna True se aggiunto."""
        name = self._normalize_subreddit(name)
        if not name:
            return False
        if name not in self.subreddits:
            self.subreddits.append(name)
            self.save()
            return True
        return False

    def remove_subreddit(self, name: str) -> bool:
        """Rimuove un subreddit. Ritorna True se rimosso."""
        name = self._normalize_subreddit(name)
        if name in self.subreddits:
            self.subreddits.remove(name)
            self.save()
            return True
        return False


# Istanze globali
settings = Settings()
bot_config = BotConfig()
