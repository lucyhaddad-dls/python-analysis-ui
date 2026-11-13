# obj for storing info on the stack.
from xas_toolbox.io import XasMeasurement, read_data
from .__xas_toolbox import align_stack
from typing import Literal
from pathlib import Path
import logging

log = logging.getLogger(__name__)

class DataHolder:
    """
    Class for reading XAS data.

    example:
    ```
    paths = [f"/example_data/bmm_standards/As/{s}" for s in ["As-K-ArsenicPentoxide.xdi", "As-K-ArsenoBetaine.xdi"]]
    test = DataHolder(paths[0]) # set data
    test.read_data(paths) # mutate data
    ```
    """
    def __init__(self):

        self.status: Literal["ready", "stack", "add"]
        self._filemode: Literal["single","multi"]
        self.data: XasMeasurement
        self._paths: str | list[str]
        self.available_measurements: list[tuple[Literal["transmission", "fluorescence", "reference"], int]]

        self._mode: Literal["transmission", "fluorescence", "reference"]|None = None

    @property
    def paths(self):
        return self._paths

    @paths.setter
    def paths(self, paths:str|list[str]):
        """
        Trigger file reading to be done every time paths are changed.
        """
        valid_paths = self.check_paths(paths)
        if self._filemode == "single":
            self.read_single_file(valid_paths)
        else:
            self.read_multi_file(valid_paths)

        self._paths = valid_paths

    @property
    def mode(self):
        return self._mode

    @mode.setter
    def mode(self, value:Literal["transmission", "fluorescence", "reference"]):
        available = [a[0] for a in self.available_measurements]
        if value in available:
            self._mode = value
            if value != "reference":
                self.data.mode = self._mode
            else: self.data.mu = self.data.refData.murefer
        else:
            raise AttributeError(f"Mode not available (choose from {available})")

    def read_data(self, paths:str|list[str]):
        self.paths = paths

    def check_paths(self, paths:str|list[str]):
        """
        Set `self._paths` based on if the inut path(s) exist.<br/>
        `self._filemode` is then set based on the final length of `self._paths`.
        """
        if isinstance(paths, str):
            if Path(paths).is_file():
                valid_paths = paths
                self._filemode = "single"
            else:
                raise FileNotFoundError("Selected path unable to be read.")
        else:
            valid_paths = []
            for path in paths:
                if Path(path).is_file():
                    valid_paths.append(path)
                else: log.warning(f"{path} unable to be read.")

                if len(valid_paths) == 1: self._filemode = "single"
                if len(valid_paths) > 1: self._filemode = "multi"

        if len(valid_paths) == 0:
            raise FileNotFoundError("Selected paths all unable to be read.")
        
        return valid_paths

    def read_single_file(self, path:str):
        """
        Check if filemode=single if more data needs to be read in.
        """
        try:
            data = read_data(path)
        except:
            raise NotImplementedError("File not able to be read.")
        
        self.check_available_mode(data=data)
        self.data = data
      
    def read_multi_file(self, paths:list[str]):
        """
        Check available modes for filemode=multi and set `self.data`.
        """
        try:
            data = read_data(paths)
        except:
            raise NotImplementedError("Files not able to be read.")
        
        self.check_available_mode(data=data)
        self.data = data

    def check_available_mode(self, data:XasMeasurement):
        """
        Check available sub-datasets in `XasMeasurement` object.<br/>
        These are a list of max: ["transmission", "fluorescence", "reference"].<br/>
        """
        available = []

        # check for each dataset:
        if data.auxData.energy is None:
            raise ValueError("Energy value is empty.")

        if data.transData.mutrans is not None:
            available.append(("transmission", data.transData.mutrans.shape))
        if data.fluorData.mufluor is not None:
            available.append(("fluorescence", data.fluorData.mufluor.shape))
        if data.refData.murefer is not None:
            available.append(("reference", data.refData.murefer.shape))

        if len(available) == 0:
            raise ValueError("No absorption values found.")
        
        self.available_measurements = available

    def check_xy_data(self):
        """
        To be used after mode has been set to check if the data is
        suitable for pre-processing.
        """
        if self.data.mu.ndim == 1:
            self.status = "add"
            log.info("More data needs to be read in.")
        elif self.data.energy.ndim > 1:
            self.status = "stack"
            log.info("Data needs to be stacked.")
        else:
            log.info("Data ready for processing.")
            self.status = "ready"

    def align_and_stack(self):
        """
        For data with many-dim x and y, interpolate and stack
        datasets so that the same energy axis can be used.
        """
        # am using this until the old routine is added:
        self.data = align_stack(self.data)
        self.status = "ready"

    def check_available_datasets(self, 
        dset_name:Literal["transmission", "fluorescence", "reference",
                          "auxillary"]|None)->list[tuple[str, tuple[int,...]]]|None:
            if dset_name:
                if dset_name == "transmission":
                    data = self.data.transData
                if dset_name == "fluorescence":
                    data = self.data.fluorData
                if dset_name == "reference":
                    data = self.data.refData
                if dset_name == "auxillary":
                    data = self.data.auxData
                if data is not None:
                    available = [(d, data._get_value(d).shape) for d in dir(data) if d[0] != "_" and
                            data._get_value(d) is not None]
                return available
            else:
                return None
            