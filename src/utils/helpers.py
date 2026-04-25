"""
Helper utility functions for the Document Organizer application.
Provides common helper functions used across the application.
"""

import os
import re
import json
import time
import hashlib
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path


def safe_filename(filename: str) -> str:
    """
    Convert a string to a safe filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Safe filename string
    """
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove control characters
    filename = re.sub(r'[\x00-\x1f\x7f]', '', filename)
    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:250] + ext
    
    return filename or 'unnamed'


def format_timestamp(timestamp: float, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format a timestamp into a readable string.
    
    Args:
        timestamp: Unix timestamp
        format_str: Desired format string
        
    Returns:
        Formatted date string
    """
    return datetime.fromtimestamp(timestamp).strftime(format_str)


def get_file_extension(filename: str) -> str:
    """
    Get the extension of a file in lowercase.
    
    Args:
        filename: File name or path
        
    Returns:
        Lowercase extension with dot
    """
    return Path(filename).suffix.lower()


def is_hidden_file(filepath: str) -> bool:
    """
    Check if a file is hidden.
    
    Args:
        filepath: Path to the file
        
    Returns:
        True if file is hidden
    """
    name = os.path.basename(filepath)
    return name.startswith('.') or (os.name == 'nt' and bool(os.path.basename(filepath).startswith('$')))


def human_readable_size(size: int) -> str:
    """
    Convert bytes to human readable format.
    
    Args:
        size: Size in bytes
        
    Returns:
        Human readable size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"


def ensure_directory(directory: str) -> bool:
    """
    Ensure a directory exists, create if it doesn't.
    
    Args:
        directory: Directory path
        
    Returns:
        True if directory exists or was created
    """
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception:
        return False


def load_json_file(filepath: str) -> Optional[Dict]:
    """
    Load and parse a JSON file.
    
    Args:
        filepath: Path to JSON file
        
    Returns:
        Parsed JSON data or None if error
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None


def save_json_file(filepath: str, data: Dict) -> bool:
    """
    Save data to a JSON file.
    
    Args:
        filepath: Path to JSON file
        data: Data to save
        
    Returns:
        True if successful
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False


def find_duplicate_files(directory: str) -> Dict[str, List[str]]:
    """
    Find duplicate files in a directory based on content.
    
    Args:
        directory: Directory to scan
        
    Returns:
        Dictionary mapping file hashes to list of paths
    """
    from collections import defaultdict
    hash_map = defaultdict(list)
    
    for root, _, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            try:
                with open(filepath, 'rb') as f:
                    file_hash = hashlib.md5(f.read(1024*1024)).hexdigest()  # Read first 1MB
                hash_map[file_hash].append(filepath)
            except Exception:
                continue
    
    # Return only duplicates
    return {h: paths for h, paths in hash_map.items() if len(paths) > 1}


def natural_sort_key(text: str) -> List:
    """
    Generate a key for natural sorting (e.g., file1, file2, file10).
    
    Args:
        text: String to generate key for
        
    Returns:
        List of strings and integers for sorting
    """
    import re
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', text)]


def get_system_info() -> Dict:
    """
    Get system information.
    
    Returns:
        Dictionary with system information
    """
    import platform
    
    return {
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version()
    }


def retry_on_error(func, max_retries: int = 3, delay: float = 1.0):
    """
    Decorator to retry a function on error.
    
    Args:
        func: Function to retry
        max_retries: Maximum number of retries
        delay: Delay between retries in seconds
    """
    def wrapper(*args, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise e
                time.sleep(delay)
    return wrapper


def truncate_string(text: str, max_length: int = 50, suffix: str = '...') -> str:
    """
    Truncate a string to a maximum length.
    
    Args:
        text: String to truncate
        max_length: Maximum length
        suffix: Suffix to add when truncated
        
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def get_unique_filename(directory: str, filename: str) -> str:
    """
    Generate a unique filename in a directory.
    
    Args:
        directory: Target directory
        filename: Desired filename
        
    Returns:
        Unique filename
    """
    base, ext = os.path.splitext(filename)
    counter = 1
    new_filename = filename
    
    while os.path.exists(os.path.join(directory, new_filename)):
        new_filename = f"{base} ({counter}){ext}"
        counter += 1
    
    return new_filename