
from PySide6.QtCore import Signal, QObject

class DefaultSignal(QObject):
    """
    QObject with signals for file reading.
    """
    finished = Signal() # needed for multi-threading (future).
    error = Signal(object) # error!
    result = Signal(object) # paths are either strings or lists of string.

