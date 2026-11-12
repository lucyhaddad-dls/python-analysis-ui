import sys
from windows.main_window import MainWindow
from PySide6.QtWidgets import QApplication
from utils.data import DataHolder

def run():
    app = QApplication(sys.argv)
    # init the DataHolder here?
    data = DataHolder()
    window = MainWindow(data)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    run()