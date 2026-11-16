# use edge analysis methods + have an align option.
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                               QLineEdit, QDialog, QDialogButtonBox)
from python_analysis_ui.utils.plotting import MplCanvas
from python_analysis_ui.utils.__xas_toolbox import compare_e0s
from python_analysis_ui.utils.data import DataHolder, get_xy_mode, guess_edge_meta
import numpy as np

class ShiftDialog(QDialog):
    def __init__(self, shifts:float|list[float]):
        super().__init__()
        self.setWindowTitle("Shift Data")
        button = ( QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel )
        button_box = QDialogButtonBox(button)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        if isinstance(shifts, float):
            tmp = round(shifts, 5)
        else:
            tmp = [round(s, 5) for s in shifts]
            tmp = [f"{str(s)}, " for s in tmp]

        # layout.addWidget(QLabel(f"Shift Data by Calculated Values? ({tmp} eV)"))
        layout.addWidget(QLabel(f"Shift Data by Calculated Values?"))
        layout.addWidget(button_box)
        self.setLayout(layout)
    

class RefAnalysisWidget(QWidget):
    def __init__(self, data_holder:DataHolder, parent=None):
        super().__init__()
        self.setGeometry(500, 100, 600, 600)
        self.parent = parent
        self.data_holder = data_holder
        self.xdata = self.data_holder.data.energy
        self.ydata = self.data_holder.data.refData.murefer
        self.mode = get_xy_mode(self.xdata, self.ydata)

        if self.mode == "single":
            self.Eshifts = 0
        if self.mode == "multi":
            self.Eshifts = np.zeros(len(self.xdata))
        if self.mode == "stack": # disable the energy shift option.?
            self.Eshifts = np.zeros(self.ydata.shape[0])

        self.setWindowTitle("Reference Data Analysis")

        layout = QVBoxLayout()
        self.setMaximumWidth(1000)
        self.setMinimumWidth(500)
        title = QLabel("Reference Data Diagnostics")
        layout.addWidget(title)
        self.setLayout(layout)

        plot_layout = QHBoxLayout()
        self.plot = MplCanvas()
        self.del_e0_plot = MplCanvas()
        self.plot_xy_data()
        plot_layout.addSpacing(20)

        tmp_layout = QVBoxLayout()
        tmp_layout.addSpacing(20)
        [tmp_layout.addWidget(w) for w in [self.plot, self.del_e0_plot]]
        tmp_layout.addSpacing(20)
        plot_layout.addLayout(tmp_layout)
        plot_layout.addSpacing(20)
        
        tmp_layout = QHBoxLayout()
        label = QLabel("Set Absorbing Atom: ")
        label.setMaximumWidth(150)
        self.absorber_label = QLabel("")
        self.absorber_field = QLineEdit()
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


        tmp_layout = QVBoxLayout()
        self.edge_info_tmp = QLabel("Edge info: ")
        tmp_layout.addWidget(self.edge_info_tmp)

        button_layout = QHBoxLayout()
        self.shift_button = QPushButton("Apply delE0 shift?")
        close_button = QPushButton("Close")
        self.shift_button.setDisabled(True)
        [button_layout.addWidget(w) for w in [self.shift_button, close_button]]
        self.shift_button.clicked.connect(self.on_shift_data)
        close_button.clicked.connect(self.close)

        tmp_layout.addLayout(button_layout)
        layout.addLayout(tmp_layout)


    def get_meta_diagnostics(self):
        atsym = self.absorber_field.text()

        edge, atsyms, error = guess_edge_meta(self.xdata, self.ydata,
                                                               atsym)
        self.data_holder.data.meta.ref_edge = edge
        self.data_holder.data.meta.ref_symbol = atsyms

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
            
        self.get_e0_shifts()
        self.shift_button.setDisabled(False)

    def plot_xy_data(self):
        self.plot.ax.cla()
        if self.mode == "stack":
            self.plot.ax.plot(self.xdata, self.ydata.T)
        if self.mode == "single":
            self.plot.ax.plot(self.xdata, self.ydata)
        if self.mode == "multi":
            self.plot.ax.plot(self.xdata.T, self.ydata.T)

        self.plot.draw_idle()

    def plot_e0_data(self, e0_calc:list|float, e0_pred:list|float):
        self.del_e0_plot.ax.cla()

        if self.mode == "single":
            _idxe = np.where(self.xdata >= e0_calc)[0][0]
            self.plot.ax.plot(self.xdata[_idxe], self.ydata[_idxe], "rx",
                              label = r"$e0_{calc}$")
            _idxp = np.where(self.xdata >= e0_pred)[0][0]
            self.plot.ax.plot(self.xdata[_idxp], self.ydata[_idxp], "bx",
                              label=r"$e0_{pred}$")

            minE = np.min([e0_calc, e0_pred])
            maxE = np.max([e0_calc, e0_pred])
            lo = np.where(self.xdata >= minE - 100)[0][0]
            hi = np.where(self.xdata >= maxE + 100)[0][0]
            self.del_e0_plot.ax.plot(self.xdata[lo:hi], self.ydata[lo:hi])
            self.del_e0_plot.ax.plot(self.xdata[_idxe], self.ydata[_idxe], "rx",
                                          label = r"$e0_{calc}$")
            self.del_e0_plot.ax.plot(self.xdata[_idxp], self.ydata[_idxp], "bx",
                                          label=r"$e0_{pred}$")
            self.del_e0_plot.ax.annotate(f"$\Delta E_0 = {round(self.Eshifts, 5)} eV$",
                                         xytext=(np.mean(self.xdata[lo:hi]), np.mean(self.ydata[lo:hi])), 
                                         xy = (np.mean(self.xdata[lo:hi]), np.mean(self.ydata[lo:hi])))
                
        if self.mode == "stack":
            _idxe = np.where(self.xdata >= e0_calc)[0][0]
            _idxp = np.where(self.xdata >= e0_pred)[0][0]
            self.plot.ax.plot(self.xdata[_idxe], self.ydata[:,_idxe].T, "rx",
                                          label = r"$e0_{calc}$")
            self.plot.ax.plot(self.xdata[_idxp], self.ydata[:,_idxp].T, "bx",
                                          label=r"$e0_{pred}$")

            self.del_e0_plot.ax.cla()
            self.del_e0_plot.ax.set_title(r"$\Delta E_0$")
            self.del_e0_plot.ax.plot(self.Eshifts, "o-")
            self.del_e0_plot.ax.set_xlabel("Scan Index")
            self.del_e0_plot.ax.set_ylabel(r"$E0_{pred} - E0_{calc} (eV)")
         
        if self.mode == "multi":
            for i in range(len(e0_calc)):
                _idxe = np.where(self.xdata[i,:] >= e0_calc[i])[0][0]
                _idxp = np.where(self.xdata[i,:] >= e0_pred[i])[0][0]
                self.plot.ax.plot(self.xdata[i,_idxe], self.ydata[i, _idxe], "rx", 
                                  label=r"$e0_{calc}$")
                self.plot.ax.plot(self.xdata[i,_idxp], self.ydata[i, _idxp], "bx",
                                  label=r"$e0_{pred}$")
                self.del_e0_plot.ax.set_title(r"$\Delta E_0$")
                self.del_e0_plot.ax.plot(self.Eshifts, "o-")
                self.del_e0_plot.ax.set_xlabel("Scan Index")
                self.del_e0_plot.ax.set_ylabel(r"$E0_{pred} - E0_{calc} (eV)$")
                
        self.plot.ax.legend()
        self.del_e0_plot.draw_idle()
        self.plot.draw_idle()

    def get_e0_shifts(self):
        meta = self.data_holder.data.meta
        if self.mode != "multi":
            e0_pred, e0_calc = compare_e0s(self.xdata, self.ydata, meta.ref_symbol)
        else:
            e0_pred, e0_calc = [], []
            for i in range(self.xdata.shape[0]):
                e0p, e0c = compare_e0s(self.xdata[i,:], self.ydata[i,:], meta.ref_symbol)
                e0_calc.append(e0c); e0_pred.append(e0p)
        if isinstance(e0_pred, list) and isinstance(e0_calc, list):
            _e0_pred = [f"{e}, " for e in e0_pred]; _e0_calc = [f"{e}, " for e in e0_calc]
            self.edge_info_tmp.setText(f"Edge info:<br/>pred: {_e0_pred}<br/>calc:{_e0_calc}")
        else:
            self.edge_info_tmp.setText(f"Edge info:<br/>pred: {e0_pred}<br/>calc:{e0_calc}")
        # get delE values.#
        if self.mode == "single":
            self.Eshifts = e0_pred - e0_calc
        if self.mode == "multi" or self.mode == "stack":
            self.Eshifts = np.array(e0_pred) - np.array(e0_calc)

        self.data_holder.data.meta.energy_shift = self.Eshifts

        self.plot_e0_data(e0_calc, e0_pred)

    def on_shift_data(self):
        dialog = ShiftDialog(shifts = self.Eshifts)
        if dialog.exec():
            self.data_holder.shift_to_reference(self.Eshifts)
            self.xdata = self.data_holder.data.energy
            # change multi -> stack and choose one energy axis.
        
            self.del_e0_plot.ax.cla()
            self.plot_xy_data()
            self.get_e0_shifts()
            self.parent.update_view()