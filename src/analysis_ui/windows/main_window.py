
from PySide6.QtWidgets import (QMainWindow, QHBoxLayout, QVBoxLayout, QWidget,
                               QLabel)
from analysis_ui.components.file_reader import FileReader
from analysis_ui.components.mode_setter import ModeSetter
from analysis_ui.components.raw_data_view import RawDataView
from analysis_ui.components.plotting.stacked_data_plotter import StackedDataPlotter
from analysis_ui.components.preprocessing_widget import PreprocessingWidget
from analysis_ui.components.processing_widget import ProcessingWidget

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        layout = QHBoxLayout(); self.setLayout(layout)
        
        split_layout = QVBoxLayout(); layout.addLayout(split_layout)

        file_layout = QVBoxLayout(); split_layout.addLayout(file_layout)
        hlayout = QHBoxLayout(); file_layout.addLayout(hlayout)
        self.file_reader = FileReader(self)
        self.file_reader.setMaximumHeight(100)
        self.mode_setter = ModeSetter(self)
        self.mode_setter.setMaximumHeight(100)
        [hlayout.addWidget(w) for w in [self.file_reader, self.mode_setter]]

        self.raw_data_view = RawDataView(self)
        split_layout.addWidget(self.raw_data_view)

        self.pre_options = PreprocessingWidget(self)
        split_layout.addWidget(self.pre_options)

        self.proc_options = ProcessingWidget(self)
        split_layout.addWidget(self.proc_options)

        plot_layout = QVBoxLayout(); layout.addLayout(plot_layout)
        tmp_layout = QVBoxLayout()
        tmp_layout.addWidget(QLabel("Raw Data"))
        self.raw_data_plot = StackedDataPlotter(self)
        tmp_layout.addWidget(self.raw_data_plot)
        plot_layout.addLayout(tmp_layout)

        tmp_layout = QVBoxLayout()
        tmp_layout.addWidget(QLabel("Current Processed Data"))
        self.proc_data_plot = StackedDataPlotter(self)
        tmp_layout.addWidget(self.proc_data_plot)
        plot_layout.addLayout(tmp_layout)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")

        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.show()

