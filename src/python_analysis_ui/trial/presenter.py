from model import DataModel
from main_window import MainWindow

class DataPresenter:
    def __init__(self, model: DataModel, view:MainWindow):

        self.data_model = model

        self.file_view = view.main_widget.file_reader
        self.file_view.io_signals.result.connect(self.read_data)

    def read_data(self, files:str|list[str]|IOError):
        if isinstance(files, IOError):
            return files
        self.data_model.read_data(files)
