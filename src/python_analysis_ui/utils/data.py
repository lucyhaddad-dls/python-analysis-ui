# obj for storing info on the stack.
from xas_toolbox.io import XasMeasurement, read_data
from typing import Literal
from pathlib import Path
import logging

from xas_toolbox.xas.edges.find_e0 import get_edge_symbol

# uv downloading the wrong release? so using shift_to_iref here.
# from xas_toolbox.xas.alignment.align_stack import shift_to_iref
from .__xas_toolbox import shift_to_iref

from larch.xafs import rebin_xafs
from larch import Group

import numpy as np

from xas_toolbox.xas.alignment import align_stack
from xas_toolbox.xas.edges import calc_e0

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
                if value == "transmission":
                    self.data.mu = self.data.transData.mutrans
                if value == "fluorescence":
                    self.data.mu = self.data.fluorData.mufluor
            else:
                self.data.mu = self.data.refData.murefer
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

    def align_and_stack(self):
        """
        For data with many-dim x and y, interpolate and stack
        datasets so that the same energy axis can be used.
        """
        data = align_stack(self.data)

        ####
        # in order to avoid this step use index values in the toolbox align_stack function !!
        group = Group()
        e0, _, _ = calc_e0(data.energy, data.mu)
        mu = []
        for i in range(data.mu.shape[0]):
            rebin_xafs(energy=data.energy, mu=data.mu[i,:], group=group, e0=e0[0])
            mu.append(group.rebinned.mu)
        data.mu = np.array(mu)
        data.energy = group.rebinned.energy
        ####

        data.auxData.energy = data.energy
        if self.mode == "fluorescence":
            data.fluorData.mufluor = data.mu
        if self.mode == "transmission":
            data.transData.mutrans = data.mu

        self.data = data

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
                    available = [(d, getattr(data, d).shape) for d in dir(data) if d[0] != "_" and
                            data._get_value(d) is not None]
                return available
            else:
                return None

    def shift_to_reference(self, del_e:float|np.ndarray):
        new = shift_to_iref(self.data.energy, del_e)
        self.data.energy = new
        self.data.auxData.energy = new

def get_xy_mode(x:np.ndarray, y:np.ndarray)->Literal["multi", "stack", "single"]:
    if isinstance(x, np.ndarray):
        if x.ndim > 1:
            mode = "multi"
        else:
            if y.ndim > 1:
                mode = "stack"
            else:
                mode = "single"
    elif isinstance(x, list):
        if len(x) == 1:
            x = np.array(x)
            mode = get_xy_mode(x, y)
        else:
            mode = "multi"
    return mode

def guess_edge_meta(x:np.ndarray, y:np.ndarray, symbol:str|None)-> tuple[str|list[str], str|list[str],bool]:
        mode = get_xy_mode(x, y)
        error = False

        if len(symbol) == 0 or symbol is None:
            out = get_edge_symbol(x, y)
            if mode == "single":
                symbols = out[0]
                edge = out[-1]
            else:
                symbols = list(set([o[0] for o in out]))
                edge = list(set(o[1] for o in out))
                if len(edge) == 1: edge = edge[0]
                if len(symbols) == 1:
                    symbols = symbols[0]
                else: error = True
        else:
            edge = get_edge_symbol(x, y, symbol)
            symbols = symbol

        if not isinstance(edge, str): error = True

        return edge, symbols, error


# simple "processed data holder" for now: store processed data as {"name": XasSpectrum or xdata+ydata objects.}

class ProcDataHolder:
    def __init__(self):
        self.saved_names:list[str] = []
        self.saved_spectra:list[XasMeasurement] = []

    def add_data(self, new_data:XasMeasurement, name:str=None):
        if name is None:
            name = f"data_{len(self.saved_names)}"
        self.saved_names.append(name)
        self.saved_spectra.append(new_data)

def make_new_spectrum(x:np.ndarray, y:np.ndarray, original_data:XasMeasurement,
                      new_values:dict=None)->XasMeasurement:
    
    # make new XasMeasurement:
    get_value = original_data._get_value
    if new_values is None:
        def new_get_value(valname:str):
            if valname == "mu":
                return y
            elif valname == "energy":
                return x
            else:
                return get_value(valname)
    else:
        kws = list(new_values.keys())
        def new_get_value(valname:str):
            if valname == "mu":
                return y
            elif valname == "energy":
                return x
            elif valname in kws:
                return(new_values[valname])
            else:
                return get_value(valname)

    mode = original_data.mode
    out = XasMeasurement(get_value=new_get_value, mode=mode)
    # ?? o
    out.energy = x; out.mu = y
    return out