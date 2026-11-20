from .data_model import DataModel, make_xy_data
from xas_ui.ui.main_window import MainWindow


class DataPresenter:
    def __init__(self, model:DataModel, view:MainWindow):


        self.model = model
        self.view = view
        main_widget = view.main_widget

        file_reader = main_widget.file_dialog
        file_reader.signals.result.connect(self.on_read_data)

        self.raw_data_updates = main_widget.raw_data_updates
        self.proc_data_updates = main_widget.proc_data_updates

    def on_read_data(self, files):
        self.model.add_raw_data(files)
        for fn in self.raw_data_updates:
            fn(self.model.raw_data)