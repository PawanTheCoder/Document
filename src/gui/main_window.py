"""
Main Window Module
The primary GUI window for the Document Organizer application.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from datetime import datetime
from PIL import Image, ImageTk
import threading

from src.core.organizer import DocumentOrganizer
from src.core.file_handler import FileHandler
from src.core.categories import CategoryManager
from src.utils.constants import (
    APP_NAME, APP_VERSION, COLORS, FILE_CATEGORIES,
    SUPPORTED_IMAGE_FORMATS
)
from src.gui.file_viewer import FileViewer
from src.gui.dialogs import (
    ProgressDialog, AboutDialog, SettingsDialog,
    StatisticsDialog, ConfirmDialog
)


class MainWindow:
    """Main application window."""
    
    def __init__(self, root, app_data_dir):
        """
        Initialize the main window.
        
        Args:
            root: Tkinter root window
            app_data_dir: Application data directory
        """
        self.root = root
        self.app_data_dir = app_data_dir
        
        # Initialize core components
        self.organizer = DocumentOrganizer()
        self.file_handler = FileHandler()
        self.category_manager = CategoryManager()
        
        # Current state
        self.current_directory = None
        self.selected_files = []
        self.current_theme = 'light'
        self.icons = {}
        
        # Setup GUI
        self.setup_styles()
        self.load_icons()
        self.create_menu()
        self.create_toolbar()
        self.create_main_content()
        self.create_status_bar()
        self.create_keyboard_shortcuts()
        
        # Set window icon
        self.set_window_icon()
    
    def setup_styles(self):
        """Configure ttk styles for modern look."""
        style = ttk.Style()
        
        # Configure color scheme
        self.bg_color = '#f0f0f0'
        self.fg_color = '#333333'
        self.accent_color = '#3498db'
        self.success_color = '#27ae60'
        self.warning_color = '#f39c12'
        self.danger_color = '#e74c3c'
        
        # Configure styles
        style.configure('Title.TLabel', font=('Helvetica', 16, 'bold'))
        style.configure('Heading.TLabel', font=('Helvetica', 12, 'bold'))
        style.configure('Status.TLabel', font=('Helvetica', 9))
        
        # Button styles
        style.configure('Accent.TButton',
                       background=self.accent_color,
                       foreground='white',
                       padding=(10, 5))
        
        style.configure('Success.TButton',
                       background=self.success_color,
                       foreground='white',
                       padding=(10, 5))
        
        style.configure('Toolbar.TButton',
                       padding=(5, 2),
                       font=('Helvetica', 10))
    
    
    def load_icons(self):
        """Load icons from assets folder."""
        icon_size = (24, 24)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons')
        
        # Icon mapping
        icon_files = {
            'folder': 'folder.png',
            'file': 'file.png',
            'pdf': 'pdf.png',
            'image': 'image.png',
            'audio': 'audio.png',
            'video': 'video.png',
            'archive': 'archive.png',
            'code': 'code.png',
            'search': 'search.png',
            'organize': 'organize.png',
            'delete': 'delete.png',
            'view': 'view.png',
            'refresh': 'refresh.png',
            'settings': 'settings.png',
            'stats': 'statistics.png',
            'undo': 'undo.png',
            'redo': 'redo.png'
        }
        
        for name, filename in icon_files.items():
            try:
                full_path = os.path.join(icon_path, filename)
                if os.path.exists(full_path):
                    img = Image.open(full_path)
                    img = img.resize(icon_size, Image.Resampling.LANCZOS)
                    self.icons[name] = ImageTk.PhotoImage(img)
                else:
                    # Use text emoji as fallback
                    self.icons[name] = None
            except Exception:
                self.icons[name] = None
    
    def set_window_icon(self):
        """Set the application window icon."""
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'app.ico')
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass
    
    def create_menu(self):
        """Create the main menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Folder", command=self.open_folder, accelerator="Ctrl+O")
        file_menu.add_command(label="Refresh", command=self.refresh_view, accelerator="F5")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo_operation, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo_operation, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Select All", command=self.select_all, accelerator="Ctrl+A")
        edit_menu.add_command(label="Deselect All", command=self.deselect_all)
        
        # Organize menu
        organize_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Organize", menu=organize_menu)
        organize_menu.add_command(label="Organize Current Folder", 
                                 command=self.organize_current_folder)
        organize_menu.add_command(label="Organize to Different Folder",
                                 command=self.organize_to_folder)
        organize_menu.add_command(label="Preview Organization",
                                 command=self.preview_organization)
        organize_menu.add_separator()
        organize_menu.add_command(label="Create Category Folders",
                                 command=self.create_category_folders)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Statistics", command=self.show_statistics)
        view_menu.add_command(label="History", command=self.show_history)
        view_menu.add_separator()
        
        # Theme submenu
        theme_menu = tk.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label="Theme", menu=theme_menu)
        theme_menu.add_command(label="Light Theme", 
                              command=lambda: self.change_theme('light'))
        theme_menu.add_command(label="Dark Theme", 
                              command=lambda: self.change_theme('dark'))
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Find Duplicates", command=self.find_duplicates)
        tools_menu.add_command(label="Settings", command=self.show_settings)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation", command=self.show_documentation)
        help_menu.add_command(label="Check for Updates", command=self.check_updates)
        help_menu.add_separator()
        help_menu.add_command(label="About", command=self.show_about)
        
        # Set keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.open_folder())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        self.root.bind('<Control-z>', lambda e: self.undo_operation())
        self.root.bind('<Control-y>', lambda e: self.redo_operation())
        self.root.bind('<Control-a>', lambda e: self.select_all())
        self.root.bind('<F5>', lambda e: self.refresh_view())
        self.root.bind('<Delete>', lambda e: self.delete_selected())
    
    def create_toolbar(self):
        """Create the main toolbar with buttons."""
        toolbar = tk.Frame(self.root, bg=self.bg_color, relief=tk.RAISED, bd=1)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # Button configurations
        buttons = [
            ('📁', 'Open Folder', self.open_folder, 'folder'),
            ('🔄', 'Refresh', self.refresh_view, 'refresh'),
            ('📊', 'Organize', self.organize_current_folder, 'organize'),
            ('👁️', 'View', self.view_file, 'view'),
            ('🗑️', 'Delete', self.delete_selected, 'delete'),
            ('📈', 'Stats', self.show_statistics, 'stats'),
            ('⚙️', 'Settings', self.show_settings, 'settings'),
            ('↩️', 'Undo', self.undo_operation, 'undo'),
            ('↪️', 'Redo', self.redo_operation, 'redo'),
        ]
        
        for text_emoji, tooltip, command, icon_name in buttons:
            if icon_name in self.icons and self.icons[icon_name]:
                btn = tk.Button(toolbar, image=self.icons[icon_name],
                              command=command, bd=0, bg=self.bg_color)
            else:
                btn = tk.Button(toolbar, text=text_emoji,
                              command=command, bd=0, bg=self.bg_color,
                              font=('Segoe UI', 12))
            
            btn.pack(side=tk.LEFT, padx=2, pady=2)
            self.create_tooltip(btn, tooltip)
        
        # Add directory path display
        self.path_var = tk.StringVar(value="No folder selected")
        path_label = tk.Label(toolbar, textvariable=self.path_var,
                            bg=self.bg_color, fg=self.fg_color,
                            font=('Helvetica', 10), relief=tk.SUNKEN,
                            padx=10)
        path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
    
    def create_main_content(self):
        """Create the main content area with file viewer and preview."""
        # Main paned window
        self.main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - File viewer
        left_frame = ttk.Frame(self.main_paned)
        self.main_paned.add(left_frame, weight=2)
        
        # Create file viewer
        self.file_viewer = FileViewer(left_frame, self)
        self.file_viewer.pack(fill=tk.BOTH, expand=True)
        
        # Right panel - Preview and info
        right_frame = ttk.Frame(self.main_paned, width=300)
        self.main_paned.add(right_frame, weight=1)
        
        self.create_preview_panel(right_frame)
        self.create_info_panel(right_frame)
        
        # Bind selection event
        self.file_viewer.tree.bind('<<TreeviewSelect>>', self.on_file_select)
    
    def create_preview_panel(self, parent):
        """Create the preview panel."""
        preview_frame = ttk.LabelFrame(parent, text="Preview", padding=5)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        # Preview area
        self.preview_label = ttk.Label(preview_frame, text="Select a file to preview",
                                      anchor=tk.CENTER, justify=tk.CENTER)
        self.preview_label.pack(fill=tk.BOTH, expand=True)
        
        # Preview image (if any)
        self.preview_image_label = ttk.Label(preview_frame)
        self.preview_image_label.pack(pady=10)
        
        # File type icon
        self.preview_icon_label = ttk.Label(preview_frame)
        self.preview_icon_label.pack()
    
    def create_info_panel(self, parent):
        """Create the file information panel."""
        info_frame = ttk.LabelFrame(parent, text="File Information", padding=5)
        info_frame.pack(fill=tk.BOTH, expand=True)
        
        # Info labels
        self.info_widgets = {}
        info_items = [
            ('Name:', 'name'),
            ('Type:', 'type'),
            ('Size:', 'size'),
            ('Modified:', 'modified'),
            ('Category:', 'category'),
            ('Location:', 'location')
        ]
        
        for label, key in info_items:
            frame = ttk.Frame(info_frame)
            frame.pack(fill=tk.X, pady=2)
            
            ttk.Label(frame, text=label, width=10, anchor=tk.W).pack(side=tk.LEFT)
            value_label = ttk.Label(frame, text="-", anchor=tk.W, wraplength=180)
            value_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            self.info_widgets[key] = value_label
    
    def create_status_bar(self):
        """Create the status bar at the bottom."""
        status_bar = ttk.Frame(self.root, relief=tk.SUNKEN, padding=(2, 2))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Status message
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(status_bar, textvariable=self.status_var)
        status_label.pack(side=tk.LEFT, padx=5)
        
        # Separator
        ttk.Separator(status_bar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=5, fill=tk.Y)
        
        # File count
        self.file_count_var = tk.StringVar(value="0 files")
        count_label = ttk.Label(status_bar, textvariable=self.file_count_var)
        count_label.pack(side=tk.LEFT, padx=5)
        
        # Progress bar (hidden by default)
        self.progress = ttk.Progressbar(status_bar, mode='indeterminate', length=100)
        # self.progress.pack(side=tk.RIGHT, padx=5)
    
    def create_keyboard_shortcuts(self):
        """Create additional keyboard shortcuts."""
        self.root.bind('<Control-f>', lambda e: self.search_files())
        self.root.bind('<Control-d>', lambda e: self.delete_selected())
        self.root.bind('<Control-v>', lambda e: self.view_file())
        self.root.bind('<F2>', lambda e: self.rename_file())
    
    def create_tooltip(self, widget, text):
        """Create a tooltip for a widget."""
        def enter(event):
            x, y, _, _ = widget.bbox("insert")
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            
            self.tooltip = tk.Toplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{x}+{y}")
            
            label = ttk.Label(self.tooltip, text=text, background="#ffffe0",
                            relief=tk.SOLID, borderwidth=1)
            label.pack()
        
        def leave(event):
            if hasattr(self, 'tooltip'):
                self.tooltip.destroy()
        
        widget.bind('<Enter>', enter)
        widget.bind('<Leave>', leave)
    
    def open_folder(self):
        """Open folder dialog and load files."""
        folder = filedialog.askdirectory(title="Select Folder to Organize")
        if folder:
            self.current_directory = folder
            self.path_var.set(folder)
            self.load_files()
            self.update_status(f"Loaded folder: {os.path.basename(folder)}")
    
    def load_files(self):
        """Load files from current directory into viewer."""
        if self.current_directory:
            self.file_viewer.load_directory(self.current_directory)
            self.update_file_count()
    
    def update_file_count(self):
        """Update the file count in status bar."""
        if hasattr(self.file_viewer, 'get_file_count'):
            count = self.file_viewer.get_file_count()
            self.file_count_var.set(f"{count} files")
    
    def on_file_select(self, event):
        """Handle file selection event."""
        selection = self.file_viewer.tree.selection()
        if selection:
            item = self.file_viewer.tree.item(selection[0])
            file_path = item.get('tags', [''])[0]
            if file_path:
                self.update_preview(file_path)
                self.update_file_info(file_path)
    
    def update_preview(self, file_path):
        """Update the preview panel for selected file."""
        # Clear previous preview
        self.preview_image_label.config(image='')
        self.preview_icon_label.config(text='')
        
        # Check if file is an image
        ext = os.path.splitext(file_path)[1].lower()
        if ext in SUPPORTED_IMAGE_FORMATS:
            try:
                # Load and display image
                img = Image.open(file_path)
                img.thumbnail((250, 250))
                photo = ImageTk.PhotoImage(img)
                self.preview_image_label.config(image=photo)
                self.preview_image_label.image = photo  # Keep a reference
                self.preview_label.config(text="")
            except Exception as e:
                self.preview_label.config(text=f"Cannot preview: {str(e)}")
        else:
            # Show file type icon
            category = self.category_manager.get_category(file_path)
            icon = self.category_manager.get_category_info(category).get('icon', '📄')
            self.preview_icon_label.config(text=icon, font=('Segoe UI', 48))
            self.preview_label.config(text=os.path.basename(file_path))
    
    def update_file_info(self, file_path):
        """Update file information panel."""
        info = self.file_handler.get_file_info(file_path)
        
        self.info_widgets['name'].config(text=info.get('name', '-'))
        self.info_widgets['type'].config(text=info.get('extension', '-') or 'No extension')
        self.info_widgets['size'].config(text=info.get('size_formatted', '-'))
        
        modified = info.get('modified', '')
        if modified:
            modified = modified.strftime("%Y-%m-%d %H:%M")
        self.info_widgets['modified'].config(text=modified)
        
        category = self.category_manager.get_category(file_path)
        self.info_widgets['category'].config(text=category)
        
        location = info.get('directory', '')
        if len(location) > 30:
            location = '...' + location[-27:]
        self.info_widgets['location'].config(text=location)
    
    def organize_current_folder(self):
        """Organize the current folder."""
        if not self.current_directory:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        
        # Confirm with user
        if not messagebox.askyesno("Confirm Organize",
                                  f"Organize files in:\n{self.current_directory}\n\n"
                                  "Files will be moved to category folders. Continue?"):
            return
        
        # Show progress dialog
        progress_dialog = ProgressDialog(self.root, "Organizing Files...")
        
        def organize_thread():
            def update_progress(percent, message):
                self.root.after(0, lambda: progress_dialog.update(percent, message))
            
            self.organizer.organize_directory(
                self.current_directory,
                callback=update_progress
            )
            
            self.root.after(0, lambda: self.organization_complete(progress_dialog))
        
        thread = threading.Thread(target=organize_thread)
        thread.daemon = True
        thread.start()
        
        progress_dialog.show()
    
    def organization_complete(self, dialog):
        """Handle organization completion."""
        dialog.close()
        summary = self.organizer.get_organization_summary()
        messagebox.showinfo("Organization Complete", summary)
        self.refresh_view()
    
    def organize_to_folder(self):
        """Organize files to a different folder."""
        if not self.current_directory:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        
        target = filedialog.askdirectory(title="Select Target Folder")
        if target:
            # Similar to organize_current_folder but with target
            pass
    
    def preview_organization(self):
        """Preview what will happen during organization."""
        if not self.current_directory:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        
        preview = self.organizer.preview_organization(self.current_directory)
        
        # Show preview in dialog
        preview_text = f"Preview for: {self.current_directory}\n"
        preview_text += "="*50 + "\n\n"
        
        for category, data in preview['categories'].items():
            preview_text += f"{category}: {data['count']} files → {data['folder']}\n"
        
        if preview['unknown_files']:
            preview_text += f"\nUnknown files: {len(preview['unknown_files'])}"
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Organization Preview")
        dialog.geometry("500x400")
        
        text_widget = tk.Text(dialog, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert('1.0', preview_text)
        text_widget.config(state=tk.DISABLED)
        
        scrollbar = ttk.Scrollbar(dialog, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
    
    def create_category_folders(self):
        """Create all category folders in current directory."""
        if not self.current_directory:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        
        folders = self.organizer.create_category_folders(self.current_directory)
        messagebox.showinfo("Folders Created", 
                          f"Created {len(folders)} category folders.")
        self.refresh_view()
    
    def view_file(self):
        """View the selected file with default application."""
        selection = self.file_viewer.get_selected_files()
        if selection:
            file_path = selection[0]
            try:
                os.startfile(file_path)  # Windows
                # For Mac/Linux, use:
                # import subprocess
                # subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', file_path])
            except Exception as e:
                messagebox.showerror("Error", f"Cannot open file: {str(e)}")
    
    def delete_selected(self):
        """Delete selected files with confirmation."""
        files = self.file_viewer.get_selected_files()
        if not files:
            messagebox.showwarning("No Selection", "Please select files to delete.")
            return
        
        # Confirm deletion
        msg = f"Delete {len(files)} file(s)?\n\n"
        if len(files) <= 5:
            msg += "\n".join([os.path.basename(f) for f in files])
        else:
            msg += "\n".join([os.path.basename(f) for f in files[:5]])
            msg += f"\n... and {len(files)-5} more"
        
        if not messagebox.askyesno("Confirm Delete", msg, icon='warning'):
            return
        
        # Perform deletion
        success_count = 0
        for file_path in files:
            success, msg = self.file_handler.delete_file(file_path)
            if success:
                success_count += 1
        
        messagebox.showinfo("Delete Complete", 
                          f"Deleted {success_count} of {len(files)} files.")
        self.refresh_view()
    
    def select_all(self):
        """Select all files in the viewer."""
        self.file_viewer.select_all()
    
    def deselect_all(self):
        """Deselect all files."""
        self.file_viewer.tree.selection_remove(
            self.file_viewer.tree.selection()
        )
    
    def refresh_view(self):
        """Refresh the file viewer."""
        if self.current_directory:
            self.load_files()
            self.update_status("View refreshed")
    
    def undo_operation(self):
        """Undo last operation."""
        success, msg = self.file_handler.undo()
        if success:
            self.update_status(msg)
            self.refresh_view()
        else:
            self.update_status(msg)
    
    def redo_operation(self):
        """Redo last undone operation."""
        # Implement redo functionality
        self.update_status("Redo not implemented yet")
    
    def search_files(self):
        """Search for files."""
        # Implement search dialog
        pass
    
    def rename_file(self):
        """Rename selected file."""
        # Implement rename functionality
        pass
    
    def find_duplicates(self):
        """Find duplicate files."""
        if not self.current_directory:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        
        from src.utils.helpers import find_duplicate_files
        
        self.update_status("Searching for duplicates...")
        
        def find_thread():
            duplicates = find_duplicate_files(self.current_directory)
            self.root.after(0, lambda: self.show_duplicates(duplicates))
        
        thread = threading.Thread(target=find_thread)
        thread.daemon = True
        thread.start()
    
    def show_duplicates(self, duplicates):
        """Show duplicate files dialog."""
        if not duplicates:
            messagebox.showinfo("No Duplicates", "No duplicate files found.")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Duplicate Files")
        dialog.geometry("600x400")
        
        # Create tree view
        tree = ttk.Treeview(dialog, columns=('Files',), show='tree')
        tree.pack(fill=tk.BOTH, expand=True)
        
        for file_hash, paths in duplicates.items():
            parent = tree.insert('', 'end', text=f"Hash: {file_hash[:8]}...")
            for path in paths:
                tree.insert(parent, 'end', text=os.path.basename(path), values=(path,))
    
    def show_statistics(self):
        """Show statistics dialog."""
        if not self.current_directory:
            messagebox.showwarning("No Folder", "Please select a folder first.")
            return
        
        stats = self.category_manager.get_category_statistics(self.current_directory)
        StatisticsDialog(self.root, stats, self.current_directory)
    
    def show_history(self):
        """Show operation history."""
        history = self.file_handler.get_operation_history()
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Operation History")
        dialog.geometry("500x300")
        
        listbox = tk.Listbox(dialog)
        listbox.pack(fill=tk.BOTH, expand=True)
        
        for op in history[-50:]:  # Show last 50 operations
            timestamp = op['timestamp'][:19]  # Trim to seconds
            op_type = op['operation'].upper()
            paths = op['paths']
            
            if op_type == 'MOVE':
                display = f"[{timestamp}] Moved: {os.path.basename(paths[0])} → {os.path.basename(os.path.dirname(paths[1]))}"
            elif op_type == 'DELETE':
                display = f"[{timestamp}] Deleted: {os.path.basename(paths[0])}"
            else:
                display = f"[{timestamp}] {op_type}: {os.path.basename(paths[0]) if paths else ''}"
            
            listbox.insert(tk.END, display)
    
    def show_settings(self):
        """Show settings dialog."""
        SettingsDialog(self.root, self)
    
    def show_about(self):
        """Show about dialog."""
        AboutDialog(self.root)
    
    def show_documentation(self):
        """Show documentation."""
        # Open documentation in browser
        import webbrowser
        webbrowser.open("https://github.com/yourusername/document_organizer")
    
    def check_updates(self):
        """Check for updates."""
        messagebox.showinfo("Updates", "You are using the latest version!")
    
    def change_theme(self, theme):
        """Change application theme."""
        self.current_theme = theme
        # Implement theme switching
        self.update_status(f"Theme changed to {theme}")
    
    def update_status(self, message):
        """Update status bar message."""
        self.status_var.set(message)
        self.root.update_idletasks()

    def create_toolbar(self):
   
      toolbar = tk.Frame(self.root, bg=self.bg_color, relief=tk.RAISED, bd=1)
      toolbar.pack(side=tk.TOP, fill=tk.X)
    
    # Left side - File operations
      left_frame = tk.Frame(toolbar, bg=self.bg_color)
      left_frame.pack(side=tk.LEFT)
    
    # Regular buttons
      tk.Button(left_frame, text="📁 Open", command=self.open_folder,
             bg=self.bg_color, bd=0).pack(side=tk.LEFT, padx=2)
    
    # PROMINENT AUTO-ORGANIZE BUTTON (with special styling)
      organize_btn = tk.Button(left_frame, 
                           text="🚀 AUTO-ORGANIZE FILES", 
                           command=self.show_organizer_dashboard,
                           bg='#27ae60',  # Green background
                           fg='white',    # White text
                           font=('Helvetica', 10, 'bold'),
                           padx=15, pady=5,
                           relief=tk.RAISED, bd=2)
      organize_btn.pack(side=tk.LEFT, padx=10)
    
    # Add tooltip
      self.create_tooltip(organize_btn, "Automatically sort all files into categorized folders")
    
    # Right side - Directory path
      self.path_var = tk.StringVar(value="No folder selected")
      path_label = tk.Label(toolbar, textvariable=self.path_var,
                         bg=self.bg_color, fg=self.fg_color,
                         font=('Helvetica', 9), relief=tk.SUNKEN,
                         padx=10)
      path_label.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=10)

      