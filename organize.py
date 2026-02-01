#!/usr/bin/env python3
"""
Downloads Organizer
Will automatically organize files in downloads folder by type.
"""

import os
import shutil
import json
import argparse
from pathlib import Path
from datetime import datetime

# Configuration
DEFAULT_DOWNLOADS_PATH = Path.home() / "downloads"
DOWNLOADS_PATH = DEFAULT_DOWNLOADS_PATH  # Will be updated from command-line args

# Default file type categories
DEFAULT_FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".odt", ".rtf"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z", ".bz2", ".xz"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".sh", ".json", ".xml", ".yaml", ".yml"],
    "Executables": [".exe", ".msi", ".deb", ".rpm", ".dmg", ".app"],
}

# Global variable to hold current categories (default or from config)
FILE_CATEGORIES = DEFAULT_FILE_CATEGORIES.copy()


def load_config(config_path):
    """
    Load custom file categories from a JSON config file.

    Args:
        config_path: Path to the JSON config file

    Returns:
        dict: File categories loaded from config, or None if error
    """
    global FILE_CATEGORIES

    try:
        config_file = Path(config_path)
        if not config_file.exists():
            print(f"❌ Config file not found: {config_path}")
            return None

        with open(config_file, 'r') as f:
            custom_categories = json.load(f)

        # Validate the config structure
        if not isinstance(custom_categories, dict):
            print("❌ Config file must contain a JSON object with categories")
            return None

        # Validate that all values are lists
        for category, extensions in custom_categories.items():
            if not isinstance(extensions, list):
                print(f"❌ Category '{category}' must have a list of extensions")
                return None

            # Ensure all extensions start with a dot
            normalized_extensions = []
            for ext in extensions:
                if not isinstance(ext, str):
                    print(f"❌ Extension in '{category}' must be a string: {ext}")
                    return None
                if not ext.startswith('.'):
                    normalized_extensions.append(f'.{ext}')
                else:
                    normalized_extensions.append(ext)

            custom_categories[category] = normalized_extensions

        FILE_CATEGORIES = custom_categories
        print(f"✅ Loaded custom config from: {config_path}")
        print(f"   Categories: {', '.join(FILE_CATEGORIES.keys())}\n")
        return custom_categories

    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in config file: {e}")
        return None
    except Exception as e:
        print(f"❌ Error loading config file: {e}")
        return None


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
            except PermissionError:
                print(f"✗ Permission denied: {file_path.name} (file may be in use)")
                skipped_count += 1
            except OSError as e:
                print(f"✗ Cannot move {file_path.name}: {e}")
                skipped_count += 1
            except Exception as e:
                print(f"✗ Unexpected error with {file_path.name}: {e}")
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
    parser = argparse.ArgumentParser(
        description='Downloads Organizer - Automatically organize your downloads folder',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python3 organize.py                           # Organize files (default: ~/downloads)
    python3 organize.py --dry-run                 # Preview without moving files
    python3 organize.py --stats                   # Show statistics
    python3 organize.py --path ~/test_downloads   # Use custom downloads folder
    python3 organize.py --path ~/test_downloads --dry-run  # Preview with custom folder
    python3 organize.py --config my-config.json   # Use custom categories
    python3 organize.py --config my-config.json --dry-run  # Preview with custom config

Config File Format (JSON):
    {
        "Images": [".jpg", ".png", ".gif"],
        "Documents": [".pdf", ".docx", ".txt"],
        "MyCategory": [".custom", ".ext"]
    }

Default Categories:
    Images, Documents, Videos, Audio, Archives, Code, Executables, Other
        """)

    parser.add_argument('--dry-run', action='store_true',
                        help='Show what would be done without moving files')
    parser.add_argument('--stats', action='store_true',
                        help='Show statistics about organized files')
    parser.add_argument('--config', type=str, metavar='FILE',
                        help='Path to JSON config file with custom categories')
    parser.add_argument('--path', type=str, metavar='DIR',
                        help=f'Path to downloads folder (default: {DEFAULT_DOWNLOADS_PATH})')

    args = parser.parse_args()

    # Set downloads path from argument or use default
    global DOWNLOADS_PATH
    if args.path:
        DOWNLOADS_PATH = Path(args.path).expanduser()
        print(f"📂 Using downloads folder: {DOWNLOADS_PATH}\n")
    else:
        DOWNLOADS_PATH = DEFAULT_DOWNLOADS_PATH

    # Load custom config if provided
    if args.config:
        result = load_config(args.config)
        if result is None:
            return  # Exit if config loading failed

    # Execute the requested action
    if args.stats:
        show_stats()
    else:
        # Default action: organize files
        if args.dry_run:
            print("🔍 DRY RUN - No files will be moved\n")
        organize_files(dry_run=args.dry_run)


if __name__ == "__main__":
    main()