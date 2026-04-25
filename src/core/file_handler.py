"""
File handling module for all file operations.
This module provides safe file operations with error handling and logging.
"""

import os
import shutil
import logging
from datetime import datetime
from typing import List, Tuple, Optional, Dict
from pathlib import Path
import hashlib
import json

# Try to import send2trash for safe deletion (optional)
try:
    from send2trash import send2trash
    SAFE_DELETE_AVAILABLE = True
except ImportError:
    SAFE_DELETE_AVAILABLE = False

from src.utils.constants import (
    ERROR_MESSAGES,
    SUCCESS_MESSAGES,
    LOG_FILE,
    LOG_FORMAT,
    LOG_LEVEL
)


class FileHandler:
    """
    Handles all file operations with proper error handling and logging.
    Provides safe methods for moving, copying, deleting files.
    """
    
    def __init__(self, base_directory: Optional[str] = None):
        """
        Initialize the FileHandler.
        
        Args:
            base_directory: Base directory for operations (optional)
        """
        self.base_directory = base_directory
        self.operation_log = []
        self.setup_logging()
        
        # Track operations for undo functionality
        self.undo_stack = []
        self.redo_stack = []
    
    def setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            filename=LOG_FILE,
            level=getattr(logging, LOG_LEVEL),
            format=LOG_FORMAT
        )
        self.logger = logging.getLogger(__name__)
    
    def move_file(self, source: str, destination: str) -> Tuple[bool, str]:
        """
        Move a file from source to destination.
        
        Args:
            source: Source file path
            destination: Destination directory path
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate inputs
            if not os.path.exists(source):
                return False, ERROR_MESSAGES['file_not_found'].format(source)
            
            if not os.path.exists(destination):
                os.makedirs(destination, exist_ok=True)
            
            # Prepare destination path
            filename = os.path.basename(source)
            dest_path = os.path.join(destination, filename)
            
            # Handle filename conflicts
            dest_path = self._get_unique_filename(dest_path)
            
            # Perform the move
            shutil.move(source, dest_path)
            
            # Log the operation
            self._log_operation('move', source, dest_path)
            self.undo_stack.append(('move', dest_path, source))
            self.redo_stack.clear()
            
            message = SUCCESS_MESSAGES['file_moved'].format(
                filename, os.path.basename(destination)
            )
            self.logger.info(message)
            
            return True, message
            
        except PermissionError:
            return False, ERROR_MESSAGES['permission_denied'].format(source)
        except Exception as e:
            return False, ERROR_MESSAGES['move_error'].format(source, str(e))
    
    def copy_file(self, source: str, destination: str) -> Tuple[bool, str]:
        """
        Copy a file from source to destination.
        
        Args:
            source: Source file path
            destination: Destination directory path
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            if not os.path.exists(source):
                return False, ERROR_MESSAGES['file_not_found'].format(source)
            
            os.makedirs(destination, exist_ok=True)
            
            filename = os.path.basename(source)
            dest_path = os.path.join(destination, filename)
            dest_path = self._get_unique_filename(dest_path)
            
            shutil.copy2(source, dest_path)  # copy2 preserves metadata
            
            self._log_operation('copy', source, dest_path)
            
            return True, f"Successfully copied {filename}"
            
        except Exception as e:
            return False, f"Error copying file: {str(e)}"
    
    def delete_file(self, file_path: str, permanent: bool = False) -> Tuple[bool, str]:
        """
        Delete a file safely (to trash) or permanently.
        
        Args:
            file_path: Path to file to delete
            permanent: If True, permanently delete; otherwise send to trash
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            if not os.path.exists(file_path):
                return False, ERROR_MESSAGES['file_not_found'].format(file_path)
            
            filename = os.path.basename(file_path)
            
            if permanent or not SAFE_DELETE_AVAILABLE:
                # Permanent delete
                os.remove(file_path)
                message = f"Permanently deleted {filename}"
            else:
                # Safe delete to trash
                send2trash(file_path)
                message = f"Moved {filename} to trash"
            
            self._log_operation('delete', file_path)
            self.logger.info(message)
            
            return True, message
            
        except PermissionError:
            return False, ERROR_MESSAGES['permission_denied'].format(file_path)
        except Exception as e:
            return False, ERROR_MESSAGES['delete_error'].format(file_path, str(e))
    
    def get_file_info(self, file_path: str) -> Dict:
        """
        Get detailed information about a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary with file information
        """
        try:
            stat = os.stat(file_path)
            path = Path(file_path)
            
            return {
                'name': path.name,
                'extension': path.suffix,
                'size': stat.st_size,
                'size_formatted': self._format_size(stat.st_size),
                'created': datetime.fromtimestamp(stat.st_ctime),
                'modified': datetime.fromtimestamp(stat.st_mtime),
                'accessed': datetime.fromtimestamp(stat.st_atime),
                'path': file_path,
                'directory': str(path.parent),
                'is_hidden': path.name.startswith('.'),
                'permissions': oct(stat.st_mode)[-3:],
            }
        except Exception as e:
            self.logger.error(f"Error getting file info for {file_path}: {e}")
            return {}
    
    def scan_directory(self, directory: str, recursive: bool = False) -> List[str]:
        """
        Scan a directory for files.
        
        Args:
            directory: Directory to scan
            recursive: If True, scan subdirectories recursively
            
        Returns:
            List of file paths
        """
        files = []
        
        try:
            if recursive:
                for root, _, filenames in os.walk(directory):
                    for filename in filenames:
                        files.append(os.path.join(root, filename))
            else:
                for filename in os.listdir(directory):
                    file_path = os.path.join(directory, filename)
                    if os.path.isfile(file_path):
                        files.append(file_path)
                        
        except Exception as e:
            self.logger.error(f"Error scanning directory {directory}: {e}")
        
        return files
    
    def undo(self) -> Tuple[bool, str]:
        """
        Undo the last operation.
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        if not self.undo_stack:
            return False, "Nothing to undo"
        
        operation = self.undo_stack.pop()
        op_type = operation[0]
        
        try:
            if op_type == 'move':
                # Move file back
                current_path, original_path = operation[1], operation[2]
                if os.path.exists(current_path):
                    shutil.move(current_path, original_path)
                    self.redo_stack.append(('move', original_path, current_path))
                    return True, f"Undid move: restored {os.path.basename(original_path)}"
            
            return False, "Cannot undo this operation"
            
        except Exception as e:
            return False, f"Undo failed: {str(e)}"
    
    def _get_unique_filename(self, file_path: str) -> str:
        """
        Generate a unique filename if the target already exists.
        
        Args:
            file_path: Desired file path
            
        Returns:
            Unique file path
        """
        if not os.path.exists(file_path):
            return file_path
        
        directory = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        name, ext = os.path.splitext(filename)
        
        counter = 1
        while True:
            new_filename = f"{name} ({counter}){ext}"
            new_path = os.path.join(directory, new_filename)
            if not os.path.exists(new_path):
                return new_path
            counter += 1
    
    def _format_size(self, size: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size: Size in bytes
            
        Returns:
            Formatted size string
        """
        from src.utils.constants import FILE_SIZE_UNITS
        
        for unit in FILE_SIZE_UNITS:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def _log_operation(self, operation: str, *paths):
        """
        Log a file operation.
        
        Args:
            operation: Operation type (move, copy, delete)
            paths: Relevant file paths
        """
        timestamp = datetime.now().isoformat()
        self.operation_log.append({
            'timestamp': timestamp,
            'operation': operation,
            'paths': paths
        })
    
    def get_operation_history(self) -> List[Dict]:
        """Get the history of all operations."""
        return self.operation_log
    
    def calculate_checksum(self, file_path: str, algorithm: str = 'md5') -> Optional[str]:
        """
        Calculate file checksum.
        
        Args:
            file_path: Path to the file
            algorithm: Hashing algorithm (md5, sha1, sha256)
            
        Returns:
            Checksum string or None if error
        """
        try:
            hash_func = getattr(hashlib, algorithm)()
            
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hash_func.update(chunk)
            
            return hash_func.hexdigest()
            
        except Exception as e:
            self.logger.error(f"Error calculating checksum for {file_path}: {e}")
            return None