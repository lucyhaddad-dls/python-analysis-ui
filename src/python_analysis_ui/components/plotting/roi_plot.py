
from PySide6.QtWidgets import (QWidget, QHBoxLayout)
from python_analysis_ui.utils.data import DataHolder
from .line_plot import LineCanvas
from .image_plot import RoiCanvas

class RoiWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        self._ylabel:str = "mu"
        self._xlabel:str = "energy"

        layout = QHBoxLayout()
        self.setLayout(layout)

        line_plot = LineCanvas(self)
        img_plot = RoiCanvas(self, on_roi_change=self.on_roi_change)

        self.plots = [img_plot, line_plot]
        [layout.addWidget(w) for w in self.plots]

    def plot_data(self, xdata, ydata, xlabel, ylabel):
        [plot.plot_data(xdata, ydata, xlabel, ylabel) for plot in self.plots]


    def on_roi_change(self, eclick, erelease):
        mode = self.plots[0].mode
        x = self.plots[0].x; y = self.plots[0].y
        
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)

        if y1 == y2:
            y2 += 1

        if mode == "stack":
            x = x[x1:x2]
            y = y[y1:y2, x1:x2]
            
        else:
            x = [x[i][x1:x2] for i in range(y1, y2)]
            y = [y[i][x1:x2] for i in range(y1, y2)]
        
        self.plots[1].clear_plot()
        self.plots[1].plot_data(x, y)

class RoiPlot(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.data_holder = data_holder

        self._ylabel:str = "mu"
        self._xlabel:str = "energy"

        layout = QHBoxLayout()
        self.setLayout(layout)

        line_plot = LineCanvas(self)
        img_plot = RoiCanvas(self, on_roi_change=self.on_roi_change)

        self.plots = [img_plot, line_plot]
        [layout.addWidget(w) for w in self.plots]

    def update_xy_data(self):
        if not hasattr(self.data_holder, "data"):
            [plot.clear_plot() for plot in self.plots]
            return

        y = getattr(self.data_holder.data, self._ylabel)
        x = getattr(self.data_holder.data, self._xlabel)
        [plot.plot_data(x, y) for plot in self.plots]
            

    def on_roi_change(self, eclick, erelease):
        mode = self.plots[0].mode
        x = self.plots[0].x; y = self.plots[0].y
        
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)

        if y1 == y2:
            y2 += 1

        if mode == "stack":
            x = x[x1:x2]
            y = y[y1:y2, x1:x2]
            
        else:
            x = [x[i][x1:x2] for i in range(y1, y2)]
            y = [y[i][x1:x2] for i in range(y1, y2)]
        
        self.plots[1].clear_plot()
        self.plots[1].plot_data(x, y)