from PySide6.QtWidgets import (QWidget, QHBoxLayout)
from .line_plot import LinePlot
from .roi_plot import RoiPlot
from .plot_controller import PlotController

class RoiWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent

        layout = QHBoxLayout()
        self.setLayout(layout)

        lineplot = LinePlot(self)
        roiplot = RoiPlot(on_region_change=self.on_roi_change, parent=self)

        self.plots = [roiplot, lineplot]
        [layout.addWidget(w) for w in self.plots]

    def plot_data(self, data:PlotController):
        for plot in self.plots:
            plot.plot_data(data)

    def clear_plot(self):
        for plot in self.plots:
            plot.clear_plot()

    def on_roi_change(self, eclick, erelease):

        x = self.plots[0].data.x; y = self.plots[0].data.y
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)

        if y1 == y2: y2 += 1

        if self.plots[0].data.xy_mode == "stack":
            x = x[x1:x2]
            y = y[y1:y2,x1:x2]
        if self.plots[0].data.xy_mode == "multi":
           
            x = [x[i][x1:x2] for i in range(y1, y2)]
            y = [y[i][x1:x2] for i in range(y1, y2)]


        data: PlotController = self.plots[0].data
        data = PlotController(x, y, self.plots[0].data.line_labels,
                              self.plots[0].data.xlabel, self.plots[0].data.ylabel)

        self.plots[1].clear_plot()
        self.plots[1].plot_data(data)
  