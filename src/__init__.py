"""
Document Organizer - Main Package
This package contains the core application modules.
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

# Import main classes for easy access
from src.core.organizer import DocumentOrganizer
from src.core.categories import CategoryManager
from src.core.file_handler import FileHandler
from src.utils.constants import APP_NAME, APP_VERSION

# Define what gets imported with "from src import *"
__all__ = [
    'DocumentOrganizer',
    'CategoryManager', 
    'FileHandler',
    'APP_NAME',
    'APP_VERSION'
]

# Package initialization code (runs when package is imported)
def initialize():
    """Initialize the package."""
    print(f"Document Organizer v{__version__} initialized")
    # Any setup code here

# Optional: Run initialization automatically
# initialize()