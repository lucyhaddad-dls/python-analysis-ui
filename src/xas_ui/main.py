import sys
from PySide6.QtWidgets import QApplication
from xas_ui.model.model import FullDataModel
from xas_ui.model.provider import Provider
from xas_ui.ui.main_window import MainWindow

def run():

    app = QApplication(sys.argv)
    model = FullDataModel()
    window = MainWindow()
    presenter = Provider(model=model, app=window)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run()