#!/usr/bin/env python3
"""
Downloads Organizer
Will automatically organize files in downloads folder by type.
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

# Configuration
DOWNLOADS_PATH = Path.home() / "downloads"

# File type categories
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".odt", ".rtf"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z", ".bz2", ".xz"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".sh", ".json", ".xml", ".yaml", ".yml"],
    "Executables": [".exe", ".msi", ".deb", ".rpm", ".dmg", ".app"],
}


def get_category(file_extension):
    """Determine which category a file belongs to based on its extension."""
    file_extension = file_extension.lower()
    
    for category, extensions in FILE_CATEGORIES.items():
        if file_extension in extensions:
            return category
    
    return "Other"


def create_category_folders():
    """Create folders for each category if they don't exist."""
    for category in FILE_CATEGORIES.keys():
        folder_path = DOWNLOADS_PATH / category
        folder_path.mkdir(exist_ok=True)
    
    # Create "Other" folder
    (DOWNLOADS_PATH / "Other").mkdir(exist_ok=True)


def organize_files(dry_run=False):
    """
    Organize files in downloads folder.
    
    Args:
        dry_run: If True, only show what would be done without moving files
    """
    if not DOWNLOADS_PATH.exists():
        print(f"❌ Downloads folder not found: {DOWNLOADS_PATH}")
        return
    
    # Create category folders
    if not dry_run:
        create_category_folders()
    
    # Get all files (not directories)
    files = [f for f in DOWNLOADS_PATH.iterdir() if f.is_file()]
    
    if not files:
        print("✅ Downloads folder is already empty!")
        return
    
    # Statistics
    moved_count = 0
    skipped_count = 0
    
    print(f"\n{'🔍 DRY RUN MODE' if dry_run else '📁 ORGANIZING'} - Found {len(files)} files\n")
    
    for file_path in files:
        # Skip hidden files
        if file_path.name.startswith('.'):
            continue
        
        # Get file extension and category
        extension = file_path.suffix
        category = get_category(extension)
        
        # Destination folder
        dest_folder = DOWNLOADS_PATH / category
        dest_path = dest_folder / file_path.name
        
        # Handle duplicate filenames
        if dest_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_without_ext = file_path.stem
            dest_path = dest_folder / f"{name_without_ext}_{timestamp}{extension}"
        
        # Move or show what would be moved
        if dry_run:
            print(f"Would move: {file_path.name} → {category}/")
        else:
            try:
                shutil.move(str(file_path), str(dest_path))
                print(f"✓ Moved: {file_path.name} → {category}/")
                moved_count += 1
            except Exception as e:
                print(f"✗ Error moving {file_path.name}: {e}")
                skipped_count += 1
    
    # Summary
    print(f"\n{'--- DRY RUN SUMMARY ---' if dry_run else '--- SUMMARY ---'}")
    if not dry_run:
        print(f"✅ Moved: {moved_count} files")
        if skipped_count > 0:
            print(f"⚠️  Skipped: {skipped_count} files")
    print()


def show_stats():
    """Show statistics about organized files."""
    if not DOWNLOADS_PATH.exists():
        print(f"❌ Downloads folder not found: {DOWNLOADS_PATH}")
        return
    
    print(f"\n📊 Downloads Folder Statistics\n")
    print(f"Location: {DOWNLOADS_PATH}\n")
    
    total_files = 0
    
    for category in list(FILE_CATEGORIES.keys()) + ["Other"]:
        folder_path = DOWNLOADS_PATH / category
        if folder_path.exists():
            file_count = len([f for f in folder_path.iterdir() if f.is_file()])
            if file_count > 0:
                total_files += file_count
                print(f"  {category:15} : {file_count:3} files")
    
    # Count unorganized files
    unorganized = len([f for f in DOWNLOADS_PATH.iterdir() 
                      if f.is_file() and not f.name.startswith('.')])
    
    if unorganized > 0:
        print(f"\n  {'Unorganized':15} : {unorganized:3} files")
    
    print(f"\n  {'Total':15} : {total_files + unorganized:3} files\n")


def main():
    """Main function with command-line interface."""
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "dry-run":
            print("🔍 DRY RUN - No files will be moved\n")
            organize_files(dry_run=True)
        elif command == "stats":
            show_stats()
        elif command == "help":
            print("""
Downloads Organizer - Automatically organize your downloads folder

Usage:
    python3 organize.py           # Organize files (default)
    python3 organize.py dry-run   # Show what would be done without moving
    python3 organize.py stats     # Show statistics
    python3 organize.py help      # Show this help message

Categories:
    - Images, Documents, Videos, Audio
    - Archives, Code, Executables, Other
            """)
        else:
            print(f"❌ Unknown command: {command}")
            print("Run 'python3 organize.py help' for usage")
    else:
        # Default: organize files
        organize_files(dry_run=False)


if __name__ == "__main__":
    main()