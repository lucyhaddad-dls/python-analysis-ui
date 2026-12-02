from PySide6.QtCore import QObject
from .signal_utils import WorkerSignals, DataSignals, Worker
from PySide6.QtCore import QObject


class SignalManager(QObject): 

    rawDataChanged = WorkerSignals()
    procDataChanged = WorkerSignals()
    mainDatasetChanged = WorkerSignals()

    workerRun = WorkerSignals()

    worker = Worker