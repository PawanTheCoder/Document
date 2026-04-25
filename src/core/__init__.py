"""
Core Package - Contains business logic and core functionality
"""

from src.core.organizer import DocumentOrganizer, OrganizationError
from src.core.categories import CategoryManager, CategoryError
from src.core.file_handler import FileHandler

__all__ = [
    'DocumentOrganizer',
    'CategoryManager',
    'FileHandler',
    'OrganizationError',
    'CategoryError'
]

# Core package version
__core_version__ = "1.0.0"

# Initialize core components
def init_core():
    """Initialize core package components."""
    pass