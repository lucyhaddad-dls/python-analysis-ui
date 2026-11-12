import sys
from windows.main_window import MainWindow
from PySide6.QtWidgets import QApplication

def run():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    run()