from .data_model import DataModel
from analysis_ui.windows.main_window import MainWindow

from typing import Literal

class DataPresenter:
    def __init__(self, model:DataModel, view:MainWindow):
        self.data_model = model
        self.file_view = view.main_widget.file_reader
        self.raw_data_view = view.main_widget.raw_data_view
        self.mode_setter = view.main_widget.mode_setter
        self.pre_options = view.main_widget.pre_options

        self.raw_data_plot = view.main_widget.raw_data_plot

        self.file_view.signals.result.connect(self.data_model.read_data)
        self.file_view.signals.finished.connect(self.on_data_change)

        self.mode_setter.signals.result.connect(self.change_mode)
        self.mode_setter.signals.finished.connect(self.on_mode_change)

        self.pre_options.io_signals.result.connect(self.data_model.read_data)
        self.pre_options.io_signals.finished.connect(self.on_data_change)

    def change_mode(self,
        mode:Literal["transmission", "fluorescence", "reference"]):
        if mode is not None:
            self.data_model.mode = mode

    def on_data_change(self):
        data = self.data_model.data
        self.raw_data_view.update_view(data)
        self.mode_setter.update_view(data)
        self.raw_data_plot.plot_data(data)
        self.pre_options.update_view(data)

    def on_mode_change(self):
        data = self.data_model.data
        self.raw_data_view.update_view(data)
        self.raw_data_plot.plot_data(data)
        self.pre_options.update_view(data)

