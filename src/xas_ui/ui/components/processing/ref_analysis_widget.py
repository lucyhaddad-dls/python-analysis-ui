# e0 viewer !
# need: xdata, ydata, metadata, (XYData ?)
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout,
                               QPushButton, QLabel, QLineEdit, QDialog,
                               QDialogButtonBox)

import numpy as np
from xas_ui.model.data_utils import guess_edge_meta, get_e0_shifts
from xas_ui.model.signal_utils import WorkerSignals
from xas_ui.ui.plotting.reference_data_plot import ReferenceDataPlot
from xas_ui.model.__xas_toolbox import shift_to_iref
from xas_ui.model.model import ExpData, ProcessingResult
from xas_ui.ui.components.save_data_dialog import SaveDataDialog

class RefAnalysisWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.setGeometry(500, 100, 600, 600)
        self.setWindowTitle("Reference Dataset Analysis")

        self.signals = WorkerSignals()

        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel("<h2>Reference Dataset Analysis</h2>"))
        self.setMaximumWidth(1000); self.setMinimumWidth(500)

        self.ref_symbol = None
        self.ref_edge = None

        tmp_layout = QHBoxLayout()
        label = QLabel("Set Absorbing Atom: ")
        label.setMaximumWidth(150)
        self.absorber_label = QLabel("")
        self.absorber_field = QLineEdit()
        self.absorber_field.setMaximumWidth(50)
        self.absorber_field.setMaximumHeight(50)
        self.meta_button = QPushButton("Set")
        self.meta_button.clicked.connect(self.get_scan_meta)
        self.meta_button.setMaximumWidth(100)

        tmp2_layout = QHBoxLayout()
        [tmp2_layout.addWidget(w) for w in [self.absorber_label, 
                                            self.absorber_field]]
        tmp_layout.addWidget(label)
        tmp_layout.addLayout(tmp2_layout)
        tmp_layout.addSpacing(40)
        tmp_layout.addWidget(self.meta_button)
        layout.addLayout(tmp_layout)

        tmp_layout = QHBoxLayout()
        label = QLabel("<h4>Detected Edge: </h4>")
        label.setMaximumWidth(150)
        self.edge_label = QLabel("")
        self.edge_label.setMaximumWidth(250)
        [tmp_layout.addWidget(w) for w in [label, self.edge_label]]
        layout.addLayout(tmp_layout)

        plot_layout = QHBoxLayout()
        layout.addLayout(plot_layout)
        plot_layout.addSpacing(20)
        self.plot = ReferenceDataPlot(self)
        plot_layout.addWidget(self.plot)
        plot_layout.addSpacing(20)

        tmp_layout = QVBoxLayout()
        self.edge_info_label = QLabel("<h4>Edge Info: </h4>")
        tmp_layout.addWidget(self.edge_info_label)

        button_layout = QHBoxLayout()
        self.shift_button = QPushButton("Apply E0 shift?")
        close_button = QPushButton("Close Window")
        close_button.clicked.connect(self.close)
        self.shift_button.setDisabled(True)

        self.save_button = QPushButton("Save Shifted Data?")
        self.save_button.setDisabled(True)
        self.save_button.clicked.connect(self.on_save_data)
        [button_layout.addWidget(w) for w in [self.shift_button, 
                                              self.save_button,
                                              close_button]]
        self.shift_button.clicked.connect(self.on_shift_data)
        layout.addLayout(button_layout)

    def update_data(self, data:ExpData):

        self.xas_data = data.data

        self.xdata = data.xdata
        self.ydata = data.ydata
        self.xy_mode = data.xy_mode

        if self.xy_mode == "single":
            self.Eshifts = 0
        if self.xy_mode == "multi":
            self.Eshifts = np.zeros(len(self.xdata))
        if self.xy_mode == "stack":
            self.Eshifts = np.zeros(self.ydata.shape[0])

        self.plot.plot_data(self.xdata, self.ydata,
                            self.xy_mode)

        self._Eshifts = None

    def on_shift_data(self):
        self.xdata = shift_to_iref(self.xdata, self.Eshifts)
        self.save_button.setDisabled(False)

        # this _Eshifts value is independent of the plotting one.
        # so don't delete pls!
        if self._Eshifts is None:
            self._Eshifts = self.Eshifts

        self.plot.plot_data(self.xdata, self.ydata, self.xy_mode)
        self.update_e0_info()
        

    def on_save_data(self):
        self.dialog = SaveDataDialog()
        self.dialog.show()
        self.dialog.signals.result.connect(self.write_processed_data)
            
    def write_processed_data(self, save_params:dict[str, str|bool]):

        self.res: ProcessingResult = {
            "data": {"xdata":self.xdata, "ydata":self.ydata},
            "info": {"name":"shift data", 
                     "parameters": {"Eshift":self._Eshifts}},
            "meta": {"ref_edge": self.ref_edge,
                     "ref_symbol": self.ref_symbol},
            "name": save_params["name"],
            }
        self.signals.finished.emit()
        
        self.close()

    def get_scan_meta(self):
        atsym = self.absorber_field.text()
        edge, atsyms, error = guess_edge_meta(self.xdata,
                                              self.ydata,
                                              atsym)
        self.ref_edge = edge
        self.ref_symbol = atsyms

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

   
        self.update_e0_info()
        
    def update_e0_info(self):
        self.shift_button.setDisabled(False)
        e0_pred, e0_calc = get_e0_shifts(self.xdata,
                                         self.ydata,
                                         self.ref_symbol,
                                         self.xy_mode)
        
        if isinstance(e0_pred, list) and isinstance(e0_calc, list):
            _e0_pred = [f"{e}, " for e in e0_pred]; _e0_calc = [f"{e}, " for e in e0_calc]
            self.edge_info_label.setText(f"Edge info:<br/>pred: {_e0_pred}<br/>calc:{_e0_calc}")
        else:
            self.edge_info_label.setText(f"Edge info:<br/>pred: {e0_pred}<br/>calc:{e0_calc}")

        if self.xy_mode == "single":
            self.Eshifts = e0_pred - e0_calc
        else:
            self.Eshifts = np.array(e0_pred) - np.array(e0_calc)


        if isinstance(self.Eshifts, float):
            if self.Eshifts == 0:
                self.shift_button.setDisabled(True)
        else:
            if len(list(set(self.Eshifts))) == 1 and self.Eshifts[0] == 0:
                self.shift_button.setDisabled(True)
            
        self.plot.plot_e0_data(self.xdata, self.ydata, self.xy_mode,
                               e0_pred, e0_calc, self.Eshifts)