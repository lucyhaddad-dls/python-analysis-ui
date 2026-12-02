from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout,
                               QPushButton, QMainWindow, QApplication)
from .components.file_dialog import FileDialogWidget

from xas_ui.model.data_model import ExpData, ProcData
from xas_ui.model.view_model import FullDataViewModel
from xas_ui.misc.signal_utils import SignalManager

from .components.dataview.stacked_data_view import StackedDataView

class MainWidget(QWidget):
    def __init__(self, model_view: FullDataViewModel, 
                 signal_manager: SignalManager,
                 parent=None):
        super().__init__()

        self._dataViewModel = model_view
        self._signalManager = signal_manager

        layout = QHBoxLayout(); self.setLayout(layout)
        lhs_layout = QVBoxLayout(); layout.addLayout(lhs_layout)

        file_dialog = FileDialogWidget(signal=self._signalManager.rawDataChanged)
        
        lhs_layout.addWidget(file_dialog)

        self.data_viewer = StackedDataView(mode_signal=self._signalManager.rawDataChanged.changeMode)
        lhs_layout.addWidget(self.data_viewer)

        self._signalManager.rawDataChanged.readNewData.connect(self._dataViewModel.add_raw_data)

        self._dataViewModel.dataSignals.rawData.connect(self.raw_data_change)

    
    def raw_data_change(self, data:ExpData):
        self.data_viewer.widgets["raw data"].update_view(data)

class MainWindow(QMainWindow):
    def __init__(self, model_view: FullDataViewModel,
                 signal_manager: SignalManager):
        super().__init__()
        self.setGeometry(2000, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")

        self.main_widget = MainWidget(model_view, signal_manager, self)
        self.setCentralWidget(self.main_widget)
        self.show()

