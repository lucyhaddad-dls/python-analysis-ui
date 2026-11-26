

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout,
                               QPushButton, QMainWindow)
from .components.file_dialog_widget import FileDialogWidget
from xas_ui.model.signal_utils import DataModelSignals
from .components.stacked_data_viewer import DatasetViewer
from .components.metaview import HistoryView
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from xas_ui.ui.plotting import StackedDataPlot
from typing import Literal

class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.signals = DataModelSignals()

        layout = QHBoxLayout(); self.setLayout(layout)

        self.history_widget = HistoryView()
        history_button = QPushButton("Show Processing History")
        history_button.clicked.connect(self.history_widget.show)

        self.file_dialog = FileDialogWidget(self)
        self.file_dialog.signals.result.connect(self.on_read_data)

        self.dataset_viewer = DatasetViewer(self)
        self.dataset_viewer.widgets["raw data"].signals.result.connect(self.on_change_mode)

        lhs_layout = QVBoxLayout(); layout.addLayout(lhs_layout)
        tmp_layout = QHBoxLayout()
        [tmp_layout.addWidget(w) for w in [self.file_dialog, history_button]]
        lhs_layout.addLayout(tmp_layout)

        data_layout = QHBoxLayout()
        data_layout.addWidget(self.dataset_viewer)
        lhs_layout.addLayout(data_layout)

        raw_data_plot = StackedDataPlot(self)
        layout.addWidget(raw_data_plot)

        self.plots = {"raw data": raw_data_plot,}

    def on_read_data(self, files:str|list[str]):
        self.signals.runner.emit({"fn_name": "read data",
                                  "params":{"paths":files}})
        self.signals.finished.emit()

    def on_change_mode(self, mode:Literal["fluorescence", "transmission"]):
        self.signals.runner.emit({"fn_name": "change mode",
                                    "params": {"mode":mode}})
        self.signals.finished.emit()


    def on_raw_data_change(self, data:ExpData):
        # clear processed data widget + update raw
        # data viewer.
        self.dataset_viewer.widgets["raw data"].update_view(data)
        self.plots["raw data"].plot_raw_data(data)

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