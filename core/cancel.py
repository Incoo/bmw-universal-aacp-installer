"""Lets the window stop a job that waits for the network."""
import threading


class Cancelled(Exception):
    def __str__(self):
        return "Cancelled."


class Cancel:
    def __init__(self):
        self._event, self._lock, self._closers = threading.Event(), threading.Lock(), []

    def set(self):
        self._event.set()
        with self._lock:
            closers, self._closers = self._closers, []
        for close in reversed(closers):      # the last thing opened is closed first
            self._try(close)

    def is_set(self) -> bool:
        return self._event.is_set()

    def check(self):
        if self._event.is_set():
            raise Cancelled()

    def on_cancel(self, close):
        """Call close() on cancel: this ends what the job is waiting for."""
        with self._lock:
            if not self._event.is_set():
                self._closers.append(close)
                return
        self._try(close)

    @staticmethod
    def _try(close):
        try:
            close()
        except Exception:
            pass
