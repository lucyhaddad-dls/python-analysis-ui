# once prinicipal measurement mode selected move
# the principal data (mu) + aux data to this.
# this is the dataset that analysis should be done on.
from typing import Literal
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                               QListWidget)

class PreprocessDataViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.data_holder = parent.data_holder
        layout = QVBoxLayout()
        title = QLabel("Principal XY Data")
        self.subtitle = QLabel(f"Mode = {self.data_holder.mode}")
        layout.addWidget(title)
        layout.addWidget(self.subtitle)

        # mode to Hlayout?
        hlayout = QHBoxLayout()
        auxlabel = QLabel("Aux. Data")
        vlayout = QVBoxLayout()
        self.aux_list_view = QListWidget()
        [vlayout.addWidget(w) for w in [auxlabel, self.aux_list_view]]
        hlayout.addLayout(vlayout)

        vlayout = QVBoxLayout()
        princplabel = QLabel("Primary Data")
        self.princp_list_view = QListWidget()
        [vlayout.addWidget(w) for w in [princplabel, self.princp_list_view]]
        hlayout.addLayout(vlayout)

        layout.addLayout(hlayout)

        self.setLayout(layout)

    def update_view(self):
        self.data_holder = self.parent.data_holder
        self.subtitle.setText(f"Mode = {self.data_holder.mode}")
        self.aux_list_view.clear(); self.princp_list_view.clear()

        auxdata = self.data_holder.check_available_datasets("auxillary")
        if auxdata is not None:
            self.aux_list_view.addItems([f"{aux[0]} {aux[1]}" for
                                          aux in auxdata])
            # setCheckState for plotting?

        princp_data = self.data_holder.check_available_datasets(self.data_holder.mode)
        if princp_data is not None:
            self.princp_list_view.addItems([f"{p[0]} {p[-1]}" for 
                                            p in princp_data])
            # setCheckState for plotting?