from .data_model import DataModel, get_xy_mode, XYData
from xas_ui.ui.main_window import MainWindow
from functools import partial
from typing import Literal, Any

class DataPresenter:
    def __init__(self, model:DataModel, view:MainWindow):

        self.model = model
        self.view = view
        main_widget = view.main_widget

        file_reader = main_widget.file_dialog

        # change raw_data
        file_reader.signals.result.connect(self.on_read_data)

        # change raw_data mode and any other small attrs.
        for k, v in main_widget.raw_data_changes.items():
            v.result.connect(partial(self.on_update_data,
                                 "raw", k))

        self.raw_data_updates = main_widget.raw_data_updates
        self.proc_data_updates = main_widget.proc_data_updates
        self.plot_updates = main_widget.plots

        for signal in main_widget.proc_data_changes:
            signal.result.connect(self.on_process_data)

    def on_read_data(self, files):
        self.model.add_raw_data(files)
        for fn in self.raw_data_updates:
            fn(self.model.raw_data)
        
        self.model.processed_data = None
        self.plot_updates["proc"].clear_plot()

    def on_update_data(self, datatype:Literal["raw", "processed"], 
                       attr:Literal["mode","xdata","ydata",
                                    "edge", "atsym",],
                       values:Any):
        if datatype == "raw":
            self.model.update_raw_data(attr, values)
            self.plot_updates["raw"].plot_raw_data(self.model.raw_data)

    def on_process_data(self, result_dict:dict):
        data = result_dict["data"]
        xy = XYData(stage_label="processed")
        xy.xdata = data["xdata"]
        xy.ydata = data["ydata"]
        xy.xlabel = "xdata"
        xy.ylabel = "ydata"

        params = result_dict["params"]
        self.model.add_processed_data(xy)
        self.model.update_process_info(params)

        for fn in self.proc_data_updates:
            fn(xy)
        self.plot_updates["proc"].plot_data(xy.xdata, xy.ydata, xy_mode=get_xy_mode(xy.xdata, xy.ydata))
