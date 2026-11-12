from python_analysis_ui.utils.data import DataHolder
import pytest
from numpy import ndarray

class TestDataHolder:

    holder = DataHolder()

    def test_not_exists(self):
        with pytest.raises(FileNotFoundError):
            self.holder.read_data(paths="a path")
            self.holder.read_data(paths=["/data", "/my-data"])

    def test_single_file_reading(self):
        xdi_path = "/example_data/bmm_standards/As/As-K-ArsenicPentoxide.xdi"
        nxs_path = "/example_data/b18/692313_ZnO_crystal_2.nxs"

        self.holder.read_data(xdi_path)
        assert hasattr(self.holder, "data")
        assert hasattr(self.holder, "available_measurements")

        assert set([v[0] for v in self.holder.available_measurements]) == set(["transmission", "reference"])

        for val in self.holder.available_measurements:
            assert isinstance(val[-1][0], int)
            assert len(val[-1]) == 1

        self.holder.read_data(nxs_path)
        assert hasattr(self.holder, "data")
        assert hasattr(self.holder, "available_measurements")
        assert set([v[0] for v in self.holder.available_measurements]) == set(["transmission", "reference", "fluorescence"])

        for val in self.holder.available_measurements:
            assert isinstance(val[-1][0], int)
            assert len(val[-1]) == 1

    def test_single_file_shape(self):
        xdi_path = "/example_data/bmm_standards/As/As-K-ArsenicPentoxide.xdi"
        nxs_path = "/example_data/b18/692313_ZnO_crystal_2.nxs"
        
        self.holder.read_data(xdi_path)
        self.holder.check_xy_data()
        assert self.holder.status == "add"
  
        self.holder.read_data(nxs_path)
        assert self.holder.status == "add"

    def test_multi_file_reading_xdi(self):

        fnames = ['Bi-L1-Bi2Ce2Ti4O12.xdi', 'Bi-L1-BismuthFluoride.xdi', 
                'Bi-L1-BismuthMetal.xdi', 'Bi-L1-BismuthOxide.xdi', 
                'Bi-L3-Bi2Ce2Ti4O12.xdi', 'Bi-L3-BismuthFluoride.xdi', 
                'Bi-L3-BismuthMetal.xdi', 'Bi-L3-BismuthOxide.xdi']
        
        paths = [f"/example_data/bmm_standards/Bi/{f}" for f in fnames]
        self.holder.read_data(paths)
        assert hasattr(self.holder, "data")
        assert hasattr(self.holder, "available_measurements")
        assert set([v[0] for v in self.holder.available_measurements]) == set(["transmission", "reference"])
        for val in self.holder.available_measurements:
            assert val[0] in ["transmission", "reference"]
            assert isinstance(val[-1][0], int)
            assert isinstance(val[-1][-1], int)
            assert len(val[-1]) == 2

        self.holder.check_xy_data()

        assert self.holder.status == "stack"

    def test_multi_file_reading_nxs(self):
        fnames = ['692313_ZnO_crystal_2.nxs', '692314_ZnO_crystal_3.nxs', '692312_ZnO_crystal_1.nxs']
        paths = [f"/example_data/b18/{f}" for f in fnames]

        self.holder.read_data(paths)
        assert hasattr(self.holder, "data")
        assert hasattr(self.holder, "available_measurements")
        assert set([v[0] for v in self.holder.available_measurements]) == set(["transmission", "reference", "fluorescence"])
        for val in self.holder.available_measurements:
            assert isinstance(val[-1][0], int)
            assert isinstance(val[-1][-1], int)
            assert len(val[-1]) == 2

        self.holder.check_xy_data()
        assert self.holder.status == "stack"

    def test_stacking_data_nxs(self):
        fnames = ['692313_ZnO_crystal_2.nxs', '692314_ZnO_crystal_3.nxs', '692312_ZnO_crystal_1.nxs']
        paths = [f"/example_data/b18/{f}" for f in fnames]
        self.holder.read_data(paths)

        self.holder.check_xy_data()
        assert self.holder.status == "stack"

        self.holder.align_and_stack()
        assert self.holder.status == "ready"
        assert self.holder.data.energy.ndim == 1
        assert self.holder.data.mu.ndim > 1
        assert isinstance(self.holder.data.mu, ndarray)
        assert isinstance(self.holder.data.energy, ndarray)

    def test_stacking_data_xdi(self):
        fnames = ["Eu-L1-Eu2Ti2O7.xdi", "Eu-L1-Eu2TiO5.xdi", "Eu-L1-EuTiO3.xdi"]
        paths = [f"/example_data/bmm_standards/Eu/{f}" for f in fnames]
        self.holder.read_data(paths)

        self.holder.check_xy_data()
        assert self.holder.status == "stack"

        self.holder.align_and_stack()
        assert self.holder.status == "ready"
        assert self.holder.data.energy.ndim == 1
        assert self.holder.data.mu.ndim > 1
        assert isinstance(self.holder.data.mu, ndarray)
        assert isinstance(self.holder.data.energy, ndarray)