# provider class for the new model from `another_model`
from .model import (FullDataModel, ExpData, ProcData, ProcessingResult,
                            ProcessingStep, XYData)
from functools import partial
from typing import Any, Literal, TypedDict
from xas_ui.ui.main_window import MainWindow
from .data_utils import align_and_stack

from .__xas_toolbox import shift_to_iref

# change provider/model to have a main dataset.

class MutationParams(TypedDict):
    fn_name: str
    params: dict[str, Any]

class Provider:
    def __init__(self, model:FullDataModel, app:MainWindow):

        self.model = model
        self.app = app

        self.app.main_widget.signals.runner.connect(self.mutate_data)
        self.app.main_widget.dataset_select.signals.main_changed.connect(self.model.change_main_data)

        self.model.signals.raw_data.connect(self.on_raw_data_change)
        self.model.signals.proc_data.connect(self.on_proc_data_change)
        self.model.signals.metadata.connect(self.on_metadata_change)
        self.model.signals.main_data.connect(self.on_main_data_change)


    def mutate_data(self, args:tuple[Literal["raw", "proc"],
                                     MutationParams|ProcessingResult]):
        valtype = args[0]
        kwargs = args[1]
        if valtype == "raw":
            self.mutate_raw_data(kwargs)
        else:
            self.mutate_processed_data(kwargs)

    def mutate_raw_data(self, kwargs:MutationParams):

        # todo: clean this up to use the ProcessingResult dict.
        # so i dont have to define the `step` variable below.
        
        fn_name = kwargs["fn_name"]
        params = kwargs["params"]
        if fn_name == "change mode":
            self.model.raw_data.change_mode(**params)
        if fn_name == "read data":
            self.model.add_raw_data(**params)

        step = {"name": fn_name,
                "parameters":{k:v for k, v in params.items()}}
            
        self.model.update_proc_history(step)

    def mutate_processed_data(self, kwargs:ProcessingResult):
        fn = kwargs["info"]["name"]
        if fn == "stack data":
            data = align_and_stack(self.model.raw_data.data)
            kwargs["data"]["xdata"] = data.energy
            kwargs["data"]["ydata"] = data.mu

        if fn == "shift data":
            xdata = kwargs["data"]["xdata"]
            Eshifts = kwargs["info"]["parameters"]["Eshift"]
            xdata = shift_to_iref(xdata, Eshifts)
            kwargs["data"]["xdata"] = xdata
        
        self.model.add_proc_data(kwargs)


    def on_raw_data_change(self, data:ExpData):
        # update and clear things as needed.
        self.app.main_widget.on_raw_data_change(data)

    def on_main_data_change(self, data:ExpData|ProcData):
        print(data.xdata.shape)
        print(data.ydata.shape)
        self.app.main_widget.on_main_data_change(data)

    def change_proc_data(self, result:ProcessingResult):
        self.model.add_proc_data(result)

    def on_proc_data_change(self, data:ProcData):
        # update + clear as needed.
        self.app.main_widget.on_proc_data_change(data)

    def on_metadata_change(self, data:list[ProcessingStep]):
        # update + clear as needed.
        self.app.main_widget.history_widget.update_view(self.model.proc_history)