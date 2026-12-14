import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from .plot_controller import PlotController

class LinePlot(FigureCanvasQTAgg):
    def __init__(self, plot_data:PlotController, parent=None):
        fig = Figure()
        self.parent = parent
        self.ax = fig.add_subplot()
        super().__init__(fig)

        if plot_data._use_legend is False:
            self.plot_labelled_data(self)
        else:
            self.plot_labelled_data(self)

    def clear_plot(self):
        self.ax.clear()

    def plot_unlabelled_data(self, plot_data:PlotController):
        self.clear_plot()
        if plot_data.xy_mode == "single":
            self.ax.plot(plot_data.x, plot_data.y)
        if plot_data.xy_mode == "multi":
            [self.ax.plot(plot_data.x[i], plot_data.y[i]) \
             for i in range(len(plot_data.x))]
        if plot_data.xy_mode == "stack":
            self.ax.plot(plot_data.x, plot_data.y.T)

        if plot_data._use_labels is True:
            self.ax.set_xlabel(plot_data.xlabel)
            self.ax.set_ylabel(plot_data.ylabel)

        self.draw_idle()

    def plot_labelled_data(self, plot_data:PlotController):
        self.clear_plot()
        if plot_data.xy_mode == "single":
            self.ax.plot(plot_data.x, plot_data.y, label=plot_data.line_labels)

        if plot_data.xy_mode == "stack":
            for i in range(plot_data.y.shape[0]):
                self.ax.plot(plot_data.x, plot_data.y[i,:],
                             label=plot_data.line_labels[i])
        if plot_data.xy_mode == "multi":
            for i in range(len(plot_data.x)):
                self.ax.plot(plot_data.x[i], plot_data.y[i], 
                             label = plot_data.line_labels[i])

        self.ax.legend(fontsize="small")

        if plot_data._use_labels is True:
            self.ax.set_xlabel(plot_data.xlabel)
            self.ax.set_ylabel(plot_data.ylabel)

        self.draw_idle()
    
