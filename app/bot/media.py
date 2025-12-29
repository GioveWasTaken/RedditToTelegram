"""Gestione e risoluzione URL media."""
from enum import Enum
from typing import Tuple, Optional
import httpx


class MediaType(Enum):
    """Tipi di media supportati."""
    IMAGE = "image"
    GIF = "gif"
    VIDEO = "video"
    UNSUPPORTED = "unsupported"


EXTENSION_MAP = {
    ".jpg": MediaType.IMAGE,
    ".jpeg": MediaType.IMAGE,
    ".png": MediaType.IMAGE,
    ".gif": MediaType.GIF,
    ".gifv": MediaType.VIDEO,  # Imgur gifv -> mp4
    ".mp4": MediaType.VIDEO,
    ".webm": MediaType.VIDEO,
}


class MediaResolver:
    """Risolve e valida URL media."""

    def __init__(self):
        self.client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Ottiene o crea il client HTTP."""
        if self.client is None or self.client.is_closed:
            self.client = httpx.AsyncClient(timeout=10.0)
        return self.client

    async def close(self):
        """Chiude il client HTTP."""
        if self.client and not self.client.is_closed:
            await self.client.aclose()

    def get_media_type(self, url: str) -> MediaType:
        """Determina il tipo di media dall'URL."""
        url_lower = url.lower()
        for ext, media_type in EXTENSION_MAP.items():
            if url_lower.endswith(ext):
                return media_type
        return MediaType.UNSUPPORTED

    async def resolve_url(self, url: str, post_data: dict) -> Tuple[str, MediaType]:
        """
        Risolve l'URL media e determina il tipo.

        Gestisce:
        - v.redd.it video (estrae da post data)
        - Imgur .gifv -> .mp4
        - URL diretti
        """
        # Prova a estrarre video v.redd.it
        vreddit_url = self._extract_vreddit(post_data)
        if vreddit_url:
            return vreddit_url, MediaType.VIDEO

        # Converti Imgur gifv in mp4
        if url.endswith(".gifv"):
            url = url.replace(".gifv", ".mp4")
            return url, MediaType.VIDEO

        # URL diretto
        media_type = self.get_media_type(url)
        return url, media_type

    def _extract_vreddit(self, post_data: dict) -> Optional[str]:
        """Estrae URL video da v.redd.it."""
        # Reddit salva i video in media o secure_media
        media = post_data.get("media") or post_data.get("secure_media")
        if not media:
            return None

        reddit_video = media.get("reddit_video")
        if not reddit_video:
            return None

        # fallback_url è l'MP4 diretto (spesso senza audio)
        return reddit_video.get("fallback_url")

    async def is_valid(self, url: str) -> bool:
        """Verifica se l'URL è accessibile e contiene media."""
        try:
            client = await self._get_client()
            response = await client.head(url, follow_redirects=True)
            if response.status_code != 200:
                return False

            content_type = response.headers.get("content-type", "").lower()
            return "image" in content_type or "video" in content_type
        except Exception:
            return False

    def is_supported_extension(self, url: str) -> bool:
        """Controlla se l'URL ha un'estensione supportata."""
        return self.get_media_type(url) != MediaType.UNSUPPORTED


# Istanza globale
media_resolver = MediaResolver()
