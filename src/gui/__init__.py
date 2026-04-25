"""
GUI Package - Contains all user interface components for the Document Organizer.
"""

from src.gui.main_window import MainWindow
from src.gui.file_viewer import FileViewer
from src.gui.dialogs import (
    ProgressDialog,
    AboutDialog,
    StatisticsDialog,
    ConfirmDialog,
    SettingsDialog
)

__all__ = [
    'MainWindow',
    'FileViewer',
    'ProgressDialog',
    'AboutDialog',
    'StatisticsDialog',
    'ConfirmDialog',
    'SettingsDialog'
]

# GUI package version
__gui_version__ = "1.0.0"

# Default window settings
DEFAULT_WINDOW_SIZE = "1000x700"
DEFAULT_THEME = "light"