import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure


class Canvas1d(FigureCanvasQTAgg):
    """
    Matplotlib canvas using Qt5Agg backend
    """
    def __init__(self, parent=None, width=300, height=300):

        self.fig = Figure(figsize=(width, height))

        self.ax = self.fig.add_subplot()
        super().__init__(self.fig)
