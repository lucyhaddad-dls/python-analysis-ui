from PySide6.QtCore import QObject
from .model import FullDataModel
from xas_ui.misc.signal_utils import SignalManager, WorkerSignals
from typing import Literal
from .data_model import (ProcData, ExpData, ProcessingResult, 
                         ProcessingStep, ProcessingParameters)
from xas_ui.misc.__xas_toolbox import crop_xy # hack for now,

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
        self.rawDataChanged.result.emit(self._model.raw_data)
        self.rawDataChanged.finished.emit()
        self.update_main_dataset("Raw Data")

    def change_data_mode(self, 
                         dataset:Literal["raw", "main"],
                         mode:Literal["transmission","fluorescence"]):
        self._model.change_mode(name=dataset, mode=mode)
        if dataset == "raw":
            self.rawDataChanged.result.emit(self._model.raw_data)
            self.rawDataChanged.finished.emit()
            
        self.mainDatasetChanged.result.emit(self._model.main_dataset)
        self.mainDatasetChanged.finished.emit()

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

    def process_data(self, args:ProcessingParameters):
        fn_name = args["fn_name"]
        name = args["name"]

        if fn_name == "crop data":
            self.crop_data(name, **args["params"])

    def crop_data(self, name:str,
                  xrange:tuple[int, int]|tuple[tuple,tuple]|None):
        if xrange is not None:
            x, y = crop_xy(self._model.main_dataset.xdata,
                        self._model.main_dataset.ydata,
                        bounds = xrange,
                        mode="index")
            
        result: ProcessingResult = {"data":{"xdata":x, "ydata":y},
                            "info":{"name":"Crop Data", 
                                    "parameters":{"xrange":xrange}},
                            "meta": self._model.main_dataset.metadata,
                            "name": name,
                            "overwrite": False
                        }
        self.add_proc_data(result)
        

        