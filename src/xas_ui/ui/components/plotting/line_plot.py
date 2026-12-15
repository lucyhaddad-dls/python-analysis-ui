import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from .plot_controller import PlotController

class LinePlot(FigureCanvasQTAgg):
    def __init__(self, parent=None):
        fig = Figure()
        self.parent = parent
        self.ax = fig.add_subplot()
        super().__init__(fig)

    def plot_data(self, data:PlotController):
        if data._use_legend is False:
            self.plot_unlabelled_data(data)
        else:
            self.plot_labelled_data(data)

    def clear_plot(self):
        self.ax.clear()

    def plot_unlabelled_data(self, data:PlotController):
        self.clear_plot()
        if data.xy_mode == "single":
            self.ax.plot(data.x, data.y)
        if data.xy_mode == "multi":
            [self.ax.plot(data.x[i], data.y[i]) \
             for i in range(len(data.x))]
        if data.xy_mode == "stack":
            self.ax.plot(data.x, data.y.T)

        if data._use_labels is True:
            self.ax.set_xlabel(data.xlabel)
            self.ax.set_ylabel(data.ylabel)

        self.draw_idle()

    def plot_labelled_data(self, data:PlotController):
        self.clear_plot()
        if data.xy_mode == "single":
            self.ax.plot(data.x, data.y, label=data.line_labels)

        if data.xy_mode == "stack":
            for i in range(data.y.shape[0]):
                self.ax.plot(data.x, data.y[i,:],
                             label=data.line_labels[i])
        if data.xy_mode == "multi":
            for i in range(len(data.x)):
                self.ax.plot(data.x[i], data.y[i], 
                             label = data.line_labels[i])

        self.ax.legend(fontsize="small")

        if data._use_labels is True:
            self.ax.set_xlabel(data.xlabel)
            self.ax.set_ylabel(data.ylabel)

        self.draw_idle()
    
