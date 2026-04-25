"""
Core document organization module.
This module handles the main logic for organizing files into categories.
"""

import os
import threading
from typing import List, Dict, Tuple, Optional, Callable
from datetime import datetime
from queue import Queue
from pathlib import Path

from src.core.categories import CategoryManager
from src.core.file_handler import FileHandler
from src.utils.constants import DEFAULT_CATEGORY, SUCCESS_MESSAGES


class DocumentOrganizer:
    """
    Main class for organizing documents.
    Handles the logic of scanning directories and moving files to appropriate folders.
    """
    
    def __init__(self):
        """Initialize the DocumentOrganizer with required components."""
        self.category_manager = CategoryManager()
        self.file_handler = FileHandler()
        self.organization_queue = Queue()
        self.is_organizing = False
        self.progress_callback = None
        self.stats = {
            'total_files': 0,
            'organized': 0,
            'failed': 0,
            'skipped': 0,
            'start_time': None,
            'end_time': None
        }
    
    def organize_directory(self, 
                          source_dir: str, 
                          target_dir: Optional[str] = None,
                          recursive: bool = False,
                          callback: Optional[Callable] = None,
                          move_files: bool = True) -> Dict:
        """
        Organize files in a directory by category.
        
        Args:
            source_dir: Directory to organize
            target_dir: Target directory (if None, use source_dir)
            recursive: Whether to scan subdirectories
            callback: Progress callback function
            move_files: If True move files, if False just analyze
            
        Returns:
            Statistics dictionary
        """
        if not os.path.exists(source_dir):
            raise ValueError(f"Source directory does not exist: {source_dir}")
        
        # Reset stats
        self._reset_stats()
        self.progress_callback = callback
        self.is_organizing = True
        
        # Set target directory
        if target_dir is None:
            target_dir = source_dir
        
        # Start organization in background thread
        thread = threading.Thread(
            target=self._organize_thread,
            args=(source_dir, target_dir, recursive, move_files)
        )
        thread.daemon = True
        thread.start()
        
        return self.stats
    
    def _organize_thread(self, source_dir: str, target_dir: str, 
                        recursive: bool, move_files: bool):
        """Background thread for organization."""
        self.stats['start_time'] = datetime.now()
        
        # Get all files
        files = self.file_handler.scan_directory(source_dir, recursive)
        self.stats['total_files'] = len(files)
        
        for i, file_path in enumerate(files):
            if not self.is_organizing:
                break
            
            # Update progress
            if self.progress_callback:
                progress = (i + 1) / len(files) * 100
                self.progress_callback(progress, f"Processing {os.path.basename(file_path)}")
            
            # Process file
            result = self._process_file(file_path, target_dir, move_files)
            
            if result == 'organized':
                self.stats['organized'] += 1
            elif result == 'failed':
                self.stats['failed'] += 1
            else:
                self.stats['skipped'] += 1
        
        self.stats['end_time'] = datetime.now()
        self.is_organizing = False
        
        if self.progress_callback:
            self.progress_callback(100, SUCCESS_MESSAGES['organization_complete'].format(
                self.stats['organized']
            ))
    
    def _process_file(self, file_path: str, target_dir: str, move_files: bool) -> str:
        """
        Process a single file.
        
        Returns:
            'organized', 'skipped', or 'failed'
        """
        try:
            # Get category and folder name
            category = self.category_manager.get_category(file_path)
            folder_name = self.category_manager.suggest_folder_name(file_path)
            
            # Create target folder
            category_dir = os.path.join(target_dir, folder_name)
            
            if move_files:
                # Move the file
                success, _ = self.file_handler.move_file(file_path, category_dir)
                return 'organized' if success else 'failed'
            else:
                # Just analyze (don't move)
                return 'analyzed'
                
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return 'failed'
    
    def preview_organization(self, source_dir: str, recursive: bool = False) -> Dict:
        """
        Preview what would happen during organization without moving files.
        
        Returns:
            Dictionary with preview information
        """
        preview = {
            'categories': {},
            'total_files': 0,
            'unknown_files': []
        }
        
        files = self.file_handler.scan_directory(source_dir, recursive)
        
        for file_path in files:
            category = self.category_manager.get_category(file_path)
            folder = self.category_manager.suggest_folder_name(file_path)
            
            if category not in preview['categories']:
                preview['categories'][category] = {
                    'folder': folder,
                    'files': [],
                    'count': 0
                }
            
            preview['categories'][category]['files'].append(file_path)
            preview['categories'][category]['count'] += 1
            preview['total_files'] += 1
            
            if category == DEFAULT_CATEGORY:
                preview['unknown_files'].append(file_path)
        
        return preview
    
    def stop_organization(self):
        """Stop the current organization process."""
        self.is_organizing = False
    
    def create_category_folders(self, base_dir: str) -> List[str]:
        """
        Create all category folders in the base directory.
        
        Args:
            base_dir: Base directory where folders will be created
            
        Returns:
            List of created folder paths
        """
        created_folders = []
        
        for category in self.category_manager.get_all_categories():
            if category != DEFAULT_CATEGORY:
                folder_name = self.category_manager.suggest_folder_name(
                    f"dummy.{list(self.category_manager.get_extensions_for_category(category))[0]}" 
                    if self.category_manager.get_extensions_for_category(category) 
                    else "dummy.txt"
                )
                folder_path = os.path.join(base_dir, folder_name)
                
                try:
                    os.makedirs(folder_path, exist_ok=True)
                    created_folders.append(folder_path)
                except Exception as e:
                    print(f"Error creating folder {folder_path}: {e}")
        
        return created_folders
    
    def get_organization_summary(self) -> str:
        """Get a summary of the last organization operation."""
        if not self.stats['start_time']:
            return "No organization has been performed yet."
        
        duration = self.stats['end_time'] - self.stats['start_time']
        
        summary = [
            "=" * 50,
            "Organization Summary",
            "=" * 50,
            f"Total files processed: {self.stats['total_files']}",
            f"Successfully organized: {self.stats['organized']}",
            f"Failed: {self.stats['failed']}",
            f"Skipped: {self.stats['skipped']}",
            f"Time taken: {duration.total_seconds():.1f} seconds",
            "=" * 50
        ]
        
        return "\n".join(summary)
    
    def _reset_stats(self):
        """Reset organization statistics."""
        self.stats = {
            'total_files': 0,
            'organized': 0,
            'failed': 0,
            'skipped': 0,
            'start_time': None,
            'end_time': None
        }
    
    def get_organization_status(self) -> Dict:
        """Get current organization status."""
        return {
            'is_organizing': self.is_organizing,
            'stats': self.stats,
            'queue_size': self.organization_queue.qsize()
        }


class OrganizationError(Exception):
    """Custom exception for organization errors."""
    pass