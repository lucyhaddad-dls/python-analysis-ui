from PySide6.QtCore import QRunnable, QObject, Signal, Slot
import sys, traceback
from typing import Callable, Any

class WorkerSignals(QObject):
    finished = Signal()
    error = Signal(tuple)
    result = Signal(object)

class DataModelSignals(QObject):
    finished = Signal()
    error = Signal(tuple)
    raw_data = Signal(object)
    proc_data = Signal(object)
    main_data = Signal(object)
    metadata = Signal(object)
    runner = Signal(object)

class Worker(QRunnable):
    def __init__(self, function, *args, **kwargs):
        super().__init__()

        self.function = function
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    @Slot()
    def run(self):
        try:
            result = self.function(*self.args, **self.kwargs)
        except Exception:
            self.signals.error.emit((sys.exc_info()[:2], traceback.format_exc()))
        else:
            self.signals.result.emit(result)
        finally:
            self.signals.finished.emit()