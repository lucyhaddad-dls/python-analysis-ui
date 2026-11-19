import sys
from PySide6.QtWidgets import QApplication
from analysis_ui.utils.data_model import DataModel
from analysis_ui.utils.data_presenter import DataPresenter
from analysis_ui.windows.main_window import MainWindow
# import logging

def run():
#     logging.basicConfig(level=logging.error)

    app = QApplication(sys.argv)
    model = DataModel()
    window = MainWindow()
    presenter = DataPresenter(model=model, view=window)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run()