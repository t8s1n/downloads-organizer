# Downloads Organizer

Automatically organize files in your downloads folder by type.

## Features

- Organizes files into categories: Images, Documents, Videos, Audio, Archives, Code, Executables, Other
- Handles duplicate filenames by adding timestamps
- Dry-run mode to preview changes
- Statistics view
- Safe: skips hidden files and folders

## Usage
```bash
# Organize downloads folder
python3 organize.py

# Preview what would be done (dry-run)
python3 organize.py dry-run

# Show statistics
python3 organize.py stats

# Show help
python3 organize.py help
```

## Installation

1. Clone or download this script
2. Make it executable: `chmod +x organize.py`
3. Run it: `python3 organize.py`

## Optional: Add to PATH

To run from anywhere:
```bash
# Copy to your scripts folder
cp organize.py ~/scripts/organize-downloads

# Make sure ~/scripts is in your PATH
echo 'export PATH="$HOME/scripts:$PATH"' >> ~/.zshrc
source ~/.zshrc

# Now run from anywhere
organize-downloads
```

## Optional: Schedule with Cron

Run automatically every day at 9 AM:
```bash
crontab -e

# Add this line:
0 9 * * * /usr/bin/python3 /home/yourusername/projects/personal/downloads-organizer/organize.py
```

## File Categories

- **Images**: jpg, png, gif, svg, webp, etc.
- **Documents**: pdf, docx, txt, xlsx, pptx, etc.
- **Videos**: mp4, avi, mkv, mov, webm, etc.
- **Audio**: mp3, wav, flac, aac, ogg, etc.
- **Archives**: zip, tar, gz, rar, 7z, etc.
- **Code**: py, js, html, css, json, etc.
- **Executables**: exe, msi, deb, rpm, etc.
- **Other**: Everything else

## Author

t8s1n
