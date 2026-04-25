"""
Application constants and configuration settings.
This module contains all constant values used throughout the application.
"""

import os
from pathlib import Path

# Application Information
APP_NAME = "Document Organizer"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Your Name"
WINDOW_SIZE = "1000x700"
WINDOW_MIN_SIZE = "800x600"

# File Categories - Main category structure
FILE_CATEGORIES = {
    'Documents': {
        'icon': '📄',
        'color': '#3498db',  # Blue
        'extensions': {
            'PDF': ['.pdf'],
            'Word': ['.doc', '.docx'],
            'Excel': ['.xls', '.xlsx', '.csv'],
            'PowerPoint': ['.ppt', '.pptx'],
            'Text': ['.txt', '.rtf', '.md'],
            'OpenOffice': ['.odt', '.ods', '.odp'],
        }
    },
    'Images': {
        'icon': '🖼️',
        'color': '#2ecc71',  # Green
        'extensions': {
            'JPEG': ['.jpg', '.jpeg', '.jpe'],
            'PNG': ['.png'],
            'GIF': ['.gif'],
            'BMP': ['.bmp'],
            'SVG': ['.svg'],
            'WebP': ['.webp'],
            'TIFF': ['.tif', '.tiff'],
            'RAW': ['.raw', '.cr2', '.nef', '.arw'],
        }
    },
    'Archives': {
        'icon': '🗜️',
        'color': '#e67e22',  # Orange
        'extensions': {
            'ZIP': ['.zip'],
            'RAR': ['.rar'],
            '7Z': ['.7z'],
            'TAR': ['.tar', '.gz', '.bz2', '.xz'],
            'ISO': ['.iso'],
        }
    },
    'Audio': {
        'icon': '🎵',
        'color': '#9b59b6',  # Purple
        'extensions': {
            'MP3': ['.mp3'],
            'WAV': ['.wav'],
            'FLAC': ['.flac'],
            'AAC': ['.aac'],
            'OGG': ['.ogg'],
            'M4A': ['.m4a'],
        }
    },
    'Video': {
        'icon': '🎬',
        'color': '#e74c3c',  # Red
        'extensions': {
            'MP4': ['.mp4'],
            'AVI': ['.avi'],
            'MKV': ['.mkv'],
            'MOV': ['.mov'],
            'WMV': ['.wmv'],
            'FLV': ['.flv'],
            'WebM': ['.webm'],
        }
    },
    'Code': {
        'icon': '💻',
        'color': '#1abc9c',  # Turquoise
        'extensions': {
            'Python': ['.py', '.pyw'],
            'JavaScript': ['.js', '.jsx', '.mjs'],
            'TypeScript': ['.ts', '.tsx'],
            'HTML': ['.html', '.htm'],
            'CSS': ['.css', '.scss', '.sass'],
            'Java': ['.java'],
            'C++': ['.cpp', '.cc', '.cxx', '.hpp'],
            'C': ['.c', '.h'],
            'C#': ['.cs'],
            'PHP': ['.php'],
            'Ruby': ['.rb'],
            'Go': ['.go'],
            'Rust': ['.rs'],
            'Swift': ['.swift'],
            'Kotlin': ['.kt'],
            'JSON': ['.json'],
            'XML': ['.xml'],
            'YAML': ['.yml', '.yaml'],
            'Markdown': ['.md'],
            'Shell': ['.sh', '.bash', '.zsh'],
            'SQL': ['.sql'],
        }
    },
    'Executables': {
        'icon': '⚙️',
        'color': '#95a5a6',  # Gray
        'extensions': {
            'Windows': ['.exe', '.msi', '.bat', '.cmd'],
            'Linux': ['.deb', '.rpm', '.run'],
            'Mac': ['.dmg', '.pkg', '.app'],
            'Scripts': ['.sh', '.bash'],
        }
    },
    'Fonts': {
        'icon': '🔤',
        'color': '#f1c40f',  # Yellow
        'extensions': {
            'TrueType': ['.ttf'],
            'OpenType': ['.otf'],
            'WebFont': ['.woff', '.woff2'],
            'FontCollection': ['.ttc'],
        }
    },
    '3D Models': {
        'icon': '🧊',
        'color': '#34495e',  # Dark Blue
        'extensions': {
            'STL': ['.stl'],
            'OBJ': ['.obj'],
            'FBX': ['.fbx'],
            'BLEND': ['.blend'],
            '3DS': ['.3ds'],
            'STEP': ['.step', '.stp'],
        }
    }
}

# Flattened extension mapping for quick lookup
EXTENSION_TO_CATEGORY = {}
EXTENSION_TO_SUBCATEGORY = {}

for main_category, category_info in FILE_CATEGORIES.items():
    for subcategory, extensions in category_info['extensions'].items():
        for ext in extensions:
            EXTENSION_TO_CATEGORY[ext.lower()] = main_category
            EXTENSION_TO_SUBCATEGORY[ext.lower()] = subcategory

# Default category for unknown file types
DEFAULT_CATEGORY = 'Others'
DEFAULT_CATEGORY_INFO = {
    'icon': '📦',
    'color': '#7f8c8d',  # Gray
}

# File size units
FILE_SIZE_UNITS = ['B', 'KB', 'MB', 'GB', 'TB']

# Application paths
HOME_DIR = str(Path.home())
DESKTOP_DIR = os.path.join(HOME_DIR, 'Desktop')
DOCUMENTS_DIR = os.path.join(HOME_DIR, 'Documents')
DOWNLOADS_DIR = os.path.join(HOME_DIR, 'Downloads')

# Default target directory if none selected
DEFAULT_TARGET_DIR = DESKTOP_DIR

# Supported image formats for preview
SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']

# Logging configuration
LOG_FILE = 'document_organizer.log'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'

# Error messages
ERROR_MESSAGES = {
    'permission_denied': "Permission denied: Cannot access {}",
    'file_not_found': "File not found: {}",
    'directory_not_found': "Directory not found: {}",
    'move_error': "Error moving file {}: {}",
    'delete_error': "Error deleting file {}: {}",
}


FILE_CATEGORIES = {
    'Documents': {  # This becomes a folder
        'icon': '📄',
        'extensions': {
            'PDF': ['.pdf'],                          # PDF files go here
            'Word': ['.doc', '.docx'],                # Word documents
            'Excel': ['.xls', '.xlsx', '.csv'],       # Excel files
            'PowerPoint': ['.ppt', '.pptx'],          # PowerPoint presentations
            'Text': ['.txt', '.rtf', '.md'],          # Text files
        }
    },
    'Code': {  # Another folder
        'icon': '💻',
        'extensions': {
            'Python': ['.py', '.pyw'],                # Python scripts
            'Batch': ['.bat', '.cmd'],                 # Batch files
            'PowerShell': ['.ps1'],                     # PowerShell scripts
            'Shell': ['.sh', '.bash'],                  # Shell scripts
        }
    },
    'Executables': {  # Another folder
        'icon': '⚙️',
        'extensions': {
            'Windows': ['.exe', '.msi', '.bat', '.cmd'], # Executables
        }
    },
    'Images': {  # Pictures folder
        'icon': '🖼️',
        'extensions': {
            'JPEG': ['.jpg', '.jpeg'],
            'PNG': ['.png'],
            'GIF': ['.gif'],
        }
    },
    # ... and so on for all file types
}
# Success messages
SUCCESS_MESSAGES = {
    'file_moved': "Successfully moved {} to {}",
    'file_deleted': "Successfully deleted {}",
    'organization_complete': "Organization complete! {} files processed.",
}

# GUI Settings
THEMES = {
    'light': {
        'bg': '#ffffff',
        'fg': '#000000',
        'select_bg': '#3498db',
        'select_fg': '#ffffff',
        'tree_bg': '#f8f9fa',
        'tree_fg': '#000000',
    },
    'dark': {
        'bg': '#2c3e50',
        'fg': '#ecf0f1',
        'select_bg': '#3498db',
        'select_fg': '#ffffff',
        'tree_bg': '#34495e',
        'tree_fg': '#ecf0f1',
    }
}

DEFAULT_THEME = 'light'