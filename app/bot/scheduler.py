"""Scheduler async per il bot."""
import asyncio
import random
from datetime import datetime, timedelta
from typing import Callable, Awaitable, Optional


class BotScheduler:
    """Gestisce lo scheduling del bot."""

    def __init__(self):
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._last_run: Optional[datetime] = None
        self._next_run: Optional[datetime] = None
        self._min_interval = 900
        self._max_interval = 3600

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def status(self) -> dict:
        """Ritorna lo stato corrente dello scheduler."""
        return {
            "running": self._running,
            "last_run": self._last_run.isoformat() if self._last_run else None,
            "next_run": self._next_run.isoformat() if self._next_run else None,
            "min_interval": self._min_interval,
            "max_interval": self._max_interval,
        }

    async def start(
        self,
        job: Callable[[], Awaitable],
        min_interval: int = 900,
        max_interval: int = 3600
    ):
        """
        Avvia lo scheduler.

        Args:
            job: Funzione async da eseguire periodicamente
            min_interval: Intervallo minimo in secondi
            max_interval: Intervallo massimo in secondi
        """
        if self._running:
            return

        self._running = True
        self._min_interval = min_interval
        self._max_interval = max_interval
        self._task = asyncio.create_task(
            self._loop(job, min_interval, max_interval)
        )
        print(f"Scheduler avviato (intervallo: {min_interval//60}-{max_interval//60} min)")

    async def stop(self):
        """Ferma lo scheduler gracefully."""
        if not self._running:
            return

        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._next_run = None
        print("Scheduler fermato")

    async def trigger_now(self, job: Callable[[], Awaitable[bool]]) -> bool:
        """Esegue il job immediatamente."""
        try:
            result = await job()
            self._last_run = datetime.utcnow()
            return result
        except Exception as e:
            print(f"Errore durante trigger: {e}")
            return False

    async def _loop(
        self,
        job: Callable[[], Awaitable],
        min_interval: int,
        max_interval: int
    ):
        """Loop principale dello scheduler."""
        while self._running:
            try:
                # Esegui il job
                await job()
                self._last_run = datetime.utcnow()

                # Calcola prossima esecuzione
                wait_time = random.randint(min_interval, max_interval)
                self._next_run = self._last_run + timedelta(seconds=wait_time)

                print(f"Prossimo invio tra {wait_time // 60} min {wait_time % 60} sec")

                # Attendi
                await asyncio.sleep(wait_time)

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Errore nel loop: {e}")
                # Attendi un po' prima di riprovare
                await asyncio.sleep(60)


# Istanza globale
scheduler = BotScheduler()
