"""Sender Telegram async."""
from datetime import datetime
from typing import Optional

from telegram import Bot
from telegram.error import TelegramError

from app.bot.media import MediaType


class TelegramSender:
    """Gestisce l'invio di media a Telegram."""

    def __init__(self, token: str, chat_id: str):
        self.token = token
        self.chat_id = chat_id
        self._bot: Optional[Bot] = None

    @property
    def bot(self) -> Bot:
        """Lazy initialization del bot."""
        if self._bot is None:
            self._bot = Bot(token=self.token)
        return self._bot

    async def send_media(
        self,
        url: str,
        media_type: MediaType,
        count: int
    ) -> bool:
        """
        Invia un media al canale Telegram.

        Args:
            url: URL del media
            media_type: Tipo di media
            count: Numero sequenziale (non usato nella caption)

        Returns:
            True se inviato con successo
        """
        try:
            if media_type == MediaType.IMAGE:
                await self.bot.send_photo(
                    chat_id=self.chat_id,
                    photo=url
                )
            elif media_type == MediaType.GIF:
                await self.bot.send_animation(
                    chat_id=self.chat_id,
                    animation=url
                )
            elif media_type == MediaType.VIDEO:
                await self.bot.send_video(
                    chat_id=self.chat_id,
                    video=url
                )
            else:
                print(f"Formato non supportato: {url}")
                return False

            return True

        except TelegramError as e:
            print(f"Errore Telegram: {e}")
            return False
        except Exception as e:
            print(f"Errore invio: {e}")
            return False


# Istanza globale (inizializzata in main.py)
telegram_sender: Optional[TelegramSender] = None


def init_telegram(token: str, chat_id: str):
    """Inizializza il sender Telegram."""
    global telegram_sender
    telegram_sender = TelegramSender(token, chat_id)
