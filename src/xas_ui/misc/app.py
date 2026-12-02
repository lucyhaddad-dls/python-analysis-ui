from PySide6.QtWidgets import QApplication
from .signal_utils import WorkerSignals, DataSignals

# parking this for now.
# for usage: App.instance().globalSignal.result.emit(something)

class App(QApplication):
    globalWorkerSignals = WorkerSignals()
    globalDataSignals = DataSignals()
