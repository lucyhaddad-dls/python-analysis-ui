from .data_model import ExpData, ProcData, ProcessingStep, XYData, ProcessingResult
from xas_toolbox.io import XasMeasurement, read_data
import numpy as np

class FullDataModel:
    raw_data: None | ExpData = None
    proc_data: None | dict[str, ProcData] = None
    main_dataset: str | None = None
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
        self.set_main_dataset("Raw Data")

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
            
            