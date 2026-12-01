

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout,
                               QPushButton, QMainWindow)
from .components.file_dialog_widget import FileDialogWidget
from xas_ui.model.signal_utils import DataModelSignals
from .components.stacked_data_viewer import DatasetViewer
from .components.main_dataset_select import MainDatasetSelect
from .components.metaview import HistoryView
from .components.processing.preprocessing_widgets import PreprocessingWidgets
from .components.processing.processing_widgets import ProcessingWidgets
from .components.diagnostics.diagnostics_widgets import DiagnosticsWidgets
from xas_ui.model.model import ExpData, ProcData, ProcessingResult
from xas_ui.ui.plotting.stacked_data_plot import StackedDataPlot

from typing import Literal

# add in outlier correction [wip]
# add in fitting routines
# add in pca [wip]
# add in exafs routines


class MainWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.signals = DataModelSignals()

        layout = QHBoxLayout(); self.setLayout(layout)

        self.history_widget = HistoryView()
        self.history_button = QPushButton("Show Processing History")
        self.history_button.clicked.connect(self.show_history)

        self.file_dialog = FileDialogWidget(self)
        self.file_dialog.signals.result.connect(self.on_read_data)

        self.dataset_select = MainDatasetSelect(self)
        self.dataset_select.signals.axis_changed.connect(self.on_save_new_data)

        self.dataset_viewer = DatasetViewer(self)
        self.dataset_viewer.widgets["raw data"].signals.result.connect(self.on_change_mode)

        lhs_layout = QVBoxLayout(); layout.addLayout(lhs_layout)
        tmp_layout = QHBoxLayout()
        [tmp_layout.addWidget(w) for w in [self.file_dialog, self.history_button]]
        lhs_layout.addLayout(tmp_layout)

        lhs_layout.addWidget(self.dataset_select)

        data_layout = QHBoxLayout()
        data_layout.addWidget(self.dataset_viewer)
        lhs_layout.addLayout(data_layout)

        processing_layout = QVBoxLayout()
        preprocessing_widget = PreprocessingWidgets(self)
        diagnostic_widget = DiagnosticsWidgets(self)
        processing_widget = ProcessingWidgets(self)
        
        [processing_layout.addWidget(w) for w in [preprocessing_widget,
                                                   diagnostic_widget,
                                                   processing_widget,
                                                  ]]
        lhs_layout.addLayout(processing_layout)

        self.processing_widgets = [preprocessing_widget, 
                                   diagnostic_widget,
                                    processing_widget]

        preprocessing_widget.signals.result.connect(self.on_save_new_data)
        processing_widget.signals.result.connect(self.on_save_new_data)

        raw_data_plot = StackedDataPlot(parent=self)
        layout.addWidget(raw_data_plot)

        self.plots = {"raw data": raw_data_plot,}

    def on_read_data(self, files:str|list[str]):
        self.signals.runner.emit(("raw", {"fn_name": "read data",
                                  "params":{"paths":files}}))
        self.signals.finished.emit()

    def on_change_mode(self, mode:Literal["fluorescence", "transmission"]):
        self.signals.runner.emit(("raw", {"fn_name": "change mode",
                                    "params": {"mode":mode}}))
        self.signals.finished.emit()

    def on_raw_data_change(self, data:ExpData):
        self.dataset_viewer.widgets["raw data"].update_view(data)
        self.dataset_select.update_view(data)

    def on_proc_data_change(self, data:dict[str, ProcData]|None):
        self.dataset_viewer.widgets["proc data"].update_view(data)
        self.dataset_select.update_view(data)

    def on_main_data_change(self, data:ProcData|ExpData):
        self.plots["raw data"].set_data(data)

        [widget.enable_buttons(data) for widget in self.processing_widgets]
        self.dataset_select.set_xy_data(data)

    def on_save_new_data(self, new_data:ProcessingResult):
        self.signals.runner.emit(("proc", new_data))

    def show_history(self):
        if self.history_widget.isHidden() is True:
            self.history_widget.show()
            self.history_button.setText("Hide Processing History")
        else:
            self.history_widget.hide()
            self.history_button.setText("Show Processing History")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # self.setGeometry(250, 100, 1500, 1000)
        self.setGeometry(2000, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")
        self.setProperty("cssClass", "light")
        self.main_widget = MainWidget(self)
        self.setCentralWidget(self.main_widget)
        self.show()