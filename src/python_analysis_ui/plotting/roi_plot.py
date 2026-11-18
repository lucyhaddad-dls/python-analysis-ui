
from PySide6.QtWidgets import (QWidget, QHBoxLayout)
import numpy as np
from python_analysis_ui.utils.data import DataHolder, get_edge_symbol
from .image_plot import ImgCanvas
from .line_plot import LineCanvas

class RoiPlot(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.data_holder = data_holder

        self._ylabel:str = "mu"
        self._xlabel:str = "energy"

        layout = QHBoxLayout()
        self.setLayout(layout)

        line_plot = LineCanvas(self)
        img_plot = ImgCanvas(self, use_roi=True, 
                             on_roi_change=self.on_roi_change)

        self.plots = [img_plot, line_plot]
        [layout.addWidget(w) for w in self.plots]

    def update_xy_data(self):
        if not hasattr(self.data_holder, "data"):
            [plot.clear_plot() for plot in self.plots]
            return

        y = getattr(self.data_holder.data, self._ylabel)
        x = getattr(self.data_holder.data, self._xlabel)
        [plot.plot_data(x, y) for plot in self.plots]
            

    def on_roi_change(self, x:np.ndarray|list[np.ndarray],
                      y:np.ndarray|list[np.ndarray]):
        
        self.plots[1].clear_plot()
        self.plots[1].plot_data(x, y)