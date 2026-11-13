from PySide6.QtWidgets import QMainWindow, QHBoxLayout, QWidget, QVBoxLayout
from python_analysis_ui.components.file_reader import FileReader
from python_analysis_ui.utils.data import DataHolder
from python_analysis_ui.components.preprocess_data_viewer import PreprocessDataViewer
from python_analysis_ui.components.set_mode_component import SetModeWidget
from python_analysis_ui.components.basic_plot import BasicPlot
from python_analysis_ui.components.preprocess_options_buttons import PreprocessOptions

from python_analysis_ui.components.full_dataset_viewer import FullDatasetView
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

        # this can be taken out later.
        self.data_view = FullDatasetView(self)

        
        self.plot = BasicPlot(self)
        self.pre_data_view = PreprocessDataViewer(self)
        self.pre_options = PreprocessOptions(self)

        split_layout = QVBoxLayout()

        file_layout = QVBoxLayout()

        hlayout = QHBoxLayout()
        [hlayout.addWidget(w) for w in [self.file_reader, self.mode_select]]

        file_layout.addLayout(hlayout)
        file_layout.addWidget(self.data_view)

        split_layout.addLayout(file_layout)
        split_layout.addWidget(self.pre_data_view)
        split_layout.addWidget(self.pre_options)

        layout.addLayout(split_layout)

        layout.addWidget(self.plot)

        self.setLayout(layout)

    def read_data(self, paths:list[str]|str):
        self.data_holder.read_data(paths)
        self.data_view.display_data()
        self.mode_select.update_options()
        self.pre_data_view.update_view()

    def update_mode(self):
        self.pre_data_view.update_view()