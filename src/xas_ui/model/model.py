from .data_model import ExpData, ProcData, ProcessingStep, XYData, ProcessingResult
from xas_toolbox.io import XasMeasurement, read_data
import numpy as np
from typing import Literal, Any, TypedDict
from xas_ui.misc.__xas_toolbox import crop_xy, shift_to_iref # hack for now,
from xas_toolbox.xas.alignment.align_stack import get_target_energy, interp_stack

class FullDataModel:
    raw_data: None | ExpData = None
    proc_data: None | dict[str, ProcData] = None
    main_dataset: ExpData | ProcData | None = None
    proc_history: list[ProcessingStep] = []

    def set_main_dataset(self, name:str):
        if name == "Raw Data":
            self.main_dataset = self.raw_data
        else:
            if name in self.proc_data.keys():
                self.main_dataset = self.proc_data[name]
        step: ProcessingStep = {"name": "set main dataset",
                                "parameters": {
                                    "name": name
                                }}
        self.update_proc_history(step)

    def add_raw_data(self, paths:str|list[str]):
        data = read_data(paths)
        self.raw_data = ExpData(data, xlabel="energy", ylabel="mu")
        self.proc_history = []
        self.proc_data = {}
        step: ProcessingStep = {"name": "read data", "parameters":{
                                "paths": paths
                                }}
        
        self.update_proc_history(step)

    def update_proc_history(self, step:ProcessingStep):
        self.proc_history.append(step)

    def add_proc_data(self, results:ProcessingResult):
        xlabel = "energy"; ylabel = "mu"
        data = results["data"]
        info = results["info"]
        name = results["name"]
        meta = results["meta"]
        overwrite = results["overwrite"]

        params = info["parameters"]

        if "xlabel" in params.keys(): xlabel = params["xlabel"]
        if "ylabel" in params.keys(): ylabel = params["ylabel"]

        proc_data = ProcData(xdata=data["xdata"], ydata=data["ydata"],
                             xlabel=xlabel, ylabel=ylabel, meta=meta,
                             name=name)
        
        if overwrite is True:
            if len(list(self.proc_data.keys())) > 0:
                # delete most recent entry and replace with this one.
                recent = list(self.proc_data.keys())[-1]
                self.remove_proc_data(recent)

        self.proc_data[name] = proc_data
        self.update_proc_history(step=info)

        # update main data to this most recently processed one.
        self.set_main_dataset(name)

    def remove_proc_data(self, name:str):
        if len(list(self.proc_data.keys())) > 0:
            if name in self.proc_data.keys():
                del self.proc_data[name]

    def change_mode(self,
                    name:Literal["raw", "main"], 
                    mode:Literal["transmission", "fluorescence"],):
        if name == "main":
            old_mode = None
            if isinstance(self.main_dataset, ExpData):
                old_mode = self.main_dataset.mode
            else:
                old_mode = self.main_dataset.metadata
                if "mode" in self.main_dataset.metadata.keys():
                    old_mode = self.main_dataset.metadata["mode"]
            if old_mode == mode:
                return
            
            mode_change = getattr(self.main_dataset, "change_mode")
            if callable(mode_change):
                self.main_dataset.change_mode(mode)
        else:
            if self.raw_data.mode == mode:
                return
            self.raw_data.change_mode(mode)

        step: ProcessingStep = {"name": "change mode", "parameters":
                            {
                            "dataset name":name, "mode":mode
                            }}
        
        self.update_proc_history(step)

    def crop_data(self, name:str,
                  xrange:tuple[int, int]|tuple[tuple,tuple]|None):
        if xrange is not None:
            x, y = crop_xy(self.main_dataset.xdata,
                        self.main_dataset.ydata,
                        bounds = xrange,
                        mode="index")
            
        result: ProcessingResult = {"data":{"xdata":x, "ydata":y},
                            "info":{"name":"Crop Data", 
                                    "parameters":{"xrange":xrange}},
                            "meta": self.main_dataset.metadata,
                            "name": name,
                            "overwrite": False
                        }
        self.add_proc_data(result)

    def shift_data(self, name:str, xdata, ref_edge:str, ref_symbol:str,
                   Eshifts: int | np.ndarray | Any ):
        x = shift_to_iref(xdata, Eshifts)

        meta = self.main_dataset.metadata
        meta["ref edge"] = ref_edge
        meta["ref symbol"] = ref_symbol
        result:ProcessingResult = {
            "data": {"xdata":x, "ydata":self.main_dataset.ydata},
            "info": {"name": "shift to Iref",
                     "parameters":{"delta_e":Eshifts}
                     },
            "meta": meta,
            "name": name,
            "overwrite":False
        }
        self.add_proc_data(result)

    def stack_data(self, name:str):
        energy_out = get_target_energy(self.main_dataset.xdata)
        mu_out = interp_stack(self.main_dataset.xdata,
                              self.main_dataset.ydata,
                              energy_out)

        result: ProcessingResult = {
            "data":{"xdata":energy_out, "ydata":mu_out},
            "info":{"name":"stack data", "parameters":{}},
            "name": name,
            "meta":self.main_dataset.metadata,
            "overwrite":False
        }
        self.add_proc_data(result)