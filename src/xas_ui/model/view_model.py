from PySide6.QtCore import QObject, Signal, QRunnable, Slot
from .model import FullDataModel

class SomeSignals(QObject):
    rawData = Signal(object)
    procData = Signal(object)
    finished = Signal()

class FullDataViewModel(QObject):
    def __init__(self, model:FullDataModel):
        super().__init__()
        self.dataSignals = SomeSignals()
        self._model = model

    def add_raw_data(self, paths:str|list[str]):
        self._model.add_raw_data(paths)
        self.dataSignals.rawData.emit(self._model.raw_data)
        self.dataSignals.finished.emit()