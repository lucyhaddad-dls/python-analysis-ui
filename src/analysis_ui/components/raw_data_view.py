
from typing import Literal
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QListWidget)
from xas_toolbox.io import XasMeasurement
from analysis_ui.utils.data_model import check_available_datasets

class RawDataView(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        layout = QVBoxLayout(); self.setLayout(layout)
        self.mode_text = QLabel("Mode = None")
        layout.addWidget(self.mode_text)

        hlayout = QHBoxLayout(); layout.addLayout(hlayout)
        vlayout = QVBoxLayout()
        vlayout.addWidget(QLabel("Aux. Data"))
        self.aux_list_view = QListWidget()
        vlayout.addWidget(self.aux_list_view)
        hlayout.addLayout(vlayout)

        vlayout = QVBoxLayout()
        vlayout.addWidget(QLabel("Primary Data"))
        self.princ_list_view = QListWidget()
        vlayout.addWidget(self.princ_list_view)
        vlayout.addWidget(self.princ_list_view)
        hlayout.addLayout(vlayout)
        

    def update_view(self, data:XasMeasurement):
        self.mode_text.setText(f"Mode = {data.mode}")
        self.aux_list_view.clear(); self.princ_list_view.clear()

        auxdata = check_available_datasets(data, "auxillary")
        if auxdata is not None:
            self.aux_list_view.addItems([f"{aux[0]} {aux[1]}" for
                                          aux in auxdata])

        princp_data = check_available_datasets(data, data.mode)
        if princp_data is not None:
            self.princ_list_view.addItems([f"{p[0]} {p[-1]}" for 
                                            p in princp_data])