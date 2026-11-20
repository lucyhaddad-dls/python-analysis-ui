from PySide6.QtCore import QRunnable, QObject, Signal, Slot
import sys, traceback
from typing import Callable, Any

class WorkerSignals(QObject):
    finished = Signal()
    error = Signal(tuple)
    result = Signal(object)

class Worker(QRunnable):
    def __init__(self, function:Callable[[Any,],Any], *args, **kwargs):
        super().__init__()

        self.function = function
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    @Slot()
    def run(self):
        try:
            result = self.function(*self.args, **self.kwargs)
        except:
            traceback.print_exc()
            ex_type, val = sys.exc_info()[:2]
            self.signals.error.emit(ex_type, val)
        else:
            self.signals.result.emit(result)
        finally:
            self.signals.finished.emit()