import sys
from PySide6.QtWidgets import QApplication
from model import DataModel
from main_window import MainWindow
from presenter import DataPresenter

def run():

    app = QApplication(sys.argv)

    model = DataModel()
    window = MainWindow()
    presenter = DataPresenter(model=model, view=window)

    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    run()