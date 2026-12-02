from PySide6.QtCore import QObject
from .model import FullDataModel
from xas_ui.misc.signal_utils import DataSignals

class FullDataViewModel(QObject):
    def __init__(self, model:FullDataModel):
        super().__init__()

        self.dataSignals = DataSignals()
        self._model = model

    def add_raw_data(self, paths:str|list[str]):
        self._model.add_raw_data(paths)
        self.dataSignals.rawData.emit(self._model.raw_data)
        self.dataSignals.finished.emit()