"""
System Scanner Module
Automatically detects all drives and common user folders
"""

import os
import platform
from typing import List, Dict, Tuple
from pathlib import Path


class SystemScanner:
    """Scans the system for all available drives and user folders."""
    
    def __init__(self):
        self.system = platform.system()
        self.user_home = str(Path.home())
        
    def get_all_locations(self) -> List[Dict[str, str]]:
        """
        Get all locations to scan on the user's system.
        Returns a list of dictionaries with location info.
        """
        locations = []
        
        if self.system == "Windows":
            locations = self._get_windows_locations()
        elif self.system == "Darwin":  # macOS
            locations = self._get_mac_locations()
        else:  # Linux
            locations = self._get_linux_locations()
            
        return locations
    
    def _get_windows_locations(self) -> List[Dict[str, str]]:
        """Get all Windows locations to scan."""
        locations = []
        
        # Common user folders
        user_folders = [
            ("Desktop", os.path.join(self.user_home, "Desktop")),
            ("Downloads", os.path.join(self.user_home, "Downloads")),
            ("Documents", os.path.join(self.user_home, "Documents")),
            ("Pictures", os.path.join(self.user_home, "Pictures")),
            ("Music", os.path.join(self.user_home, "Music")),
            ("Videos", os.path.join(self.user_home, "Videos")),
        ]
        
        for name, path in user_folders:
            if os.path.exists(path):
                locations.append({
                    'name': name,
                    'path': path,
                    'type': 'user_folder'
                })
        
        # Get all drives (C:, D:, E:, etc.)
        import string
        from ctypes import windll
        
        drives = []
        bitmask = windll.kernel32.GetLogicalDrives()
        for letter in string.ascii_uppercase:
            if bitmask & 1:
                drive_path = f"{letter}:\\"
                if os.path.exists(drive_path):
                    drive_name = self._get_drive_label(drive_path)
                    locations.append({
                        'name': f"Drive {letter}: ({drive_name})",
                        'path': drive_path,
                        'type': 'drive'
                    })
            bitmask >>= 1
            
        return locations
    
    def _get_drive_label(self, drive_path: str) -> str:
        """Get the label/name of a Windows drive."""
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            volume_name_buffer = ctypes.create_unicode_buffer(1024)
            kernel32.GetVolumeInformationW(
                ctypes.c_wchar_p(drive_path),
                volume_name_buffer,
                ctypes.sizeof(volume_name_buffer),
                None, None, None, None, 0
            )
            return volume_name_buffer.value or "Local Disk"
        except:
            return "Local Disk"
    
    def _get_mac_locations(self) -> List[Dict[str, str]]:
        """Get all macOS locations to scan."""
        locations = []
        
        # User folders
        user_folders = [
            ("Desktop", os.path.join(self.user_home, "Desktop")),
            ("Downloads", os.path.join(self.user_home, "Downloads")),
            ("Documents", os.path.join(self.user_home, "Documents")),
            ("Pictures", os.path.join(self.user_home, "Pictures")),
            ("Music", os.path.join(self.user_home, "Music")),
            ("Movies", os.path.join(self.user_home, "Movies")),
        ]
        
        for name, path in user_folders:
            if os.path.exists(path):
                locations.append({
                    'name': name,
                    'path': path,
                    'type': 'user_folder'
                })
        
        # Get mounted volumes
        volumes_path = "/Volumes"
        if os.path.exists(volumes_path):
            for volume in os.listdir(volumes_path):
                volume_path = os.path.join(volumes_path, volume)
                if os.path.isdir(volume_path) and not volume.startswith('.'):
                    locations.append({
                        'name': f"Volume: {volume}",
                        'path': volume_path,
                        'type': 'volume'
                    })
        
        return locations
    
    def _get_linux_locations(self) -> List[Dict[str, str]]:
        """Get all Linux locations to scan."""
        locations = []
        
        # User folders
        user_folders = [
            ("Desktop", os.path.join(self.user_home, "Desktop")),
            ("Downloads", os.path.join(self.user_home, "Downloads")),
            ("Documents", os.path.join(self.user_home, "Documents")),
            ("Pictures", os.path.join(self.user_home, "Pictures")),
            ("Music", os.path.join(self.user_home, "Music")),
            ("Videos", os.path.join(self.user_home, "Videos")),
        ]
        
        for name, path in user_folders:
            if os.path.exists(path):
                locations.append({
                    'name': name,
                    'path': path,
                    'type': 'user_folder'
                })
        
        # Get mounted drives (simplified)
        media_paths = ['/media', '/mnt']
        for media_path in media_paths:
            if os.path.exists(media_path):
                for item in os.listdir(media_path):
                    item_path = os.path.join(media_path, item)
                    if os.path.isdir(item_path) and not item.startswith('.'):
                        locations.append({
                            'name': f"Drive: {item}",
                            'path': item_path,
                            'type': 'mount'
                        })
        
        return locations
    
    def scan_location(self, location_path: str) -> Tuple[List[str], List[str]]:
        """
        Scan a location for files and folders.
        Returns (files, folders)
        """
        files = []
        folders = []
        
        try:
            for item in os.listdir(location_path):
                item_path = os.path.join(location_path, item)
                try:
                    if os.path.isfile(item_path):
                        files.append(item_path)
                    elif os.path.isdir(item_path):
                        folders.append(item_path)
                except:
                    continue
        except:
            pass  # Skip locations we can't access
            
        return files, folders