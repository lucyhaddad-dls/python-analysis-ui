# provider class for the new model from `another_model`
from .another_model import (FullDataModel, ExpData, ProcData, ProcessingResult,
                            ProcessingStep)
from functools import partial
from typing import Any, Literal

class Provider:
    def __init__(self, model:FullDataModel, app):

        self.model = model
        self.app = app

        self.model.signals.raw_data.connect(self.on_raw_data_change)
        self.model.signals.proc_data.connect(self.on_proc_data_change)
        self.model.signals.metadata.connect(self.on_metadata_change)


    def change_raw_data(self, files):
        self.model.add_raw_data(files)

    def on_raw_data_change(self, data:ExpData):
        # update and clear things as needed.
        ...

    def change_proc_data(self, result:ProcessingResult):
        self.model.add_proc_data(result)

    def on_proc_data_change(self, data:ProcData):
        # update + clear as needed.
        ...

    def on_metadata_change(self, data:list[ProcessingStep]):
        # update + clear as needed.
        ...