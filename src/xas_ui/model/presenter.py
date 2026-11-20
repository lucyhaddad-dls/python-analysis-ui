from .data_model import DataModel
from xas_ui.ui.main_window import MainWindow
from .signal_utils import Worker, Slot
from PySide6.QtCore import QThreadPool

class DataPresenter:
    def __init__(self, model:DataModel, view:MainWindow):
        
        self.model = model
        self.view = view
        main_widget = view.main_widget

        file_reader = main_widget.file_dialog
        file_reader.signals.result.connect(self.read_data)

        self.raw_data_updates = main_widget.raw_data_updates
        self.proc_data_updates = main_widget.proc_data_updates

    @Slot()
    def read_data(self, files:str|list[str]):
        worker = Worker(self.model.add_raw_data, paths=files)
        worker.signals.finished.connect(self.on_raw_data_change)
        QThreadPool.globalInstance().start(worker)

    def on_raw_data_change(self):
        for fn in self.raw_data_updates:
            fn(self.model.raw_data)