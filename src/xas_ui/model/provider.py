# provider class for the new model from `another_model`
from .model import (FullDataModel, ExpData, ProcData, ProcessingResult,
                            ProcessingStep)
from functools import partial
from typing import Any, Literal
from xas_ui.ui.main_window import MainWindow

class Provider:
    def __init__(self, model:FullDataModel, app:MainWindow):

        self.model = model
        self.app = app

        self.app.main_widget.signals.raw_data.connect(self.change_raw_data)

        self.model.signals.raw_data.connect(self.on_raw_data_change)
        self.model.signals.proc_data.connect(self.on_proc_data_change)
        self.model.signals.metadata.connect(self.on_metadata_change)

    def change_raw_data(self, files):
        self.model.add_raw_data(files)
        
    def on_raw_data_change(self, data:ExpData):
        # update and clear things as needed.
        self.app.main_widget.on_raw_data_change(data)

    def change_proc_data(self, result:ProcessingResult):
        self.model.add_proc_data(result)

    def on_proc_data_change(self, data:ProcData):
        # update + clear as needed.
        self.app.main_widget.on_proc_data_change(data)

    def on_metadata_change(self, data:list[ProcessingStep]):
        # update + clear as needed.
        self.app.main_widget.history_widget.update_view(self.model.proc_history)