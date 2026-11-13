# use edge analysis methods + have an align option.
from PySide6.QtWidgets import *
from python_analysis_ui.utils.plotting import Canvas1d
from python_analysis_ui.utils.__xas_toolbox import get_edge_symbol

from xas_toolbox.io.measurement_types import XasMeta
import numpy as np

class RefDataHelper:
    def __init__(self, xdata:np.ndarray, ydata:np.ndarray, meta:XasMeta):

        # add edge and atsym attrs!?

        self.xdata = xdata
        self.ydata = ydata
        self.meta = meta

        if self.xdata.ndim > 1:
            self.mode = "multi"
        else:
            if self.ydata.ndim > 1:
                self.mode = "stack"
            else:
                self.mode = "single"

    def guess_edge_values(self, symbol:str|None=None)->tuple[str|list[str],
                                                        str|list[str],
                                                        bool]:
        error = False
        if len(symbol) == 0 or symbol is None:
            out = get_edge_symbol(self.xdata, self.ydata)
            if self.mode == "single":
                symbols = out[0]
                edge = out[-1]
            else:
                symbols = list(set([o[0] for o in out]))
                edge = list(set(o[1] for o in out))
                if len(edge) == 1: edge = edge[0]
                if len(symbols) == 1:
                    symbols = symbols[0]
                else: error = True
        else:
            edge = get_edge_symbol(self.xdata, self.ydata, symbol)
            symbols = symbol

        if not isinstance(edge, str): error = True

        self.meta.ref_edge = edge
        self.meta.ref_symbol = symbols

        return error


class RefAnalysisWidget(QWidget):
    def __init__(self, data_holder, parent=None):
        super().__init__()
        self.setGeometry(500, 100, 600, 600)

        self.setWindowTitle("Reference Data Analysis")

        # do i want some state to hold the analysis outcomes from this?
        # it would need: if data stack/multi/single, detected e0, e0_idx and e_no values, delta e0 values.
        self.data_help = RefDataHelper(data_holder.data.auxData.energy,
                                       data_holder.data.refData.murefer,
                                       data_holder.data.meta)

        layout = QVBoxLayout()
        self.setMaximumWidth(1000)
        self.setMinimumWidth(500)
        title = QLabel("Reference Data Diagnostics")
        layout.addWidget(title)
        self.setLayout(layout)

        plot_layout = QHBoxLayout()
        self.plot = Canvas1d()
        self.plot_xy_data()
        plot_layout.addWidget(self.plot)
        plot_layout.addSpacing(20)
        
        tmp_layout = QHBoxLayout()
        label = QLabel("Set Absorbing Atom: ")
        label.setMaximumWidth(150)
        self.absorber_label = QLabel("")
        self.absorber_field = QTextEdit()
        self.absorber_field.setMaximumWidth(50)
        self.absorber_field.setMaximumHeight(50)
        self.meta_button = QPushButton("Set")
        self.meta_button.clicked.connect(self.get_meta_diagnostics)
        self.meta_button.setMaximumWidth(100)

        tmp2_layout = QHBoxLayout()
        [tmp2_layout.addWidget(w) for w in [self.absorber_label, self.absorber_field]]

        tmp_layout.addWidget(label)
        tmp_layout.addLayout(tmp2_layout)
        tmp_layout.addSpacing(40)
        tmp_layout.addWidget(self.meta_button)

        layout.addLayout(tmp_layout)
        
        tmp_layout = QHBoxLayout()
        label = QLabel("Detected Edge: ")
        label.setMaximumWidth(150)
        self.edge_label = QLabel("")
        self.edge_label.setMaximumWidth(150)
        [tmp_layout.addWidget(w) for w in [label, self.edge_label]]
        layout.addLayout(tmp_layout)

        layout.addLayout(plot_layout)

    def get_diagnostics(self):
        pass

    def get_meta_diagnostics(self):
        atsym = self.absorber_field.toPlainText()

        error = self.data_help.guess_edge_values(atsym)
        atsyms = self.data_help.meta.ref_symbol
        edge = self.data_help.meta.ref_edge
        # change this to use the scanMeta values!
        if error is False:
            self.absorber_label.setText(f"<font color='black'>{atsyms}</font>")
            self.edge_label.setText(f"<font color='black'>{edge}</b></font>")

        else:
            label = [f"{a}, " for a in atsyms]
            self.absorber_label.setText(f"<font color='red'><b>WARNING:\
             MULTIPLE VALUES DETECTED:<br/>{label}</b></font>")
            label = [f"{e}, " for e in edge]
            self.edge_label.setText(f"<font color='red'><b>WARNING:\
             MULTIPLE VALUES DETECTED:<br/>{label}</b></font>")

    def plot_xy_data(self):
        self.plot.ax.cla()

        if self.data_help.mode == "stack":
            self.plot.ax.plot(self.data_help.xdata, self.data_help.ydata.T)
        if self.data_help.mode == "single":
            self.plot.ax.plot(self.data_help.xdata, self.data_help.ydata)
        if self.data_help.mode == "multi":
            self.plot.ax.plot(self.data_help.xdata.T, self.data_help.ydata.T)

        self.plot.draw_idle()

    def plot_detected_edge(self):
        ...