from PySide6.QtWidgets import (QMainWindow, QHBoxLayout, QVBoxLayout, QWidget,
                               QLabel)
from .components.file_dialog import FileDialogWidget
from .components.dataset_viewer import DatasetViewer
from xas_ui.model.data_model import XYData
from .components.plotting.stacked_data_plot import StackedDataPlot

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

    
        layout = QVBoxLayout(); self.setLayout(layout)

        self.file_dialog = FileDialogWidget(self)
        datasetviewer = DatasetViewer(self)
        layout.addWidget(self.file_dialog)

        raw_data_plot = StackedDataPlot()

        raw_data_layout = QHBoxLayout()
        raw_data_layout.addWidget(datasetviewer)
        raw_data_layout.addWidget(raw_data_plot)
        layout.addLayout(raw_data_layout)

        self.raw_data_updates = [datasetviewer.widgets["raw data"].show_data,
                                 raw_data_plot.plot_raw_data,
                                 ]
        
        self.proc_data_updates = [datasetviewer.widgets["proc data"].update_data,] 

        # list of widgets which are able to alter the raw data:
        self.raw_data_changes = {"mode": datasetviewer.widgets["raw data"].signals,
                                 }

        self.plots = {"raw": raw_data_plot}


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

