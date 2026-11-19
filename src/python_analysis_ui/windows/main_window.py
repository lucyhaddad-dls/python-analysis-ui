from PySide6.QtWidgets import (QMainWindow, QHBoxLayout, QWidget, QVBoxLayout,
                               QLabel)
from python_analysis_ui.components.file_reader import FileReader
from python_analysis_ui.utils.data import DataHolder, ProcDataHolder
from python_analysis_ui.components.preprocess_data_viewer import PreprocessDataViewer
from python_analysis_ui.components.set_mode_component import SetModeWidget
from python_analysis_ui.components.processing.preprocess_options_buttons import PreprocessOptions
from python_analysis_ui.components.processing.processing_options_buttons import ProcessingOptions
from python_analysis_ui.components.plotting.data_plot import DataPlot, DataPlotter
from python_analysis_ui.components.processed_data_viewer import ProcessedDataViewer

class MainWindow(QMainWindow):
    def __init__(self, data_holder:DataHolder, proc_data:ProcDataHolder):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")

        self.main_widget = MainTab(data_holder, proc_data, self)
        self.setCentralWidget(self.main_widget)
        
        self.show()

class MainTab(QWidget):
    def __init__(self, data_holder:DataHolder, proc_data:ProcDataHolder, parent=None):
        super().__init__()
        layout = QHBoxLayout()

        self.data_holder = data_holder # all child widgets can call parent.data_holder to access data.
        self.proc_data = proc_data # child widgets who need it can send data here.

        self.file_reader = FileReader(self)
        self.mode_select = SetModeWidget(self)
        self.file_reader.setMaximumHeight(100)
        self.mode_select.setMaximumHeight(100)

        self.plot = DataPlot(self.data_holder, self)
        self.pre_data_view = PreprocessDataViewer(self)
        self.pre_data_view.setMaximumHeight(250)

        # want to add a proc_data_view too.
        self.proc_data_view = ProcessedDataViewer(self)
        self.pre_options = PreprocessOptions(self)
        self.proc_options = ProcessingOptions(self)

        split_layout = QVBoxLayout()

        file_layout = QVBoxLayout()

        hlayout = QHBoxLayout()
        [hlayout.addWidget(w) for w in [self.file_reader, self.mode_select]]

        file_layout.addLayout(hlayout)

        split_layout.addLayout(file_layout)
        split_layout.addWidget(self.pre_data_view)
        split_layout.addWidget(self.pre_options)
        split_layout.addWidget(self.proc_options)

        split_layout.addWidget(self.proc_data_view)

        layout.addLayout(split_layout)

        plot_layout = QVBoxLayout(); layout.addLayout(plot_layout)
        tmp_layout = QVBoxLayout(); tmp_layout.addWidget(QLabel("Raw Data"))
        tmp_layout.addWidget(self.plot)
        plot_layout.addLayout(tmp_layout)

        tmp_layout = QVBoxLayout()
        tmp_layout.addWidget(QLabel("Preprocessed Data"))
        self.plot_preprocess = DataPlotter(self)
        tmp_layout.addWidget(self.plot_preprocess)
        plot_layout.addLayout(tmp_layout)
        self.setLayout(layout)

    def update_widgets(self):
        self.mode_select.update_view()
        self.pre_data_view.update_view()
        self.pre_options.update_view()
        self.proc_options.update_view()
        self.proc_data_view.update_view()
        self.plot.update_view()

    def read_data(self, paths:list[str]|str):
        self.data_holder.read_data(paths)
        self.update_widgets()