import sys
from PySide6.QtWidgets import QApplication
from xas_ui.model.data_model import DataModel
from xas_ui.model.presenter import DataPresenter
from xas_ui.ui.main_window import MainWindow

def run():

    app = QApplication(sys.argv)
    model = DataModel()
    window = MainWindow()
    presenter = DataPresenter(model=model, view=window)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run()