from PySide6.QtCore import  Signal, QRunnable, Slot, QObject
import sys, traceback
from typing import Callable, Any

class DataSignals(QObject):
    rawData = Signal(object)
    procData = Signal(object)
    main_data = Signal(object)
    finished = Signal()

class WorkerSignals(QObject):
    finished = Signal()
    error = Signal(tuple)
    result = Signal(object)

class Worker(QRunnable):
    def __init__(self, function:Callable[[Any], Any], *args, **kwargs):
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

class RawDataSignals(QObject):
    readNewData = Signal(object)
    changeMode = Signal(str)
    replace = Signal(object)
    rawData = Signal(object)
    finished = Signal()

class SignalManager(QObject): 

    rawDataChanged = RawDataSignals()
    procDataChanged = WorkerSignals()
    mainDatasetChanged = WorkerSignals()

    workerRun = WorkerSignals()

    worker = Worker