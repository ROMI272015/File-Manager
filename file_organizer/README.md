# File Organizer & Manager

`file-organizer` is a zero-dependency Python command-line utility for organizing messy directories (like `~/Downloads`), analyzing disk usage, finding duplicates, and managing files safely.

## Features

- **Organize by Category**: Sorts files into `Documents/`, `Images/`, `Audio/`, `Video/`, `Archives/`, `Code/`, `Executables/`, `Spreadsheets/`, `Presentations/`, `Others/`.
- **Organize by Date**: Group files into year/month subfolders (`2026/12/`).
- **Dry Run Mode (`--dry-run`)**: Preview all moves before altering any files.
- **Undo History (`undo`)**: Revert the last organization run completely.
- **Disk Stats (`stats`)**: Detailed breakdown of file counts, category sizes, and largest files.
- **Directory Cleanup (`clean`)**: Detect duplicate files (via MD5 hashing), empty folders, and broken symlinks.
- **File Search (`search`)**: Fast local file finder by extension, name, or size.

## Quick Start

Run directly without installation:

```bash
./file_organizer/bin/file-organizer --help
```

Or install locally:

```bash
pip install -e ./file_organizer
file-organizer --help
```

## Usage Examples

```bash
# Preview organizing a folder by category
./file_organizer/bin/file-organizer organize ~/Downloads --dry-run

# Organize a folder by category
./file_organizer/bin/file-organizer organize ~/Downloads

# Organize a folder by year/month
./file_organizer/bin/file-organizer organize ~/Downloads --by-date

# Revert the last organize operation
./file_organizer/bin/file-organizer undo ~/Downloads

# Inspect folder storage usage
./file_organizer/bin/file-organizer stats ~/Downloads

# Scan for duplicates and empty folders
./file_organizer/bin/file-organizer clean ~/Downloads
```
