import sys
from PySide6.QtWidgets import QApplication
from xas_ui.ui.main_window import MainWindow
from xas_ui.misc.signal_utils import DataSignals, WorkerSignals
from xas_ui.misc.signal_manager import SignalManager
from xas_ui.misc.app import App
from xas_ui.model import FullDataViewModel, FullDataModel

def run():

    app = QApplication()
    signal_manager = SignalManager()

    data_model = FullDataModel()
    data_view_model = FullDataViewModel(data_model)

    window = MainWindow(model_view=data_view_model,
                        signal_manager=signal_manager)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run()