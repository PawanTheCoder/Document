"""
Simple Organizer Module
Automatically organizes all files on the system into one organized location
"""

import os
import shutil
from datetime import datetime
from typing import Dict, List, Tuple, Callable
from pathlib import Path

from src.core.system_scanner import SystemScanner
from src.utils.constants import FILE_CATEGORIES, EXTENSION_TO_CATEGORY


class SimpleOrganizer:
    """Simplified organizer that finds all files and organizes them."""
    
    def __init__(self):
        self.scanner = SystemScanner()
        self.user_home = str(Path.home())
        
        # Create main organized folder
        self.organized_root = os.path.join(self.user_home, "OrganizedFiles")
        self._ensure_folder(self.organized_root)
        
        # Statistics
        self.stats = {
            'total_scanned': 0,
            'organized': 0,
            'failed': 0,
            'skipped': 0,
            'folders_created': []
        }
    
    def _ensure_folder(self, folder_path: str) -> bool:
        """Ensure a folder exists, create if it doesn't."""
        try:
            os.makedirs(folder_path, exist_ok=True)
            return True
        except:
            return False
    
    def get_category_folder(self, file_path: str) -> str:
        """
        Get the appropriate category folder name for a file.
        Creates folder structure: OrganizedFiles/Category/Subcategory/
        """
        # Get file extension
        ext = Path(file_path).suffix.lower()
        
        # Find category
        category = EXTENSION_TO_CATEGORY.get(ext, "Others")
        
        # Get subcategory
        if category in FILE_CATEGORIES:
            for subcat, exts in FILE_CATEGORIES[category]['extensions'].items():
                if ext in exts:
                    # Create path: OrganizedFiles/Category/Subcategory/
                    folder_path = os.path.join(
                        self.organized_root,
                        f"{category}",
                        f"{subcat}"
                    )
                    self._ensure_folder(folder_path)
                    if folder_path not in self.stats['folders_created']:
                        self.stats['folders_created'].append(folder_path)
                    return folder_path
        
        # For unknown files
        others_path = os.path.join(self.organized_root, "Others", "Unknown")
        self._ensure_folder(others_path)
        return others_path
    
    def find_all_files(self) -> List[Dict]:
        """
        Find all files on the system that we can access.
        Returns list of files with their source locations.
        """
        all_files = []
        locations = self.scanner.get_all_locations()
        
        print(f"Scanning {len(locations)} locations...")
        
        for location in locations:
            print(f"  Scanning {location['name']}...")
            files, folders = self.scanner.scan_location(location['path'])
            
            for file_path in files:
                all_files.append({
                    'path': file_path,
                    'name': os.path.basename(file_path),
                    'source': location['name'],
                    'size': os.path.getsize(file_path) if os.path.exists(file_path) else 0
                })
                
                self.stats['total_scanned'] += 1
                
                # Also scan first-level subfolders (optional)
                # You can add recursion depth here if wanted
        
        return all_files
    
    def organize_all_files(self, callback: Callable = None) -> Dict:
        """
        Find and organize all files on the system.
        """
        self.stats = {
            'total_scanned': 0,
            'organized': 0,
            'failed': 0,
            'skipped': 0,
            'folders_created': []
        }
        
        # Find all files
        if callback:
            callback(10, "Scanning system for files...")
        
        all_files = self.find_all_files()
        
        if callback:
            callback(30, f"Found {len(all_files)} files. Starting organization...")
        
        # Organize each file
        for i, file_info in enumerate(all_files):
            file_path = file_info['path']
            
            # Update progress
            if callback:
                progress = 30 + (i / len(all_files) * 70)
                callback(progress, f"Organizing: {file_info['name'][:30]}...")
            
            # Skip if file doesn't exist anymore
            if not os.path.exists(file_path):
                self.stats['skipped'] += 1
                continue
            
            try:
                # Get destination folder
                dest_folder = self.get_category_folder(file_path)
                dest_path = os.path.join(dest_folder, file_info['name'])
                
                # Handle duplicates
                if os.path.exists(dest_path):
                    name, ext = os.path.splitext(file_info['name'])
                    counter = 1
                    while os.path.exists(dest_path):
                        new_name = f"{name} ({counter}){ext}"
                        dest_path = os.path.join(dest_folder, new_name)
                        counter += 1
                
                # Move the file
                shutil.move(file_path, dest_path)
                self.stats['organized'] += 1
                
            except Exception as e:
                print(f"Failed to organize {file_path}: {e}")
                self.stats['failed'] += 1
        
        if callback:
            callback(100, "Organization complete!")
        
        return self.stats
    
    def get_organized_structure(self) -> Dict:
        """Get the current structure of organized folders."""
        structure = {}
        
        if os.path.exists(self.organized_root):
            for category in os.listdir(self.organized_root):
                category_path = os.path.join(self.organized_root, category)
                if os.path.isdir(category_path):
                    structure[category] = {}
                    
                    for subcat in os.listdir(category_path):
                        subcat_path = os.path.join(category_path, subcat)
                        if os.path.isdir(subcat_path):
                            files = os.listdir(subcat_path)
                            structure[category][subcat] = len(files)
        
        return structure
    
    def get_summary(self) -> str:
        """Get a summary of the organization."""
        summary = f"""
╔════════════════════════════════════╗
║     ORGANIZATION COMPLETE!         ║
╚════════════════════════════════════╝

📊 Statistics:
   • Total files scanned: {self.stats['total_scanned']}
   • Successfully organized: {self.stats['organized']}
   • Failed to organize: {self.stats['failed']}
   • Skipped: {self.stats['skipped']}

📁 Folders Created: {len(self.stats['folders_created'])}

📍 All files organized to:
   {self.organized_root}

💡 What was created:
"""
        
        # Add folder structure
        structure = self.get_organized_structure()
        for category, subcats in structure.items():
            summary += f"\n   📂 {category}/"
            for subcat, count in subcats.items():
                summary += f"\n      📁 {subcat}/ ({count} files)"
        
        return summary