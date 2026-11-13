# display the datasets available, as well as shapes.

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QTreeWidgetItem, QTreeWidget)
from python_analysis_ui.utils.data import DataHolder
from PySide6.QtCore import Qt

# to delete
class FullDatasetView(QWidget):
    def __init__(self, parent=None):
        super().__init__()

        self.data_holder = parent.data_holder
        
        layout = QVBoxLayout()
        self.data_tree = QTreeWidget(columnCount=1)
        self.data_tree.setHeaderLabel("Available Datasets")
        layout.addWidget(self.data_tree)

        self.display_data()
        self.setLayout(layout)

    def display_data(self):
        self.data_tree.clear()
        if hasattr(self.data_holder, "data"):

            available = self.data_holder.available_measurements

            # auxillary data
            item = QTreeWidgetItem(self.data_tree)
            item.setText(0, "auxillary")
            auxdata = self.data_holder.check_available_datasets("auxillary")
            if auxdata is not None:
                for value in auxdata:
                    item_tmp = QTreeWidgetItem(item)
                    item_tmp.setText(0, f"{value[0]} {value[-1]}")

            # transmission, fluorescence, reference data
            for mode in available:
                item = QTreeWidgetItem(self.data_tree)
                item.setText(0, mode[0])
 
                mu_shape = QTreeWidgetItem(item)
                mu_shape.setText(0, f"mu {mode[-1]}")
  
                available_dsets = self.data_holder.check_available_datasets(dset_name=mode[0])
                if available_dsets is not None:
                    for value in available_dsets:
                        if "mu" not in value[0]:
                            item_tmp = QTreeWidgetItem(item)
                            item_tmp.setText(0, f"{value[0]} {value[-1]}")
                            
  