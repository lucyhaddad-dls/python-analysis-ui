import sys
from python_analysis_ui.windows.main_window import MainWindow
from PySide6.QtWidgets import QApplication
from python_analysis_ui.utils.data import DataHolder, ProcDataHolder

def run():
    app = QApplication(sys.argv)
    # init the DataHolder here?
    data = DataHolder()
    proc_data = ProcDataHolder()
    window = MainWindow(data, proc_data)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    run()