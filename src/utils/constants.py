"""Application constants and configuration"""

# File categories and their extensions
FILE_CATEGORIES = {
    'Documents': {
        'PDF': ['.pdf'],
        'Word': ['.doc', '.docx'],
        'Excel': ['.xls', '.xlsx', '.csv'],
        'PowerPoint': ['.ppt', '.pptx'],
        'Text': ['.txt', '.rtf', '.md'],
    },
    'Images': {
        'JPEG': ['.jpg', '.jpeg'],
        'PNG': ['.png'],
        'GIF': ['.gif'],
        'BMP': ['.bmp'],
        'SVG': ['.svg'],
        'RAW': ['.raw', '.cr2', '.nef'],
    },
    'Archives': {
        'ZIP': ['.zip'],
        'RAR': ['.rar'],
        '7Z': ['.7z'],
        'TAR': ['.tar', '.gz', '.bz2'],
    },
    'Audio': {
        'MP3': ['.mp3'],
        'WAV': ['.wav'],
        'FLAC': ['.flac'],
        'AAC': ['.aac'],
    },
    'Video': {
        'MP4': ['.mp4'],
        'AVI': ['.avi'],
        'MKV': ['.mkv'],
        'MOV': ['.mov'],
        'FLV': ['.flv'],
    },
    'Code': {
        'Python': ['.py'],
        'JavaScript': ['.js', '.jsx'],
        'HTML': ['.html', '.htm'],
        'CSS': ['.css'],
        'Java': ['.java'],
        'C++': ['.cpp', '.cc', '.cxx'],
        'C': ['.c'],
        'JSON': ['.json'],
        'XML': ['.xml'],
    }
}

# Application settings
APP_NAME = "Document Organizer"
APP_VERSION = "1.0.0"
WINDOW_SIZE = "1000x700"

# Color schemes
COLORS = {
    'primary': '#2c3e50',
    'secondary': '#34495e',
    'success': '#27ae60',
    'danger': '#e74c3c',
    'warning': '#f39c12',
    'info': '#3498db',
    'light': '#ecf0f1',
    'dark': '#2c3e50'
}