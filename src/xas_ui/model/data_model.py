from PySide6.QtCore import QObject
from xas_toolbox.io import XasMeasurement, read_data
from typing import Literal, Any, TypedDict
import numpy as np
from .data_utils import get_xy_mode
from xas_ui.model.signal_utils import WorkerSignals

class ProcessingStep(TypedDict):
    name: str
    parameters: dict[str, Any]

class XYData(QObject):
    def __init__(self, data:XasMeasurement=None, 
                 xlabel:str=None, 
                 ylabel:str=None, 
                 stage_label:Literal["raw", "processed", "results"]="raw", 
                 parent=None):
        super().__init__()
        # make a different class for processed data?
        self.signals = WorkerSignals()

        self.stage_label:Literal["raw", "processed", "results"] = stage_label
        self.data:XasMeasurement|None = data
        self.xlabel:str = xlabel
        self.ylabel:str = ylabel
        self.xdata:None|np.ndarray = None
        self.ydata: None|np.ndarray = None
        self.xy_mode: None|Literal["single", "stack", "multi"] = None

        if self.stage_label == "raw":
            if hasattr(self.data, self.xlabel):
                self.xdata = getattr(self.data, self.xlabel)

            if hasattr(self.data, ylabel):
                self.ydata = getattr(self.data, self.ylabel)

            self.xy_mode = get_xy_mode(self.xdata, self.ydata)

    def change_mode(self, mode:Literal["fluorescence", "transmission"]):
        if mode == self.data.mode:
            return
        if mode == "transmission":
            self.ydata = self.data.transData.mutrans
        if mode == "fluorescence":
            self.ydata = self.data.fluorData.mufluor
        self.data.mode = mode

        self.signals.finished.emit()

class DataModel(QObject):
    raw_data:None|XYData
    processed_data:None|XYData

    processing_steps:list[ProcessingStep] = []

    def add_raw_data(self, paths:str|list[str]):
        data = read_data(paths)
        self.raw_data = make_xy_data(data=data, stage_label="raw")

        # reset processing steps:
        self.processing_steps = []
        self.update_process_info(process_info={"name":"read_data",
                                               "parameters":{"paths":paths}})
     

    def add_processed_data(self, data:XYData):
        self.processed_data = data

    def update_process_info(self, process_info:dict[str, Any]):
        self.processing_steps.append(process_info)

    def update_raw_data(self, attr, value):
        if attr == "mode":
            if self.raw_data is not None:
                self.raw_data.change_mode(value)

def make_xy_data(data:XasMeasurement, xlabel:str="energy",
                 ylabel:str="mu",
                 stage_label:Literal["raw","processed","results"]="processed"):
    out = XYData(data=data, xlabel=xlabel, ylabel=ylabel, stage_label=stage_label)
    return out

def apply_process(data_model:DataModel,
                  data_out:XYData|XasMeasurement, 
                  process_name:str, 
                  process_params:dict[str, Any]):
    
    if isinstance(data_out, XYData):
        data_model.add_processed_data(data_out)
    else:
        data_model.add_processed_data(make_xy_data(data=data_out))

    process_inf = {"name": process_name}
    for k, v in process_params.items():
        process_inf[k] = v
        
    process_inf = {"parameters": [process_inf]}

    data_model.update_process_info(process_inf)
