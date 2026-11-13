# use edge analysis methods + have an align option.
from PySide6.QtWidgets import *
from python_analysis_ui.utils.plotting import Canvas1d
from python_analysis_ui.utils.__xas_toolbox import edge_from_symbol_wrapper

class RefAnalysisWidget(QWidget):
    def __init__(self, data_holder, parent=None):
        super().__init__()
        self.setGeometry(500, 100, 600, 600)

        self.refdata = data_holder.data.refData
        self.auxdata = data_holder.data.auxData

        layout = QVBoxLayout()
        self.setMaximumWidth(1000)
        self.setMinimumWidth(500)
        title = QLabel("Reference Data Diagnostics")
        layout.addWidget(title)
        self.setLayout(layout)

        tmp_layout = QHBoxLayout()
        self.plot = Canvas1d()
        tmp_layout.addWidget(self.plot)
        tmp_layout.addSpacing(20)
        layout.addLayout(tmp_layout)

        # display info:
        tmp_layout = QHBoxLayout()
        label = QLabel("Set Absorbing Atom: ")
        label.setMaximumWidth(150)
        self.absorber_field = QTextEdit()
        self.absorber_field.setMaximumWidth(50)
        self.absorber_field.setMaximumHeight(50)
        self.meta_button = QPushButton("Set")
        self.meta_button.setDisabled(True)
        self.absorber_field.textChanged.connect(self.check_atsym)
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

    def get_diagnostics(self):
        pass

    def check_atsym(self):
        val = self.absorber_field.toPlainText()
        if len(val) == 0 or len(val) > 2:
            self.meta_button.setDisabled(True)
        else:
            self.meta_button.setDisabled(False)

    def get_meta_diagnostics(self):
        atsym = self.absorber_field.toPlainText()
        edge = edge_from_symbol_wrapper(self.auxdata.energy, self.refdata.murefer, atsym)
        
        if isinstance(edge, str):
            self.edge_label.setText(f"<font color='black'>{edge}</b></font>")
        else:
            label = [f"{e}, " for e in edge]
            # if edge is a list get some red text and warn!
            self.edge_label.setText(f"<font color='red'><b>WARNING: MULTIPLE VALUES DETECTED:<br/>{label}</b></font>")
            self.edge_label.setTextFormat()