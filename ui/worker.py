"""Runs a job in the background so that the window keeps answering."""
from PySide6.QtCore import QThread, Signal

from core.cancel import Cancelled


class Worker(QThread):
    log = Signal(str)
    progress = Signal(int, int, str)
    done = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, job, parent=None, cancel=None):
        """job(log, progress) does the work; what it returns goes to done, an exception to failed.
        With cancel (core.cancel.Cancel) the job stops at its next progress."""
        super().__init__(parent)
        self._job, self.cancel = job, cancel

    def _progress(self, done: int, total: int, note: str = ""):
        if self.cancel:
            self.cancel.check()
        self.progress.emit(done, total, note)

    def run(self):
        try:
            result = self._job(self.log.emit, self._progress)
        except Cancelled:
            self.cancelled.emit()
        except Exception as e:
            self.failed.emit(str(e) or type(e).__name__)
        else:
            self.done.emit(result)
