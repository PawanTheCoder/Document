"""
Category management module for handling file categorization logic.
This module provides utilities for categorizing files based on their extensions.
"""

import os
from typing import Dict, List, Tuple, Optional
from pathlib import Path

from src.utils.constants import (
    FILE_CATEGORIES,
    EXTENSION_TO_CATEGORY,
    EXTENSION_TO_SUBCATEGORY,
    DEFAULT_CATEGORY,
    DEFAULT_CATEGORY_INFO,
    SUPPORTED_IMAGE_FORMATS
)


class CategoryManager:
    """Manages file categorization operations."""
    
    def __init__(self):
        """Initialize the CategoryManager with file category mappings."""
        self.categories = FILE_CATEGORIES
        self.extension_map = EXTENSION_TO_CATEGORY
        self.subcategory_map = EXTENSION_TO_SUBCATEGORY
        self.supported_images = SUPPORTED_IMAGE_FORMATS
    
    def get_category(self, file_path: str) -> str:
        """
        Determine the category of a file based on its extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Category name (e.g., 'Documents', 'Images', etc.)
        """
        extension = self._get_extension(file_path)
        return self.extension_map.get(extension, DEFAULT_CATEGORY)
    
    def get_subcategory(self, file_path: str) -> str:
        """
        Get the specific subcategory of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Subcategory name (e.g., 'PDF', 'JPEG', etc.)
        """
        extension = self._get_extension(file_path)
        return self.subcategory_map.get(extension, 'Unknown')
    
    def get_category_info(self, category: str) -> Dict:
        """
        Get information about a category (icon, color, etc.).
        
        Args:
            category: Category name
            
        Returns:
            Dictionary with category information
        """
        if category in self.categories:
            return self.categories[category]
        return DEFAULT_CATEGORY_INFO
    
    def get_all_categories(self) -> List[str]:
        """Get list of all main categories."""
        return list(self.categories.keys()) + [DEFAULT_CATEGORY]
    
    def get_extensions_for_category(self, category: str) -> List[str]:
        """
        Get all file extensions belonging to a category.
        
        Args:
            category: Category name
            
        Returns:
            List of file extensions
        """
        extensions = []
        if category in self.categories:
            for subcat, exts in self.categories[category]['extensions'].items():
                extensions.extend(exts)
        return extensions
    
    def is_supported_image(self, file_path: str) -> bool:
        """
        Check if a file is a supported image format.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if file is a supported image
        """
        extension = self._get_extension(file_path)
        return extension in self.supported_images
    
    def get_category_statistics(self, directory: str) -> Dict[str, int]:
        """
        Get statistics of files by category in a directory.
        
        Args:
            directory: Directory path to analyze
            
        Returns:
            Dictionary with category counts
        """
        stats = {category: 0 for category in self.get_all_categories()}
        
        try:
            for filename in os.listdir(directory):
                file_path = os.path.join(directory, filename)
                if os.path.isfile(file_path):
                    category = self.get_category(file_path)
                    stats[category] = stats.get(category, 0) + 1
        except (PermissionError, OSError) as e:
            print(f"Error reading directory {directory}: {e}")
        
        return stats
    
    def suggest_folder_name(self, file_path: str) -> str:
        """
        Suggest a folder name for a file based on its category.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Suggested folder name
        """
        category = self.get_category(file_path)
        
        if category == DEFAULT_CATEGORY:
            return "Miscellaneous"
        
        # Use category name with icon if available
        category_info = self.get_category_info(category)
        icon = category_info.get('icon', '📁')
        
        return f"{icon} {category}"
    
    def _get_extension(self, file_path: str) -> str:
        """
        Extract and normalize file extension.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Lowercase file extension with dot
        """
        return Path(file_path).suffix.lower()


class CategoryError(Exception):
    """Custom exception for category-related errors."""
    pass