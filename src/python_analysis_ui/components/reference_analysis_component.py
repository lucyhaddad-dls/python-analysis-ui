# use edge analysis methods + have an align option.
from PySide6.QtWidgets import *
from python_analysis_ui.utils.plotting import Canvas1d
from python_analysis_ui.utils.__xas_toolbox import get_edge_symbol

class RefAnalysisWidget(QWidget):
    def __init__(self, data_holder, parent=None):
        super().__init__()
        self.setGeometry(500, 100, 600, 600)

        self.setWindowTitle("Reference Data Analysis")

        self.refdata = data_holder.data.refData
        self.auxdata = data_holder.data.auxData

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
        

        # display info:
        tmp_layout = QHBoxLayout()
        label = QLabel("Set Absorbing Atom: ")
        label.setMaximumWidth(150)
        self.absorber_field = QTextEdit()
        self.absorber_field.setMaximumWidth(50)
        self.absorber_field.setMaximumHeight(50)
        self.meta_button = QPushButton("Set")
        self.meta_button.clicked.connect(self.get_meta_diagnostics)
        self.meta_button.setMaximumWidth(100)
        [tmp_layout.addWidget(w) for w in [label, self.absorber_field, self.meta_button]]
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
        if len(atsym) == 0:
            out = get_edge_symbol(self.auxdata.energy, self.refdata.murefer)
            if isinstance(out, tuple):
                atsym = out[0]
                self.absorber_field.setText(atsym)
                edge = out[-1]
            else:
                atsyms = list(set([o[0] for o in out]))
                edge = list(set([e[1] for e in out]))
                if len(edge) == 1: edge = edge[0]
                if len(atsyms) == 1:
                    self.absorber_field.setText(f"<font color='black'>{atsyms[0]}</font>")
                else:
                    label = [f"{a}, " for a in atsyms]
                    self.absorber_field.setText(f"<font color='red'><b>WARNING: MULTIPLE VALUES DETECTED:<br/>{label}</b></font>")
        else:
            edge = get_edge_symbol(self.auxdata.energy, self.refdata.murefer, atsym)

        if isinstance(edge, str):
            self.edge_label.setText(f"<font color='black'>{edge}</b></font>")
        else:
            label = [f"{e}, " for e in edge]
            self.edge_label.setText(f"<font color='red'><b>WARNING: MULTIPLE VALUES DETECTED:<br/>{label}</b></font>")

    def plot_xy_data(self):
        self.plot.ax.cla()
        if self.auxdata.energy.ndim == 1 and self.refdata.murefer.ndim > 1:
                self.ax.plot(self.auxdata.energy, self.refdata.murefer.T)
        else:
            self.plot.ax.plot(self.auxdata.energy.T, self.refdata.murefer.T)
        self.plot.draw_idle()

    def plot_detected_edge(self):
        ...