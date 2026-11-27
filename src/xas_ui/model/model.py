
from PySide6.QtCore import QObject
from xas_toolbox.io import XasMeasurement, read_data
from typing import Literal, Any, TypedDict
import numpy as np
from xas_ui.model.data_utils import get_xy_mode
from xas_ui.model.signal_utils import WorkerSignals, DataModelSignals


class ProcessingStep(TypedDict):
    name: str
    parameters: dict[str, Any]

class XYData(TypedDict):
    xdata: np.ndarray | list
    ydata: np.ndarray| list

class ProcessingResult(TypedDict):
    data: XYData
    meta: None | dict[str, Any]
    info: ProcessingStep
    name: None | str
    overwrite: bool

class ExpData(QObject):
    def __init__(self, data:XasMeasurement,
                 xlabel:str, ylabel:str):
        super().__init__()

        self.signals = WorkerSignals()

        self.data:XasMeasurement = data
        self.xlabel:str = xlabel
        self.ylabel:str = ylabel
        self.mode:Literal["transmission", "fluorescence"] = self.data.mode

        self.xdata = getattr(data, xlabel)
        self.ydata = getattr(data, ylabel)
        self.signals.finished.emit()

        self.xy_mode = get_xy_mode(self.xdata, self.ydata)

    def change_mode(self, mode:Literal["transmission","fluorescence"]):

        if mode != self.mode:
            self.mode = mode
            self.data.mode = mode
            if mode == "transmission":
                self.data.mu = self.data.transData.mutrans
            if mode == "fluorescence":
                self.data.mu = self.data.fluorData.mufluor

            self.ydata = self.data.mu
            self.signals.finished.emit()

    def get_xy_options(self):
        xy = [self.xlabel, self.ylabel]

        if self.mode == "fluorescence":
            _mu = "mufluor"
            main_dset = self.data.fluorData
            # get list of values to _get_value() for!
        if self.mode == "transmission":
            _mu = "mutrans"
            main_dset = self.data.transData
            # get list of values to _get_value() for!
        aux_dset = self.data.auxData

        for k in main_dset.__dict__.keys():
            if k[0] == "_": continue
            if k == _mu: continue
            
            tmp = self.data._get_value(k)
            if tmp is not None:
                if not isinstance(tmp, str) and not isinstance(tmp, float) and not isinstance(tmp, int):
                    if len(tmp) > 1:
                        xy.append(k)
        for k in aux_dset.__dict__.keys():
            if k[0] == "_": continue
            tmp = self.data._get_value(k)
            if tmp is not None:
                if not isinstance(tmp, str) and not isinstance(tmp, float) and not isinstance(tmp, int):
                    if len(tmp) > 1:
                        xy.append(k)
        return xy



class ProcData(QObject):
    def __init__(self, xdata, ydata,
                 xlabel:str="energy",
                 ylabel:str="mu",
                 meta:None|dict[str,Any]=None,
                 name:str=None):

        # make into properties + emit signal on change?
        self.xlabel:str = xlabel
        self.ylabel:str = ylabel
        self.name = name

        self.signals = WorkerSignals()
        self.set_xy_data(xdata, ydata)

        self.xy_mode = get_xy_mode(self.xdata, self.ydata)

        if meta is not None:
            self.metadata = meta
        
    def set_xy_data(self, xdata, ydata):
        # make into properties + emit signal on change?
        self.xdata = xdata
        self.ydata = ydata

        self.signals.finished.emit()

    def get_xy_options(self)->list[str]:

        xy = [self.xlabel, self.ylabel]
        for k, v in self.metadata.items():
            if isinstance(v, str) and isinstance(v, float) and isinstance(v, int):
                continue
            if len(v) > 1:
                xy.append(k)
        return xy        

class FullDataModel(QObject):

    raw_data: None|ExpData

    proc_data: None|dict[str, ProcData]

    main_data: ExpData | ProcData

    _main_name: Literal["Raw Data"] | str

    proc_history: list[ProcessingStep] = []

    signals = DataModelSignals()

    def add_raw_data(self, paths:str|list[str]):
        data = read_data(paths)
        self.raw_data = ExpData(data, xlabel="energy", ylabel="mu")

        self.proc_history = []
        self.proc_data = {}
        self.signals.raw_data.emit(self.raw_data)
        self.signals.proc_data.emit(self.proc_data)
        self.signals.metadata.emit(self.proc_history)

        self.change_main_data("Raw Data")

        self.signals.finished.emit()

        self.raw_data.signals.finished.connect(self.broadcast_raw_data)

    def update_proc_history(self, step:ProcessingStep):
        self.proc_history.append(step)
        self.signals.metadata.emit(self.proc_history)
        self.signals.finished.emit()

    def add_proc_data(self, result_dict:ProcessingResult):
        
        data = result_dict["data"]
        info = result_dict["info"]
        name = result_dict["name"]
        meta = result_dict["meta"]

        overwrite = result_dict["overwrite"]

        xlabel = "energy"; ylabel = "mu"

        params = info["parameters"]

        if "xlabel" in params.keys(): xlabel = params["xlabel"]
        if "ylabel" in params.keys(): ylabel = params["ylabel"]

        proc_data = ProcData(xdata=data["xdata"],
                                  ydata=data["ydata"],
                                  xlabel=xlabel,
                                  ylabel=ylabel, 
                                  meta=meta,
                                  name=name)

        if overwrite is True:
            if len(list(self.proc_data.keys())) > 0:
                # delete most recent entry and replace with this one.
                recent = list(self.proc_data.keys())[-1]
                self.delete_proc_data(recent)

        self.proc_data[name] = proc_data
        self.signals.proc_data.emit(self.proc_data)

        for k, v in self.proc_data.items():
            v.signals.finished.connect(self.broadcast_processed_data)

        self.proc_history.append(info)
        self.signals.metadata.emit(self.proc_history)
        self.signals.finished.emit()

    def change_main_data(self, name:Literal["Raw Data"]| str):
        if name == "Raw Data":
            self.main_data = self.raw_data
        else:
            if name in list(self.proc_data.keys()):
                self.main_data = self.proc_data[name]

        self._main_name = name
        self.signals.main_data.emit(self.main_data)
        self.main_data.signals.finished.connect(self.broadcast_main_data)

    def broadcast_raw_data(self):
        self.signals.raw_data.emit(self.raw_data)
        self.signals.finished.emit()

    def broadcast_main_data(self):
        self.signals.main_data.emit(self.main_data)
        self.signals.finished.emit()


    def broadcast_processed_data(self):
        self.signals.proc_data.emit(self.proc_data)
        self.signals.finished.emit()

    def delete_proc_data(self, key:str):
        del self.proc_data[key]
        self.signals.proc_data.emit(self.proc_data)
        self.signals.finished.emit()