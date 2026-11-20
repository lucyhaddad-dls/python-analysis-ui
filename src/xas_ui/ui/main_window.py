from PySide6.QtWidgets import (QMainWindow, QHBoxLayout, QVBoxLayout, QWidget,
                               QLabel)
from .components.file_dialog import FileDialogWidget
from .components.dataset_viewer import DatasetViewer
from xas_ui.model.data_model import XYData

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

    
        layout = QVBoxLayout(); self.setLayout(layout)

        self.file_dialog = FileDialogWidget(self)
        datasetviewer = DatasetViewer(self)
        layout.addWidget(self.file_dialog)
        layout.addWidget(datasetviewer)

        self.raw_data_updates = [datasetviewer.widgets["raw data"].show_data,]
        self.proc_data_updates = [datasetviewer.widgets["proc data"].update_data,] 

        # list of widgets which are able to alter the raw data:
        self.raw_data_changes = {"mode": datasetviewer.widgets["raw data"].signals,
                                 }
        # self.proc_data_changes = {}

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")
        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.show()

