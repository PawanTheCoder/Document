"""
Dialog Modules
Custom dialog windows for the application.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import webbrowser
from datetime import datetime

from src.utils.constants import APP_NAME, APP_VERSION, COLORS


class ProgressDialog:
    """Progress dialog for long operations."""
    
    def __init__(self, parent, title="Progress"):
        """
        Initialize progress dialog.
        
        Args:
            parent: Parent window
            title: Dialog title
        """
        self.parent = parent
        self.title = title
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x150")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
        self.center_dialog()
        
        # Make dialog modal
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Create widgets
        self.create_widgets()
        
        self.closed = False
    
    def center_dialog(self):
        """Center dialog on parent."""
        self.dialog.update_idletasks()
        
        parent_x = self.parent.winfo_rootx()
        parent_y = self.parent.winfo_rooty()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        dialog_width = self.dialog.winfo_width()
        dialog_height = self.dialog.winfo_height()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create dialog widgets."""
        # Message label
        self.message_var = tk.StringVar(value="Processing...")
        message_label = ttk.Label(self.dialog, textvariable=self.message_var,
                                 font=('Helvetica', 10))
        message_label.pack(pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(self.dialog, mode='determinate',
                                       length=300)
        self.progress.pack(pady=10)
        
        # Percentage label
        self.percent_var = tk.StringVar(value="0%")
        percent_label = ttk.Label(self.dialog, textvariable=self.percent_var)
        percent_label.pack()
        
        # Cancel button
        self.cancel_btn = ttk.Button(self.dialog, text="Cancel",
                                    command=self.on_close)
        self.cancel_btn.pack(pady=10)
    
    def update(self, percent, message):
        """Update progress."""
        if not self.closed:
            self.progress['value'] = percent
            self.percent_var.set(f"{percent:.1f}%")
            self.message_var.set(message)
            self.dialog.update()
    
    def show(self):
        """Show the dialog."""
        self.dialog.deiconify()
        self.dialog.wait_window()
    
    def on_close(self):
        """Handle dialog close."""
        self.closed = True
        self.dialog.destroy()
    
    def close(self):
        """Close the dialog."""
        self.on_close()


class AboutDialog:
    """About dialog showing application information."""
    
    def __init__(self, parent):
        """Initialize about dialog."""
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"About {APP_NAME}")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        
        # Center dialog
        self.center_dialog()
        
        self.create_widgets()
    
    def center_dialog(self):
        """Center dialog on screen."""
        self.dialog.update_idletasks()
        
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create about dialog widgets."""
        # App name
        title_label = tk.Label(self.dialog, text=APP_NAME,
                              font=('Helvetica', 24, 'bold'),
                              fg=COLORS['primary'])
        title_label.pack(pady=20)
        
        # Version
        version_label = tk.Label(self.dialog, text=f"Version {APP_VERSION}",
                                font=('Helvetica', 12))
        version_label.pack()
        
        # Separator
        ttk.Separator(self.dialog, orient='horizontal').pack(fill='x', padx=40, pady=20)
        
        # Description
        description = """A powerful desktop application that automatically organizes your documents into categorized folders.
        
Features:
• Automatic document segregation
• File preview and viewing
• Safe file deletion
• Search functionality
• Statistics dashboard
• Duplicate file finder
• Cross-platform support"""
        
        desc_label = tk.Label(self.dialog, text=description,
                            justify=tk.LEFT, padx=40)
        desc_label.pack()
        
        # Separator
        ttk.Separator(self.dialog, orient='horizontal').pack(fill='x', padx=40, pady=20)
        
        # Copyright
        year = datetime.now().year
        copyright_label = tk.Label(self.dialog,
                                 text=f"© {year} Your Name. All rights reserved.",
                                 font=('Helvetica', 9),
                                 fg='gray')
        copyright_label.pack()
        
        # Website link
        link_label = tk.Label(self.dialog, text="Visit Website",
                            font=('Helvetica', 9, 'underline'),
                            fg='blue', cursor='hand2')
        link_label.pack(pady=5)
        link_label.bind('<Button-1>', lambda e: webbrowser.open("https://github.com"))
        
        # Close button
        ttk.Button(self.dialog, text="Close",
                  command=self.dialog.destroy).pack(pady=20)


class StatisticsDialog:
    """Statistics dialog showing file distribution."""
    
    def __init__(self, parent, stats, directory):
        """
        Initialize statistics dialog.
        
        Args:
            parent: Parent window
            stats: Category statistics dictionary
            directory: Directory being analyzed
        """
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("File Statistics")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        
        self.stats = stats
        self.directory = directory
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create statistics widgets."""
        # Header
        header_frame = ttk.Frame(self.dialog)
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Label(header_frame, text=f"Statistics for:",
                font=('Helvetica', 10)).pack(anchor=tk.W)
        ttk.Label(header_frame, text=os.path.basename(self.directory),
                font=('Helvetica', 12, 'bold')).pack(anchor=tk.W)
        
        # Total files
        total_files = sum(self.stats.values())
        total_frame = ttk.Frame(self.dialog)
        total_frame.pack(fill=tk.X, padx=20, pady=5)
        
        ttk.Label(total_frame, text=f"Total Files: {total_files}",
                font=('Helvetica', 14, 'bold')).pack()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Distribution tab
        dist_frame = ttk.Frame(notebook)
        notebook.add(dist_frame, text="Distribution")
        
        self.create_distribution_view(dist_frame)
        
        # Chart tab
        chart_frame = ttk.Frame(notebook)
        notebook.add(chart_frame, text="Chart")
        
        self.create_chart_view(chart_frame)
        
        # Close button
        ttk.Button(self.dialog, text="Close",
                  command=self.dialog.destroy).pack(pady=10)
    
    def create_distribution_view(self, parent):
        """Create distribution list view."""
        # Create treeview
        columns = ('Category', 'Count', 'Percentage')
        tree = ttk.Treeview(parent, columns=columns, show='headings')
        
        tree.heading('Category', text='Category')
        tree.heading('Count', text='Count')
        tree.heading('Percentage', text='Percentage')
        
        tree.column('Category', width=200)
        tree.column('Count', width=100, anchor='center')
        tree.column('Percentage', width=100, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')
        
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        
        # Add data
        total = sum(self.stats.values())
        for category, count in sorted(self.stats.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                percentage = (count / total) * 100 if total > 0 else 0
                tree.insert('', 'end', values=(category, count, f"{percentage:.1f}%"))
    
    def create_chart_view(self, parent):
        """Create simple ASCII chart."""
        chart_text = tk.Text(parent, wrap=tk.WORD, font=('Courier', 10))
        chart_text.pack(fill=tk.BOTH, expand=True)
        
        # Generate ASCII bar chart
        total = sum(self.stats.values())
        if total == 0:
            chart_text.insert('1.0', "No data to display")
            return
        
        max_count = max(self.stats.values())
        max_bar_length = 40
        
        chart_text.insert('1.0', "File Distribution Chart\n")
        chart_text.insert('end', "="*50 + "\n\n")
        
        for category, count in sorted(self.stats.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                percentage = (count / total) * 100
                bar_length = int((count / max_count) * max_bar_length)
                bar = "█" * bar_length
                
                line = f"{category:15} | {bar} {count} ({percentage:.1f}%)\n"
                chart_text.insert('end', line)
        
        chart_text.config(state=tk.DISABLED)


class ConfirmDialog:
    """Custom confirmation dialog."""
    
    def __init__(self, parent, title, message, callback=None):
        """
        Initialize confirmation dialog.
        
        Args:
            parent: Parent window
            title: Dialog title
            message: Confirmation message
            callback: Function to call with result (True/False)
        """
        self.result = False
        self.callback = callback
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
        self.center_dialog()
        
        self.create_widgets(message)
        
        self.dialog.wait_window()
    
    def center_dialog(self):
        """Center dialog on parent."""
        self.dialog.update_idletasks()
        
        parent_x = self.dialog.master.winfo_rootx()
        parent_y = self.dialog.master.winfo_rooty()
        parent_width = self.dialog.master.winfo_width()
        parent_height = self.dialog.master.winfo_height()
        
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
        
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self, message):
        """Create dialog widgets."""
        # Icon
        icon_label = tk.Label(self.dialog, text="❓", font=('Segoe UI', 48))
        icon_label.pack(pady=10)
        
        # Message
        msg_label = tk.Label(self.dialog, text=message,
                           wraplength=350, justify=tk.CENTER)
        msg_label.pack(pady=10)
        
        # Buttons
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Yes",
                  command=self.on_yes).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="No",
                  command=self.on_no).pack(side=tk.LEFT, padx=5)
    
    def on_yes(self):
        """Handle Yes button."""
        self.result = True
        if self.callback:
            self.callback(True)
        self.dialog.destroy()
    
    def on_no(self):
        """Handle No button."""
        self.result = False
        if self.callback:
            self.callback(False)
        self.dialog.destroy()


class SettingsDialog:
    """Settings dialog for application configuration."""
    
    def __init__(self, parent, main_window):
        """
        Initialize settings dialog.
        
        Args:
            parent: Parent window
            main_window: Reference to main window
        """
        self.parent = parent
        self.main_window = main_window
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create settings widgets."""
        # Create notebook for tabs
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # General settings tab
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="General")
        self.create_general_settings(general_frame)
        
        # Organization tab
        org_frame = ttk.Frame(notebook)
        notebook.add(org_frame, text="Organization")
        self.create_organization_settings(org_frame)
        
        # Appearance tab
        appearance_frame = ttk.Frame(notebook)
        notebook.add(appearance_frame, text="Appearance")
        self.create_appearance_settings(appearance_frame)
        
        # Buttons
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="Save",
                  command=self.save_settings).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel",
                  command=self.dialog.destroy).pack(side=tk.RIGHT, padx=5)
    
    def create_general_settings(self, parent):
        """Create general settings widgets."""
        # Startup option
        startup_var = tk.BooleanVar()
        ttk.Checkbutton(parent, text="Open last folder on startup",
                       variable=startup_var).pack(anchor=tk.W, pady=5)
        
        # Confirm on delete
        confirm_delete_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(parent, text="Confirm before deleting files",
                       variable=confirm_delete_var).pack(anchor=tk.W, pady=5)
        
        # Use recycle bin
        recycle_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(parent, text="Move deleted files to Recycle Bin",
                       variable=recycle_var).pack(anchor=tk.W, pady=5)
        
        # Save settings
        self.startup_var = startup_var
        self.confirm_delete_var = confirm_delete_var
        self.recycle_var = recycle_var
    
    def create_organization_settings(self, parent):
        """Create organization settings widgets."""
        # Create category folders
        create_folders_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(parent, text="Create category folders if they don't exist",
                       variable=create_folders_var).pack(anchor=tk.W, pady=5)
        
        # Handle duplicates
        ttk.Label(parent, text="When file name conflicts:").pack(anchor=tk.W, pady=5)
        
        duplicate_var = tk.StringVar(value="rename")
        ttk.Radiobutton(parent, text="Rename new file",
                       variable=duplicate_var, value="rename").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(parent, text="Overwrite existing",
                       variable=duplicate_var, value="overwrite").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(parent, text="Skip",
                       variable=duplicate_var, value="skip").pack(anchor=tk.W, padx=20)
        
        # Save settings
        self.create_folders_var = create_folders_var
        self.duplicate_var = duplicate_var
    
    def create_appearance_settings(self, parent):
        """Create appearance settings widgets."""
        # Theme selection
        ttk.Label(parent, text="Theme:").pack(anchor=tk.W, pady=5)
        
        theme_var = tk.StringVar(value=self.main_window.current_theme)
        ttk.Radiobutton(parent, text="Light",
                       variable=theme_var, value="light").pack(anchor=tk.W, padx=20)
        ttk.Radiobutton(parent, text="Dark",
                       variable=theme_var, value="dark").pack(anchor=tk.W, padx=20)
        
        # Font size
        ttk.Label(parent, text="Font size:").pack(anchor=tk.W, pady=5)
        font_size = ttk.Spinbox(parent, from_=8, to=16, width=5)
        font_size.set(10)
        font_size.pack(anchor=tk.W, padx=20)
        
        # Show preview
        preview_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(parent, text="Show file preview panel",
                       variable=preview_var).pack(anchor=tk.W, pady=5)
        
        # Save settings
        self.theme_var = theme_var
        self.font_size = font_size
        self.preview_var = preview_var
    
    def save_settings(self):
        """Save settings and close dialog."""
        # Apply theme
        if self.theme_var.get() != self.main_window.current_theme:
            self.main_window.change_theme(self.theme_var.get())
        
        # Save other settings (implement actual saving)
        self.dialog.destroy()
        messagebox.showinfo("Settings", "Settings saved successfully!")