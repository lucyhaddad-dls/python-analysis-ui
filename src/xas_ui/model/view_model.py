from PySide6.QtCore import QObject
from .model import FullDataModel
from xas_ui.misc.signal_utils import SignalManager, WorkerSignals
from typing import Literal
from .data_model import (ProcData, ExpData, ProcessingResult, 
                         ProcessingStep)

class FullDataViewModel(QObject):
    def __init__(self, model:FullDataModel):
        super().__init__()

        self.rawDataChanged = WorkerSignals()
        self.procDataChanged = WorkerSignals()
        self.mainDatasetChanged = WorkerSignals()
        self.historyUpdate = WorkerSignals()

        self._model = model

    def add_raw_data(self, paths:str|list[str]):
        self._model.add_raw_data(paths)
        self.update_main_dataset(name="Raw Data")
        self.rawDataChanged.result.emit(self._model.raw_data)
        self.rawDataChanged.finished.emit()
        self.broadcast_history()

    def change_data_mode(self, 
                         dataset:Literal["raw", "main"],
                         mode:Literal["transmission","fluorescence"]):
        if dataset == "main":
            mode_changer = getattr(self._model.main_dataset, "change_mode", None)
            if callable(mode_changer):
                self._model.main_dataset.change_mode(mode)
                self.mainDatasetChanged.result.emit(self._model.main_dataset)
                self.mainDatasetChanged.finished.emit()
        if dataset == "raw":
            self._model.raw_data.change_mode(mode)
            self.rawDataChanged.result.emit(self._model.raw_data)
            self.rawDataChanged.finished.emit()
            self.broadcast_history()

    def add_proc_data(self, results:ProcessingResult):
        self._model.add_proc_data(results)
        self.procDataChanged.result.emit(self._model.proc_data)
        self.procDataChanged.finished.emit()
        # set main to most recent:
        name = list(self._model.proc_data.keys())[-1]
        self.update_main_dataset(name)
        self.broadcast_history()

    def update_main_dataset(self, name:str):
        self._model.set_main_dataset(name)
        self.mainDatasetChanged.result.emit(self._model.main_dataset)
        self.mainDatasetChanged.finished.emit()
        self.broadcast_history()

    def remove_proc_data(self, name:str):
        self._model.remove_proc_data(name)
        self.procDataChanged.result.emit(self._model.proc_data)
        self.procDataChanged.finished.emit()

    def broadcast_history(self):
        history = self._model.proc_history
        self.historyUpdate.result.emit(history)