from .data_model import DataModel
from analysis_ui.windows.main_window import MainWindow
from PySide6.QtCore import Slot

class DataPresenter:
    def __init__(self, model:DataModel, view:MainWindow):
        self.data_model = model
        self.file_view = view.main_widget.file_reader
        self.raw_data_view = view.main_widget.raw_data_view

        self.file_view.signals.result.connect(self.read_data)
        self.file_view.signals.finished.connect(self.refresh_main_window)

    def read_data(self, files):
        self.data_model.read_data(files)

    def refresh_main_window(self):
        data = self.data_model.data
        self.raw_data_view.update_view(data)
