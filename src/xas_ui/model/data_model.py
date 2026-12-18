from xas_toolbox.io import XasMeasurement, read_data
from typing import Literal, Any, TypedDict
import numpy as np
from xas_ui.model.data_utils import (get_xy_mode, get_exp_properties)

class ProcData:
    def __init__(self, xdata:np.ndarray|list[np.ndarray],
                  ydata:np.ndarray|list[np.ndarray],
                xlabel:str="energy", ylabel:str="mu",
                meta:None|dict[str,Any]=None, name:str=None):
        
        self.xlabel:str = xlabel
        self.ylabel:str = ylabel
        self.name = name
        self.set_xy_data(xdata, ydata)

        self.xy_mode = get_xy_mode(self.xdata, self.ydata)

        if meta is not None:
            self.metadata = meta
        else:
            self.metadata = {}
        
    def set_xy_data(self, xdata, ydata):
        self.xdata = xdata
        self.ydata = ydata

    def get_xy_options(self)->dict[str, list[str]]:
        props = {}
        props["metadata"] = []
        props["main"] = [self.xlabel, self.ylabel]
        for k, v in self.metadata.items():
            if isinstance(v, np.ndarray) or isinstance(v, list):
                if len(v) > 1:
                    props["metadata"].append(k)
        return props

    def value_from_prop(self, dset:Literal["main", "metadata"],
                        val:str):
        if dset == "main":
            if val == self.xlabel:
                return self.xdata
            if val == self.ylabel:
                return self.ydata
        if dset == "metadata":
            return self.metadata[val]


class ExpData:
    def __init__(self, data:XasMeasurement, 
                 xlabel:str, ylabel:str):
        super().__init__()

        self.name = "Raw Data"
        self.data:XasMeasurement = data
        self.xlabel:str = xlabel
        self.ylabel:str = ylabel
        self.mode:Literal["transmission", "fluorescence"] = self.data.mode

        self.xdata = getattr(data, xlabel)
        self.ydata = getattr(data, ylabel)
        self.xy_mode = get_xy_mode(self.xdata, self.ydata)

        meta = {}
        for k in data.meta.__dict__.keys():
            if k[0] == "_":
                meta[k[1:]] = getattr(data.meta, k)
        self.metadata = meta

    
    def change_mode(self, mode:Literal["transmission","fluorescence"]):
        if mode != self.mode:
            self.mode = mode
            self.data.mode = mode
            if mode == "transmission":
                self.data.mu = self.data.transData.mutrans
            if mode == "fluorescence":
                self.data.mu = self.data.fluorData.mufluor
            self.ydata = self.data.mu

    def get_xy_options(self):
        propdict = get_exp_properties(self.data)
        return propdict
    
    def value_from_prop(self,
                    dset:Literal["main", "fluorescence",
                     "transmission", "reference", "auxilliary"],
                     val:str):
        
        if dset == "main":
            return getattr(self.data, val)
        if dset == "fluorescence":
            return getattr(self.data.fluorData, val)
        if dset == "auxilliary":
            return getattr(self.data.auxData, val)
        if dset == "transmission":
            return getattr(self.data.transData, val)
        if dset == "reference":
            return getattr(self.data.refData, val)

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

class ProcessingParameters(TypedDict):
    name: str
    params: dict[str, Any]
    fn_name: str