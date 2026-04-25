"""
Simple GUI for the Document Organizer
One-click solution to organize everything
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import os

from src.core.simple_organizer import SimpleOrganizer
from src.utils.helpers import human_readable_size


class SimpleOrganizerGUI:
    """Simple one-click GUI for organizing all files."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("📦 Auto File Organizer")
        self.root.geometry("700x600")
        self.root.resizable(False, False)
        
        # Center window
        self.center_window()
        
        # Initialize organizer
        self.organizer = SimpleOrganizer()
        self.is_organizing = False
        
        # Setup UI
        self.setup_ui()
        
    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        """Setup the user interface."""
        # Header
        header_frame = tk.Frame(self.root, bg='#27ae60', height=120)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, 
                text="📦 AUTO FILE ORGANIZER",
                bg='#27ae60', fg='white',
                font=('Helvetica', 24, 'bold')).pack(pady=20)
        
        tk.Label(header_frame,
                text="One click to organize ALL your files automatically",
                bg='#27ae60', fg='white',
                font=('Helvetica', 12)).pack()
        
        # Main content
        main_frame = tk.Frame(self.root, padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Info box
        info_frame = tk.LabelFrame(main_frame, 
                                   text="📋 What will happen",
                                   font=('Helvetica', 12, 'bold'),
                                   padx=15, pady=15)
        info_frame.pack(fill=tk.X, pady=10)
        
        info_text = """
• All your files will be scanned from:
  - Desktop, Downloads, Documents
  - Pictures, Music, Videos
  - All drives (C:, D:, etc.)
  - Mounted volumes

• Files will be organized into:
  - Documents (PDF, Word, Excel, PowerPoint)
  - Images (JPG, PNG, GIF, etc.)
  - Code (Python, JavaScript, HTML, etc.)
  - Executables (EXE, MSI, BAT)
  - And many more categories...

• All files will be moved to:
  ~/OrganizedFiles/

• Original folder structure is NOT preserved
• Duplicate files will be renamed
        """
        
        tk.Label(info_frame, text=info_text,
                justify=tk.LEFT, font=('Helvetica', 9)).pack()
        
        # Progress section
        progress_frame = tk.LabelFrame(main_frame,
                                       text="📊 Progress",
                                       font=('Helvetica', 12, 'bold'),
                                       padx=15, pady=15)
        progress_frame.pack(fill=tk.X, pady=10)
        
        self.progress_bar = ttk.Progressbar(progress_frame, 
                                           mode='determinate',
                                           length=500)
        self.progress_bar.pack(pady=5)
        
        self.status_label = tk.Label(progress_frame, 
                                     text="Ready to organize",
                                     font=('Helvetica', 9))
        self.status_label.pack()
        
        # Log area
        log_frame = tk.LabelFrame(main_frame,
                                  text="📝 Activity Log",
                                  font=('Helvetica', 12, 'bold'),
                                  padx=15, pady=15)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(log_frame,
                                                  height=8,
                                                  font=('Courier', 8))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Button frame
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.organize_btn = tk.Button(button_frame,
                                      text="🚀 START ORGANIZING EVERYTHING",
                                      command=self.start_organization,
                                      bg='#27ae60', fg='white',
                                      font=('Helvetica', 14, 'bold'),
                                      padx=30, pady=15,
                                      cursor='hand2')
        self.organize_btn.pack(side=tk.LEFT, padx=5)
        
        self.preview_btn = tk.Button(button_frame,
                                     text="👁️ Preview First",
                                     command=self.preview_scan,
                                     bg='#3498db', fg='white',
                                     font=('Helvetica', 12),
                                     padx=20, pady=10)
        self.preview_btn.pack(side=tk.LEFT, padx=5)
        
        # Stats at bottom
        self.stats_frame = tk.Frame(main_frame, relief=tk.SUNKEN, bd=1)
        self.stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_label = tk.Label(self.stats_frame,
                                    text="Ready to scan your system",
                                    font=('Helvetica', 9),
                                    pady=5)
        self.stats_label.pack()
    
    def log(self, message: str):
        """Add message to log."""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def update_progress(self, percent: float, status: str):
        """Update progress bar and status."""
        self.progress_bar['value'] = percent
        self.status_label.config(text=status)
        self.log(status)
        self.root.update()
    
    def preview_scan(self):
        """Preview what will be organized."""
        self.log("🔍 Scanning your system...")
        self.update_progress(10, "Scanning locations...")
        
        def scan_thread():
            locations = self.organizer.scanner.get_all_locations()
            total_files = 0
            total_size = 0
            
            self.root.after(0, lambda: self.log(f"\nFound {len(locations)} locations to scan:"))
            
            for loc in locations:
                self.root.after(0, lambda l=loc: self.log(f"  📁 {l['name']}: {l['path']}"))
                files, folders = self.organizer.scanner.scan_location(loc['path'])
                total_files += len(files)
                
                # Calculate size
                for f in files[:100]:  # Limit to first 100 for speed
                    try:
                        total_size += os.path.getsize(f)
                    except:
                        pass
            
            self.root.after(0, lambda: self.show_preview_results(total_files, total_size, locations))
        
        thread = threading.Thread(target=scan_thread)
        thread.daemon = True
        thread.start()
    
    def show_preview_results(self, total_files, total_size, locations):
        """Show preview results."""
        self.update_progress(100, "Scan complete!")
        
        message = f"""
╔════════════════════════════════════╗
║         PREVIEW RESULTS            ║
╚════════════════════════════════════╝

📍 Locations to scan: {len(locations)}
📄 Total files found: {total_files:,}
💾 Estimated total size: {human_readable_size(total_size)}

📁 Will create folders in:
   {self.organizer.organized_root}

Categories that will be created:
"""
        
        for category in FILE_CATEGORIES.keys():
            message += f"\n   • {category}"
        
        message += "\n\n⚠️  This will MOVE files from their original locations!"
        
        messagebox.showinfo("Preview Complete", message)
    
    def start_organization(self):
        """Start the organization process."""
        if self.is_organizing:
            return
        
        # Confirm with user
        result = messagebox.askyesno(
            "⚠️  IMPORTANT WARNING",
            "This will MOVE all your files from:\n"
            "• Desktop\n"
            "• Downloads\n"
            "• Documents\n"
            "• All Drives\n\n"
            "Files will be organized into ~/OrganizedFiles/\n\n"
            "This action CANNOT be undone easily!\n\n"
            "Do you want to continue?",
            icon='warning'
        )
        
        if not result:
            return
        
        # Double confirm for safety
        result = messagebox.askyesno(
            "FINAL CONFIRMATION",
            "Are you ABSOLUTELY sure?\n\n"
            "This will reorganize your entire file system!",
            icon='warning'
        )
        
        if not result:
            return
        
        self.is_organizing = True
        self.organize_btn.config(state=tk.DISABLED, text="⏳ ORGANIZING...")
        self.preview_btn.config(state=tk.DISABLED)
        
        self.log("=" * 50)
        self.log("🚀 STARTING ORGANIZATION")
        self.log("=" * 50)
        
        def organize_thread():
            try:
                stats = self.organizer.organize_all_files(
                    callback=self.update_progress
                )
                
                self.root.after(0, lambda: self.organization_complete(stats))
                
            except Exception as e:
                self.root.after(0, lambda: self.organization_error(str(e)))
        
        thread = threading.Thread(target=organize_thread)
        thread.daemon = True
        thread.start()
    
    def organization_complete(self, stats):
        """Handle organization completion."""
        self.is_organizing = False
        self.organize_btn.config(state=tk.NORMAL, text="🚀 START ORGANIZING EVERYTHING")
        self.preview_btn.config(state=tk.NORMAL)
        
        self.log("=" * 50)
        self.log("✅ ORGANIZATION COMPLETE!")
        self.log("=" * 50)
        
        # Show summary
        summary = self.organizer.get_summary()
        self.log("\n" + summary)
        
        # Update stats label
        self.stats_label.config(
            text=f"✅ Complete! Organized {stats['organized']} files into {len(stats['folders_created'])} folders"
        )
        
        # Show final message
        messagebox.showinfo(
            "Organization Complete",
            f"✅ Successfully organized {stats['organized']} files!\n\n"
            f"📁 Check your OrganizedFiles folder:\n{self.organizer.organized_root}"
        )
    
    def organization_error(self, error_msg):
        """Handle organization error."""
        self.is_organizing = False
        self.organize_btn.config(state=tk.NORMAL, text="🚀 START ORGANIZING EVERYTHING")
        self.preview_btn.config(state=tk.NORMAL)
        
        self.log(f"❌ ERROR: {error_msg}")
        messagebox.showerror("Error", f"Organization failed:\n\n{error_msg}")
    
    def run(self):
        """Run the application."""
        self.root.mainloop()


def main():
    """Main entry point."""
    app = SimpleOrganizerGUI()
    app.run()


if __name__ == "__main__":
    main()