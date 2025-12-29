"""Logica principale del bot RTT."""
from datetime import datetime
from typing import Optional

from app.config import bot_config
from app.bot.reddit import reddit_client, RedditPost
from app.bot import telegram
from app.bot.media import media_resolver, MediaType
from app.bot.storage import repository


class RedditToTelegramBot:
    """Bot principale che coordina Reddit -> Telegram."""

    def __init__(self):
        self._last_post_time: Optional[datetime] = None
        self._last_post_url: Optional[str] = None

    @property
    def last_post_time(self) -> Optional[datetime]:
        return self._last_post_time

    @property
    def last_post_url(self) -> Optional[str]:
        return self._last_post_url

    async def initialize(self):
        """Inizializza il bot caricando i dati."""
        await repository.load()
        print(f"Bot inizializzato. Post inviati: {await repository.get_counter()}")

    async def run_once(self) -> bool:
        """
        Esegue un ciclo del bot: trova e invia un post.

        Returns:
            True se un post è stato inviato con successo
        """
        # Pulizia periodica (ogni 24 ore circa)
        await self._maybe_cleanup()

        # Trova un post valido
        post = await self._find_valid_post()
        if not post:
            print("Nessun nuovo contenuto trovato")
            return False

        # Risolvi URL media
        url, media_type = await media_resolver.resolve_url(post.url, post.post_data)
        if media_type == MediaType.UNSUPPORTED:
            print(f"Formato non supportato: {url}")
            return False

        # Valida URL
        if not await media_resolver.is_valid(url):
            print(f"URL non valido: {url}")
            return False

        # Invia a Telegram
        count = await repository.increment_counter()
        success = await telegram.telegram_sender.send_media(url, media_type, count)

        if success:
            await repository.mark_sent(post.url)
            self._last_post_time = datetime.utcnow()
            self._last_post_url = url
            print(f"#{count} inviato da r/{post.subreddit}")
            return True

        return False

    async def _find_valid_post(self) -> Optional[RedditPost]:
        """Trova un post valido dai subreddit configurati."""
        # Ottieni URL da escludere
        exclude_urls = await repository.get_sent_urls(bot_config.reuse_days)

        # Cerca nei subreddit
        for _ in range(3):  # Riprova fino a 3 volte
            post = await reddit_client.get_random_post_from_subreddits(
                subreddits=bot_config.subreddits,
                exclude_urls=exclude_urls,
                max_age_hours=24
            )

            if post and self._has_valid_extension(post.url, post.post_data):
                return post

        return None

    def _has_valid_extension(self, url: str, post_data: dict) -> bool:
        """Controlla se il post ha un'estensione valida o è v.redd.it."""
        # Controlla estensione diretta
        if media_resolver.is_supported_extension(url):
            return True

        # Controlla se è v.redd.it
        media = post_data.get("media") or post_data.get("secure_media")
        if media and media.get("reddit_video"):
            return True

        return False

    async def _maybe_cleanup(self):
        """Esegue pulizia periodica dei post vecchi."""
        stats = await repository.get_stats()
        if stats["tracked_urls"] > 5000:
            await repository.cleanup_old_posts(bot_config.cleanup_days)


# Istanza globale
rtt_bot = RedditToTelegramBot()
