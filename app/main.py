"""Entry point FastAPI per RTT."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings, bot_config
from app.bot.telegram import init_telegram
from app.bot.scheduler import scheduler
from app.bot.core import rtt_bot
from app.api.routes import router as api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestisce startup e shutdown dell'applicazione."""
    # === STARTUP ===
    print("RTT avvio...")

    # Inizializza Telegram
    init_telegram(settings.telegram_token, settings.telegram_chat_id)

    # Carica dati persistenti
    await rtt_bot.initialize()

    # Avvia scheduler automaticamente
    await scheduler.start(
        job=rtt_bot.run_once,
        min_interval=bot_config.min_interval,
        max_interval=bot_config.max_interval
    )

    print(f"WebUI disponibile su http://localhost:{settings.web_port}")

    yield

    # === SHUTDOWN ===
    print("RTT arresto...")
    await scheduler.stop()
    print("Arrivederci!")


# Crea app FastAPI
app = FastAPI(
    title="RTT",
    description="Reddit to Telegram bot con WebUI",
    version="2.0.0",
    lifespan=lifespan
)

# Monta API routes
app.include_router(api_router, prefix="/api")


# Serve static files e index.html
static_path = Path(__file__).parent / "web" / "static"


@app.get("/")
async def serve_index():
    """Serve la pagina principale."""
    return FileResponse(static_path / "index.html")


# Monta static files per CSS/JS se necessario
if static_path.exists():
    app.mount("/static", StaticFiles(directory=static_path), name="static")


# Entry point per esecuzione diretta
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.web_port,
        reload=False
    )
