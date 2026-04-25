#!/usr/bin/env python
"""
Simple One-Click File Organizer
Run this script to organize ALL your files automatically
"""

import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    try:
        from src.gui.simple_gui import main
        print("=" * 60)
        print("📦 AUTO FILE ORGANIZER")
        print("=" * 60)
        print("\nThis tool will scan your entire system and organize")
        print("all files into one organized folder structure.")
        print("\nLocations that will be scanned:")
        print("  • Desktop, Downloads, Documents")
        print("  • Pictures, Music, Videos")
        print("  • All drives (C:, D:, etc.)")
        print("\nFiles will be moved to: ~/OrganizedFiles/")
        print("\n" + "=" * 60)
        print("Press Enter to continue or Ctrl+C to cancel...")
        input()
        
        main()
        
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        input("\nPress Enter to exit...")