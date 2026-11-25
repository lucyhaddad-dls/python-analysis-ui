
from PySide6.QtCore import QObject
from xas_toolbox.io import XasMeasurement, read_data
from typing import Literal, Any, TypedDict
import numpy as np
from .data_utils import get_xy_mode
from xas_ui.model.signal_utils import WorkerSignals, DataModelSignals

class ProcessingStep(TypedDict):
    name: str
    parameters: dict[str, Any]

class XYData(TypedDict):
    xdata: np.ndarray | list
    ydata: np.ndarray| list

class ProcessingResult(TypedDict):
    data: XYData
    info: ProcessingStep

class ExpData(QObject):
    def __init__(self, data:XasMeasurement,
                 xlabel:str, ylabel:str):
        super().__init__()

        self.signals = WorkerSignals()

        self.data:XasMeasurement = data
        self.xlabel:str = xlabel
        self.ylabel:str = ylabel

        self.xdata = getattr(data, xlabel)
        self.ydata = getattr(data, ylabel)

        self.xy_mode = get_xy_mode(self.xdata, self.ydata)

        # give a signal once the data is read in correctly.
        self.signals.result.emit(self.data)

    def change_mode(self, mode:Literal["fluorescence", "transmission"]):
        if mode == self.data.mode:
            return
        if mode == "transmission":
            self.ydata = self.data.transData.mutrans
        if mode == "fluorescence":
            self.ydata = self.data.fluorData.mufluor
        self.data.mode = mode

        # give a signal if the data is mutated.
        self.signals.result.emit(self.data)
        self.signals.finished.emit()


class ProcData(QObject):
    def __init__(self, xdata, ydata,
                 xlabel:str="energy",
                 ylabel:str="mu"):

        self.xlabel:str = xlabel
        self.ylabel:str = ylabel

        self.signals = WorkerSignals()
        self.set_xy_data(xdata, ydata)

    def set_xy_data(self, xdata, ydata):
        self.xdata = xdata
        self.ydata = ydata

        # emit tuple of [x, y] when data is set.
        self.signals.result.emit((self.xdata, self.ydata))
        self.signals.finished.emit()
    

class FullDataModel(QObject):
    raw_data: None|ExpData
    proc_data: None|ProcData
    proc_history: list[ProcessingStep] = []

    signals = DataModelSignals()

    def add_raw_data(self, paths:str|list[str]):
        data = read_data(paths)
        self.raw_data = ExpData(data, xlabel="energy", ylabel="mu")
        self.raw_data.signals.result.connect(self.broadcast_raw_data)

        # clear the processed data + processing history:
        self.proc_history = []
        self.proc_data = None
        self.signals.proc_data.emit(self.proc_data)
        self.signals.metadata.emit(self.proc_history)

    def add_proc_data(self, result_dict:ProcessingResult):
        data = result_dict["data"]
        meta = result_dict["info"]

        xlabel = "energy"; ylabel = "mu"

        params = meta["parameters"]
        if "xlabel" in params.keys(): xlabel = params["xlabel"]
        if "ylabel" in params.keys(): ylabel = params["ylabel"]

        self.proc_data = ProcData(xdata=data["xdata"], ydata=data["ydata"],
                                  xlabel=xlabel, ylabel=ylabel)
        self.signals.proc_data.emit(self.proc_data)
        self.proc_data.signals.result.connect(self.broadcast_processed_data)

        self.proc_history.append(meta)
        self.signals.metadata.emit(self.proc_history)

    def broadcast_raw_data(self, data:XasMeasurement):
        self.signals.raw_data.emit(data)

    def broadcast_processed_data(self, xdata, ydata):
        self.signals.proc_data.emit((xdata, ydata))
