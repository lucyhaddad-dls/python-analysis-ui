import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure


class MplCanvas(FigureCanvasQTAgg):
    """
    Matplotlib canvas using Qt5Agg backend
    """
    def __init__(self, parent=None):

        self.fig = Figure()

        self.ax = self.fig.add_subplot()
        super().__init__(self.fig)
