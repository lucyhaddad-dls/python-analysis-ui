# obj for storing info on the stack.
from xas_toolbox.io import XasMeasurement, read_data
from typing import Literal, Any
from pathlib import Path
from numpy import ndarray, dtype, float64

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
    def __init__(self, paths:str|list[str]):

        self._filemode: Literal["single","multi"]
        self.data: XasMeasurement
        self._paths: str | list[str]
        self.available_measurements: list[tuple[Literal["transmission", "fluorescence", "reference"], int]]

        self.mode: Literal["transmission", "fluorescence", "reference"]|None = None
        self.x: ndarray[tuple[Any], dtype[float64]]
        self.y: ndarray[tuple[Any, ...], dtype[float64]]

        self.read_data(paths)

    @property
    def paths(self):
        return self._paths

    @paths.setter
    def paths(self, paths:str|list[str]):
        """
        Trigger file reading to be done every time paths are changed.
        """
        print("checking paths")
        valid_paths = self.check_paths(paths)
        print("filemode=", self._filemode)
        if self._filemode == "single":
            self.read_single_file(valid_paths)
        else:
            self.read_multi_file(valid_paths)

        self._paths = valid_paths

    def read_data(self, paths):
        self.paths = paths

    def check_paths(self, paths:str|list[str]):
        """
        Set `self._paths` based on if the inut path(s) exist.<br/>
        `self._filemode` is then set based on the final length of `self._paths`.
        """
        if isinstance(paths, str):
            if Path(paths).exists():
                valid_paths = paths
        else:
            valid_paths = []

            for path in paths:
                if Path(path).exists():
                    valid_paths.append(path)

        if isinstance(valid_paths, list):
            if len(valid_paths) == 1: self._filemode = "single"
            if len(valid_paths) > 1: self._filemode = "multi"
        elif isinstance(valid_paths, str):
            self._filemode = "single"
        if len(valid_paths) == 0:
            raise FileNotFoundError("No selected paths exist.")
        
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

    def set_mode(self, mode:Literal["transmission", "fluorescence", "reference"]):
        # reset the mode each time this is called.
        self.mode = None
        if mode in self.available_measurements:
            self.mode = mode

            # can't imagine why this would happen but just in case !
            if mode != "reference":
                self.data.mode = mode
            else:
                self.data.mu = self.data.refData.murefer
        else:
            raise AttributeError(f"Mode not available (choose from {self.available_measurements})")

    def check_xy_data(self):
        """
        To be used after mode has been set to get (energy, mu) as attributes
        `x` and `y`.
        """
        xdata = self.data.energy
        ydata = self.data.mu

        if ydata.ndim == 1:
            raise ValueError("More data needs to be read in.")

        self.x = xdata
        self.y = ydata


