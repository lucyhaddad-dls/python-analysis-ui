from PySide6.QtWidgets import (QWidget, QHBoxLayout)
from .line_canvas import LineCanvas
from .image_plot import RoiCanvas

class RoiWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QHBoxLayout()
        self.setLayout(layout)

        line_plot = LineCanvas(self)
        img_plot = RoiCanvas(self, on_roi_change=self.on_roi_change)

        self.plots = [img_plot, line_plot]
        [layout.addWidget(w) for w in self.plots]

    def plot_data(self, xdata, ydata, xy_mode=None, labels=None):
        self._xymode = xy_mode
        [plot.plot_data(xdata, ydata, xy_mode) for plot in self.plots]
        print("plot updated")

    def on_roi_change(self, eclick, erelease):

        x = self.plots[0].x; y = self.plots[0].y
        
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)

        if y1 == y2:
            y2 += 1

        if self._xymode  == "stack":
            x = x[x1:x2]
            y = y[y1:y2, x1:x2]
            
        else:
            x = [x[i][x1:x2] for i in range(y1, y2)]
            y = [y[i][x1:x2] for i in range(y1, y2)]
        
        self.plots[1].clear_plot()
        self.plots[1].plot_data(x, y, self._xymode)

    def clear_plot(self):
        [plot.clear_plot() for plot in self.plots]