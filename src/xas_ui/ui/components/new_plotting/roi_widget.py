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
        roiplot = RoiPlot(self, on_roi_change=self.on_roi_change)

        self.plots = [roiplot, lineplot]
        [layout.addWidget(w) for w in self.plots]

    def plot_data(self, data:PlotController):
        for plot in self.plots:
            plot.plot_data(data)

    def clear_plot(self):
        for plot in self.plots:
            plot.clear_plot()

    def on_roi_change(self, eclick, erelease):
        plot: RoiPlot = self.plots[0]
        x = plot.data.x; y = plot.data.y
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)
        if y1 == y2: y2 += 1

        if plot.data.xy_mode == "stack":
            x = x[x1:x2]
            y = y[y1:y2,x1:x2]
        if plot.data.xy_mode == "multi":
            x = [x[i][x1:x2] for i in range(y1, y2)]
            y = [y[i][x1:x2] for i in range(y1, y2)]

        data: PlotController = plot.data
        data.x = x; data.y = y
        plot: LinePlot = self.plots[1]
        plot.clear_plot()
        plot.plot_data(data)
