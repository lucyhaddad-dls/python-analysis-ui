
from PySide6.QtCore import Signal, QObject

class IOSignal(QObject):
    """
    QObject with signals for file reading.
    """
    finished = Signal() # needed for multi-threading (future).
    error = Signal((IOError,)) # error!
    result = Signal(object) # paths are either strings or lists of string.

