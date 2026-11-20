from .data_model import DataModel
from xas_ui.ui.main_window import MainWindow


class DataPresenter:
    def __init__(self, model:DataModel, view:MainWindow):
        
        self.model = model
        self.view = view
