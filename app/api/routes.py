"""API endpoints per RTT."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from app.config import bot_config
from app.bot.scheduler import scheduler
from app.bot.storage import repository
from app.bot.core import rtt_bot


# Router principale
router = APIRouter()


# === Models ===

class SubredditCreate(BaseModel):
    name: str


class ConfigUpdate(BaseModel):
    min_interval: int | None = None
    max_interval: int | None = None
    reuse_days: int | None = None
    cleanup_days: int | None = None


# === Subreddit Endpoints ===

@router.get("/subreddits", tags=["subreddits"])
async def list_subreddits() -> List[str]:
    """Lista tutti i subreddit configurati."""
    return bot_config.subreddits


@router.post("/subreddits", tags=["subreddits"])
async def add_subreddit(data: SubredditCreate):
    """Aggiunge un nuovo subreddit."""
    name = data.name.strip()
    if not name:
        raise HTTPException(400, "Nome subreddit vuoto")

    if bot_config.add_subreddit(name):
        return {"message": f"Subreddit '{name}' aggiunto", "subreddits": bot_config.subreddits}
    else:
        raise HTTPException(409, f"Subreddit '{name}' già presente")


@router.delete("/subreddits/{name}", tags=["subreddits"])
async def remove_subreddit(name: str):
    """Rimuove un subreddit."""
    if bot_config.remove_subreddit(name):
        return {"message": f"Subreddit '{name}' rimosso", "subreddits": bot_config.subreddits}
    else:
        raise HTTPException(404, f"Subreddit '{name}' non trovato")


# === Stats Endpoints ===

@router.get("/stats", tags=["stats"])
async def get_stats():
    """Ritorna statistiche complete."""
    repo_stats = await repository.get_stats()
    return {
        **repo_stats,
        "subreddits_count": len(bot_config.subreddits),
        "last_post_time": rtt_bot.last_post_time.isoformat() if rtt_bot.last_post_time else None,
        "last_post_url": rtt_bot.last_post_url,
    }


# === Config Endpoints ===

@router.get("/config", tags=["config"])
async def get_config():
    """Ritorna la configurazione corrente."""
    return {
        "min_interval": bot_config.min_interval,
        "max_interval": bot_config.max_interval,
        "reuse_days": bot_config.reuse_days,
        "cleanup_days": bot_config.cleanup_days,
    }


@router.put("/config", tags=["config"])
async def update_config(data: ConfigUpdate):
    """Aggiorna la configurazione."""
    if data.min_interval is not None:
        bot_config.min_interval = data.min_interval
    if data.max_interval is not None:
        bot_config.max_interval = data.max_interval
    if data.reuse_days is not None:
        bot_config.reuse_days = data.reuse_days
    if data.cleanup_days is not None:
        bot_config.cleanup_days = data.cleanup_days

    bot_config.save()
    return {"message": "Configurazione aggiornata", **await get_config()}


# === Bot Control Endpoints ===

@router.get("/bot/status", tags=["control"])
async def get_bot_status():
    """Ritorna lo stato del bot."""
    return scheduler.status


@router.post("/bot/start", tags=["control"])
async def start_bot():
    """Avvia il bot."""
    if scheduler.is_running:
        raise HTTPException(409, "Bot già in esecuzione")

    await scheduler.start(
        job=rtt_bot.run_once,
        min_interval=bot_config.min_interval,
        max_interval=bot_config.max_interval
    )
    return {"message": "Bot avviato", **scheduler.status}


@router.post("/bot/stop", tags=["control"])
async def stop_bot():
    """Ferma il bot."""
    if not scheduler.is_running:
        raise HTTPException(409, "Bot non in esecuzione")

    await scheduler.stop()
    return {"message": "Bot fermato", **scheduler.status}


@router.post("/bot/trigger", tags=["control"])
async def trigger_post():
    """Invia un post immediatamente."""
    success = await scheduler.trigger_now(rtt_bot.run_once)
    if success:
        return {"message": "Post inviato", "url": rtt_bot.last_post_url}
    else:
        return {"message": "Nessun post disponibile"}


# === Health Check ===

@router.get("/health", tags=["health"])
async def health_check():
    """Health check per Docker."""
    return {"status": "ok", "bot_running": scheduler.is_running}
