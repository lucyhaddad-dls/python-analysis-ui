from .data_model import DataModel, align_and_stack
from analysis_ui.windows.main_window import MainWindow
import numpy as np
from .__xas_toolbox import shift_to_iref
from xas_toolbox.io import XasMeasurement
from typing import Literal

class DataPresenter:
    def __init__(self, model:DataModel, view:MainWindow):
        self.data_model = model
        self.file_view = view.main_widget.file_reader
        self.raw_data_view = view.main_widget.raw_data_view
        self.mode_setter = view.main_widget.mode_setter
        self.pre_options = view.main_widget.pre_options
        self.proc_options = view.main_widget.proc_options
        
        self.raw_data_plot = view.main_widget.raw_data_plot

        self.file_view.signals.result.connect(self.data_model.read_data)
        self.file_view.signals.finished.connect(self.on_data_change)

        self.mode_setter.signals.result.connect(self.change_mode)
        self.mode_setter.signals.finished.connect(self.on_mode_change)

        self.pre_options.io_signals.result.connect(self.data_model.read_data)
        self.pre_options.io_signals.finished.connect(self.on_data_change)

        # starting to get messy - could deffo clean up processing versus io patterns.
        self.pre_options.ref_widget.signals.result.connect(self.shift_data)
        self.pre_options.ref_widget.signals.finished.connect(self.on_mode_change)
        self.pre_options.stack_widget.signals.result.connect(self.stack_data)
        self.pre_options.stack_widget.signals.finished.connect(self.on_mode_change)

        
      
    def change_mode(self,
        mode:Literal["transmission", "fluorescence", "reference"]):
        if mode is not None:
            self.data_model.mode = mode

    def shift_data(self, data:XasMeasurement):
        del_e = data.meta.energy_shift
        out = shift_to_iref(data.energy, del_e)
        data.energy = out
        data.auxData.energy = out
        self.data_model

    def stack_data(self,):
        data = align_and_stack(self.data_model.data)
        self.data_model.data = data

    def crop_data(self, name:str, dataset:XasMeasurement):
        print("new data with name: ", name)

    def on_data_change(self):
        data = self.data_model.data
        self.raw_data_view.update_view(data)
        self.mode_setter.update_view(data)
        self.raw_data_plot.plot_data(data)
        self.pre_options.update_view(data)
        self.proc_options.update_data(data)
        self.proc_options.widgets[0].win.signals.result.connect(self.crop_data)
        self.proc_options.widgets[0].win.signals.finished.connect(self.on_data_change)
        self.proc_options.widgets[0].win.signals.result.connect(self.crop_data)

    def on_mode_change(self):
        data = self.data_model.data
        self.raw_data_view.update_view(data)
        self.raw_data_plot.plot_data(data)
        self.pre_options.update_view(data)
        self.proc_options.update_data(data)

