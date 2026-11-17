from PySide6.QtWidgets import QMainWindow, QHBoxLayout, QWidget, QVBoxLayout
from python_analysis_ui.components.file_reader import FileReader
from python_analysis_ui.utils.data import DataHolder
from python_analysis_ui.components.preprocess_data_viewer import PreprocessDataViewer
from python_analysis_ui.components.set_mode_component import SetModeWidget
from python_analysis_ui.components.preprocess_options_buttons import PreprocessOptions
from python_analysis_ui.components.roi_plot import RoiPlot
from python_analysis_ui.components.processing_options_buttons import ProcessingOptions

class MainWindow(QMainWindow):
    def __init__(self, data_holder:DataHolder):
        super().__init__()
        self.setGeometry(250, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")

        self.main_widget = MainTab(data_holder, self)
        self.setCentralWidget(self.main_widget)
        
        self.show()

class MainTab(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        layout = QHBoxLayout()

        self.data_holder = data_holder # all child widgets can call parent.data_holder to access data.

        self.file_reader = FileReader(self)
        self.mode_select = SetModeWidget(self)
        self.file_reader.setMaximumHeight(100)
        self.mode_select.setMaximumHeight(100)

        self.plot = RoiPlot(self.data_holder, self)
        self.pre_data_view = PreprocessDataViewer(self)
        self.pre_data_view.setMaximumHeight(250)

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

        layout.addLayout(split_layout)

        layout.addWidget(self.plot)

        self.setLayout(layout)

    def read_data(self, paths:list[str]|str):
        self.data_holder.read_data(paths)

        self.mode_select.update_options()
        self.pre_data_view.update_view()
        self.pre_options.refresh_view()
        self.proc_options.refresh_view()
        self.plot.set_data()

    def update_mode(self):
        self.pre_data_view.update_view()
        self.pre_options.refresh_view()
        self.proc_options.refresh_view()
        self.plot.set_data()