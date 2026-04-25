"""
File Viewer Module
Displays and manages the file tree view.
"""

import tkinter as tk
from tkinter import ttk
import os
from datetime import datetime
from pathlib import Path

from src.core.categories import CategoryManager
from src.utils.helpers import human_readable_size, natural_sort_key


class FileViewer(ttk.Frame):
    """File tree viewer component."""
    
    def __init__(self, parent, main_window):
        """
        Initialize the file viewer.
        
        Args:
            parent: Parent widget
            main_window: Reference to main window
        """
        super().__init__(parent)
        self.parent = parent
        self.main_window = main_window
        self.category_manager = CategoryManager()
        
        self.current_directory = None
        self.file_items = {}
        
        self.create_widgets()
        self.setup_bindings()
    
    def create_widgets(self):
        """Create the tree view and scrollbars."""
        # Create toolbar
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        # View mode buttons
        ttk.Button(toolbar, text="📋 List", 
                  command=lambda: self.change_view('list')).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📊 Details", 
                  command=lambda: self.change_view('details')).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🖼️ Icons", 
                  command=lambda: self.change_view('icons')).pack(side=tk.LEFT, padx=2)
        
        # Search entry
        ttk.Label(toolbar, text="🔍").pack(side=tk.LEFT, padx=(20, 2))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search)
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=2)
        
        # Clear search button
        ttk.Button(toolbar, text="✖", width=2, 
                  command=self.clear_search).pack(side=tk.LEFT)
        
        # Create tree frame
        tree_frame = ttk.Frame(self)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview
        self.tree = ttk.Treeview(tree_frame, 
                                 columns=('Type', 'Size', 'Modified', 'Category'),
                                 selectmode='extended')
        
        # Define headings
        self.tree.heading('#0', text='Name', anchor=tk.W)
        self.tree.heading('Type', text='Type', anchor=tk.W)
        self.tree.heading('Size', text='Size', anchor=tk.W)
        self.tree.heading('Modified', text='Modified', anchor=tk.W)
        self.tree.heading('Category', text='Category', anchor=tk.W)
        
        # Configure columns
        self.tree.column('#0', width=300, minwidth=200, stretch=True)
        self.tree.column('Type', width=80, minwidth=60, stretch=False)
        self.tree.column('Size', width=100, minwidth=80, stretch=False)
        self.tree.column('Modified', width=150, minwidth=120, stretch=False)
        self.tree.column('Category', width=120, minwidth=100, stretch=False)
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, 
                                   command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL,
                                   command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=v_scrollbar.set,
                           xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Configure tags for different file types
        self.tree.tag_configure('pdf', background='#fff0f0')
        self.tree.tag_configure('image', background='#f0fff0')
        self.tree.tag_configure('audio', background='#f0f0ff')
        self.tree.tag_configure('video', background='#fff0ff')
        self.tree.tag_configure('archive', background='#fffff0')
        self.tree.tag_configure('code', background='#f0ffff')
        self.tree.tag_configure('hidden', foreground='#888888')
    
    def setup_bindings(self):
        """Setup event bindings."""
        self.tree.bind('<Double-Button-1>', self.on_double_click)
        self.tree.bind('<Return>', self.on_enter)
        self.tree.bind('<Menu>', self.show_context_menu)
        self.tree.bind('<Button-3>', self.show_context_menu)
    
    def load_directory(self, directory):
        """Load files from directory into tree."""
        self.current_directory = directory
        self.clear()
        
        try:
            # Get all files
            files = []
            for filename in os.listdir(directory):
                file_path = os.path.join(directory, filename)
                if os.path.isfile(file_path):
                    files.append(file_path)
            
            # Sort files naturally
            files.sort(key=lambda x: natural_sort_key(os.path.basename(x)))
            
            # Add to tree
            for file_path in files:
                self.add_file(file_path)
                
        except PermissionError:
            self.main_window.update_status(f"Permission denied: {directory}")
        except Exception as e:
            self.main_window.update_status(f"Error loading directory: {str(e)}")
    
    def add_file(self, file_path):
        """Add a single file to the tree."""
        filename = os.path.basename(file_path)
        
        # Get file info
        try:
            stat = os.stat(file_path)
            size = human_readable_size(stat.st_size)
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
            ext = Path(file_path).suffix.lower() or 'Unknown'
            category = self.category_manager.get_category(file_path)
            
            # Determine icon based on category
            icon = self.category_manager.get_category_info(category).get('icon', '📄')
            
            # Insert into tree
            item_id = self.tree.insert('', 'end',
                                      text=f"{icon} {filename}",
                                      values=(ext, size, modified, category),
                                      tags=(category.lower(), file_path))
            
            # Store reference
            self.file_items[file_path] = item_id
            
            # Apply hidden tag if applicable
            if filename.startswith('.'):
                self.tree.item(item_id, tags=('hidden', file_path))
                
        except Exception as e:
            print(f"Error adding file {file_path}: {e}")
    
    def clear(self):
        """Clear all items from tree."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.file_items.clear()
    
    def get_selected_files(self):
        """Get list of selected file paths."""
        selected = []
        for item in self.tree.selection():
            tags = self.tree.item(item, 'tags')
            if tags and len(tags) > 0:
                # Last tag is the file path
                file_path = tags[-1]
                if file_path and os.path.exists(file_path):
                    selected.append(file_path)
        return selected
    
    def select_all(self):
        """Select all items."""
        self.tree.selection_set(self.tree.get_children())
    
    def on_double_click(self, event):
        """Handle double click event."""
        self.main_window.view_file()
    
    def on_enter(self, event):
        """Handle Enter key press."""
        self.main_window.view_file()
    
    def on_search(self, *args):
        """Handle search input."""
        search_term = self.search_var.get().lower()
        
        for item in self.tree.get_children():
            text = self.tree.item(item, 'text').lower()
            if search_term in text:
                self.tree.selection_add(item)
                self.tree.see(item)
            else:
                self.tree.selection_remove(item)
    
    def clear_search(self):
        """Clear search field."""
        self.search_var.set("")
        self.tree.selection_remove(self.tree.selection())
    
    def change_view(self, view_mode):
        """Change the view mode."""
        if view_mode == 'list':
            self.tree['show'] = 'tree'
        elif view_mode == 'details':
            self.tree['show'] = 'tree headings'
        elif view_mode == 'icons':
            # Simplified icon view
            self.tree['show'] = 'tree'
    
    def show_context_menu(self, event):
        """Show context menu on right click."""
        # Select item under cursor
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
        
        # Create context menu
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Open", command=self.main_window.view_file)
        menu.add_command(label="Open With...", command=self.open_with)
        menu.add_separator()
        menu.add_command(label="Rename", command=self.main_window.rename_file)
        menu.add_command(label="Delete", command=self.main_window.delete_selected)
        menu.add_separator()
        menu.add_command(label="Copy Path", command=self.copy_path)
        menu.add_command(label="Show in Folder", command=self.show_in_folder)
        
        # Show menu
        menu.post(event.x_root, event.y_root)
    
    def open_with(self):
        """Open file with specific application."""
        # Implement open with dialog
        pass
    
    def copy_path(self):
        """Copy file path to clipboard."""
        files = self.get_selected_files()
        if files:
            self.clipboard_clear()
            self.clipboard_append(files[0])
            self.main_window.update_status("Path copied to clipboard")
    
    def show_in_folder(self):
        """Show file in containing folder."""
        files = self.get_selected_files()
        if files:
            file_path = files[0]
            folder = os.path.dirname(file_path)
            os.startfile(folder)  # Windows
    
    def get_file_count(self):
        """Get total number of files."""
        return len(self.file_items)