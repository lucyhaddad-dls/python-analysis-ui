

from PySide6.QtWidgets import *
from .components.file_dialog_widget import FileDialogWidget
from xas_ui.model.signal_utils import DataModelSignals
from .components.stacked_data_viewer import DatasetViewer
from xas_ui.model.model import ExpData, ProcData, ProcessingResult

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.signals = DataModelSignals()

        layout = QHBoxLayout(); self.setLayout(layout)
        self.file_dialog = FileDialogWidget(self)
        self.file_dialog.signals.result.connect(self.on_read_data)

        self.dataset_viewer = DatasetViewer(self)

        lhs_layout = QVBoxLayout(); layout.addLayout(lhs_layout)
        lhs_layout.addWidget(self.file_dialog)

        data_layout = QHBoxLayout()
        data_layout.addWidget(self.dataset_viewer)
        lhs_layout.addLayout(data_layout)

    def on_read_data(self, files:str|list[str]):
        self.signals.raw_data.emit(files)

    def on_raw_data_change(self, data:ExpData):
        # clear processed data widgetd + update raw
        # data viewer.
        self.dataset_viewer.widgets["raw data"].update_view(data)

    def on_proc_data_change(self, data:ProcData):
        self.dataset_viewer.widgets["proc data"].update_view(data)

    def on_save_new_data(self, new_data:ProcessingResult):
        print("save new data.")



class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")
        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.show()