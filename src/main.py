#!/usr/bin/env python
"""
Document Organizer Desktop Application
Main entry point for the application.
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.constants import APP_NAME, APP_VERSION, WINDOW_SIZE
from src.gui.main_window import MainWindow


def check_dependencies():
    """Check if all required dependencies are available."""
    missing = []
    
    # Check for optional dependencies
    try:
        from PIL import Image
    except ImportError:
        missing.append("Pillow (image previews will be disabled)")
    
    try:
        from send2trash import send2trash
    except ImportError:
        missing.append("send2trash (safe delete will be disabled)")
    
    try:
        from watchdog.observers import Observer
    except ImportError:
        missing.append("watchdog (folder monitoring will be disabled)")
    
    if missing:
        print("Optional dependencies missing:")
        for dep in missing:
            print(f"  - {dep}")
        print("\nInstall with: pip install pillow send2trash watchdog")
        print("Continuing with limited functionality...\n")


def setup_application():
    """Setup application environment."""
    # Create necessary directories
    from src.utils.helpers import ensure_directory
    from src.utils.constants import HOME_DIR
    
    # Create app data directory
    app_data_dir = os.path.join(HOME_DIR, f".{APP_NAME.lower().replace(' ', '_')}")
    ensure_directory(app_data_dir)
    
    return app_data_dir


def main():
    """Main application entry point."""
    try:
        # Check dependencies
        check_dependencies()
        
        # Setup application
        app_data_dir = setup_application()
        
        # Create root window
        root = tk.Tk()
        root.title(f"{APP_NAME} v{APP_VERSION}")
        root.geometry(WINDOW_SIZE)
        root.minsize(800, 600)
        
        # Set application icon (if available)
        try:
            icon_path = os.path.join(os.path.dirname(__file__), 'assets', 'icons', 'app.ico')
            if os.path.exists(icon_path):
                root.iconbitmap(icon_path)
        except Exception:
            pass  # Ignore icon errors
        
        # Center window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Create main application
        app = MainWindow(root, app_data_dir)
        
        # Handle window close event
        def on_closing():
            if app.organizer and app.organizer.is_organizing:
                if messagebox.askyesno("Confirm Exit", 
                                      "Organization is in progress. Are you sure you want to exit?"):
                    app.organizer.stop_organization()
                    root.destroy()
            else:
                root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Start application
        root.mainloop()
        
    except Exception as e:
        print(f"Fatal error: {e}")
        messagebox.showerror("Fatal Error", 
                            f"An unexpected error occurred:\n\n{str(e)}\n\nPlease check the logs.")
        sys.exit(1)


if __name__ == "__main__":
    main()