"""
Utilities Package - Helper functions and constants
"""

from src.utils.constants import (
    APP_NAME,
    APP_VERSION,
    FILE_CATEGORIES,
    DEFAULT_CATEGORY
)
from src.utils.helpers import (
    safe_filename,
    human_readable_size,
    format_timestamp,
    find_duplicate_files,
    natural_sort_key
)

__all__ = [
    # Constants
    'APP_NAME',
    'APP_VERSION',
    'FILE_CATEGORIES',
    'DEFAULT_CATEGORY',
    
    # Helpers
    'safe_filename',
    'human_readable_size',
    'format_timestamp',
    'find_duplicate_files',
    'natural_sort_key'
]

# Utility version
__utils_version__ = "1.0.0"