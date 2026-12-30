"""Runs a job in the background so that the window keeps answering."""
from PySide6.QtCore import QThread, Signal


class Worker(QThread):
    log = Signal(str)
    progress = Signal(int, int)
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, job, parent=None):
        """job(log, progress) does the work; what it returns goes to done, an exception to failed."""
        super().__init__(parent)
        self._job = job

    def run(self):
        try:
            result = self._job(self.log.emit, self.progress.emit)
        except Exception as e:
            self.failed.emit(str(e) or type(e).__name__)
        else:
            self.done.emit(result)
