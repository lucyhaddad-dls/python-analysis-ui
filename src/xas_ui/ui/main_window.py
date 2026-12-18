from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout,
                               QPushButton, QMainWindow, QApplication)

from functools import partial

from xas_ui.model.data_model import ExpData, ProcData, ProcessingStep
from xas_ui.model.view_model import FullDataViewModel
from xas_ui.misc.signal_utils import SignalManager

from .components.dataview.stacked_data_view import StackedDataView
from .components.dataview.main_dataset_select import MainDatasetSelect
from .components.plotting.plot_widget import PlotWidget
from .components.processing.preprocessing_list import PreprocessingList
from .components.processing.corrections_list import CorrectionsList
from .components.processing.fitting_list import FittingList
from .components.processing.transforms_list import TransformsList
from .components.menu_bar import MenuBar

class MainWidget(QWidget):
    def __init__(self, model_view: FullDataViewModel, 
                 signal_manager: SignalManager,
                 parent=None):
        super().__init__()

        self._dataViewModel = model_view
        self._signalManager = signal_manager

        raw_data_signal = self._signalManager.rawDataChanged
        proc_data_signal = self._signalManager.procDataChanged
        main_data_signal = self._signalManager.mainDatasetChanged

        v_layout = QVBoxLayout(); self.setLayout(v_layout)

        self.menu = MenuBar(file_open_signal=raw_data_signal)
        v_layout.addWidget(self.menu)

        layout = QHBoxLayout(); v_layout.addLayout(layout)
        lhs_layout = QVBoxLayout(); layout.addLayout(lhs_layout)

        self.main_data_select = MainDatasetSelect(main_data_signal=main_data_signal,
                                                  proc_data_signal=proc_data_signal)
        
        lhs_layout.addWidget(self.main_data_select)

        self.data_viewer = StackedDataView(mode_signal=raw_data_signal.changeMode)
        lhs_layout.addWidget(self.data_viewer)

        self.preprocessing_list = PreprocessingList(proc_data_signal=proc_data_signal,
                                                    file_open_signal=raw_data_signal)
        lhs_layout.addWidget(self.preprocessing_list)

        self.corrections_list = CorrectionsList(proc_data_signal=proc_data_signal)
        lhs_layout.addWidget(self.corrections_list)

        self.fitting_list = FittingList(proc_data_signal=proc_data_signal)
        lhs_layout.addWidget(self.fitting_list)

        self.transforms_list = TransformsList(proc_data_signal=proc_data_signal)

        self.data_plot = PlotWidget()
        layout.addWidget(self.data_plot)

        # signals from app to data view
        raw_data_signal.readNewData.connect(self._dataViewModel.add_raw_data)
        main_data_signal.result.connect(self._dataViewModel.update_main_dataset)
        raw_data_signal.changeMode.connect(partial(self._dataViewModel.change_data_mode, "raw"))
        proc_data_signal.result.connect(self._dataViewModel.process_data)
        # signals from data view to app
        self._dataViewModel.procDataChanged.result.connect(self.on_proc_data_change)
        self._dataViewModel.mainDatasetChanged.result.connect(self.on_main_data_change)
        self._dataViewModel.historyUpdate.result.connect(self.on_update_history)
    

    def on_proc_data_change(self, data:dict[str, ProcData]):
        self.data_viewer.widgets["proc data"].update_view(data)
        self.main_data_select.update_view(data)

    def on_main_data_change(self, data:ExpData|ProcData):  
        self.data_plot.set_data(data)
        self.preprocessing_list.update_view(data)
        self.corrections_list.update_view(data)
        self.fitting_list.update_view(data)
        self.transforms_list.update_view(data)

    def on_update_history(self, steps:None|list[ProcessingStep]):
        self.menu.update_history(steps)

class MainWindow(QMainWindow):
    def __init__(self, model_view: FullDataViewModel,
                 signal_manager: SignalManager):
        super().__init__()
        # self.setGeometry(2000, 100, 1500, 1000)
        self.setGeometry(150, 100, 1500, 1000)
        self.setWindowTitle("XAS UI")

        self.main_widget = MainWidget(model_view, signal_manager, self)
        self.setCentralWidget(self.main_widget)
        self.show()
