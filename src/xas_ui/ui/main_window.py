from PySide6.QtWidgets import (QMainWindow, QHBoxLayout, QVBoxLayout, QWidget,
                               QLabel)
from .components.file_dialog import FileDialogWidget
from .components.dataset_viewer import DatasetViewer
from .components.preprocessing_options_viewer import PreprocessingOptionsViewer
from .components.processing_options_viewer import ProcessingOptionsViewer
from xas_ui.model.data_model import XYData
from .components.plotting.stacked_data_plot import StackedDataPlot

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

    
        layout = QHBoxLayout(); self.setLayout(layout)

        self.file_dialog = FileDialogWidget(self)
        datasetviewer = DatasetViewer(self)
        
        prepocess_widget = PreprocessingOptionsViewer(self)
        processing_widget = ProcessingOptionsViewer(self)

        raw_data_plot = StackedDataPlot()
        proc_data_plot = StackedDataPlot()

        lhs_layout = QVBoxLayout()
        lhs_layout.addWidget(self.file_dialog)

        raw_data_layout = QHBoxLayout()
        raw_data_layout.addWidget(datasetviewer)
        lhs_layout.addLayout(raw_data_layout)

        lhs_layout.addWidget(prepocess_widget)
        lhs_layout.addWidget(processing_widget)

        layout.addLayout(lhs_layout)

        plot_layout = QVBoxLayout()
        plot_layout.addWidget(raw_data_plot)
        plot_layout.addSpacing(40)
        plot_layout.addWidget(proc_data_plot)
        layout.addLayout(plot_layout)

        self.raw_data_updates = [datasetviewer.widgets["raw data"].show_data,
                                 raw_data_plot.plot_raw_data,
                                 prepocess_widget.enable_buttons,
                                 processing_widget.enable_buttons
                                 ]
        
        self.proc_data_updates = [datasetviewer.widgets["proc data"].update_data,] 

        # list of widgets which are able to alter the raw data:
        self.raw_data_changes = {"mode": datasetviewer.widgets["raw data"].signals,
                                 }

        self.proc_data_changes = [prepocess_widget.signals, 
                                  processing_widget.signals]

        self.plots = {"raw": raw_data_plot, "proc": proc_data_plot}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")
        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.show()

