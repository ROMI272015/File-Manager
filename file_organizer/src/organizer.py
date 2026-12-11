import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Default category mappings by file extension
CATEGORIES: Dict[str, List[str]] = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".rtf", ".odt", ".epub", ".md"],
    "Spreadsheets": [".xlsx", ".xls", ".csv", ".ods"],
    "Presentations": [".pptx", ".ppt", ".key", ".odp"],
    "Audio": [".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a", ".wma"],
    "Video": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "Archives": [".zip", ".tar", ".gz", ".bz2", ".7z", ".rar", ".xz"],
    "Code": [".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".cpp", ".c", ".h", ".java", ".go", ".rs", ".php", ".sh"],
    "Executables": [".exe", ".msi", ".dmg", ".app", ".deb", ".rpm", ".apk", ".bin"],
}

# Reverse lookup dictionary: extension -> category
EXT_TO_CATEGORY: Dict[str, str] = {}
for category, exts in CATEGORIES.items():
    for ext in exts:
        EXT_TO_CATEGORY[ext.lower()] = category


def get_category(file_path: Path) -> str:
    """Determine category for a file based on its extension."""
    ext = file_path.suffix.lower()
    return EXT_TO_CATEGORY.get(ext, "Others")


def get_unique_destination(dest_path: Path) -> Path:
    """Resolve file collisions by appending (1), (2), etc."""
    if not dest_path.exists():
        return dest_path

    parent = dest_path.parent
    stem = dest_path.stem
    suffix = dest_path.suffix
    counter = 1

    while True:
        new_dest = parent / f"{stem} ({counter}){suffix}"
        if not new_dest.exists():
            return new_dest
        counter += 1


class FileOrganizer:
    """Handles organizing files by category or creation/modification date."""

    def __init__(self, target_dir: Path, by_date: bool = False, by_type_and_date: bool = False, dry_run: bool = False):
        self.target_dir = Path(target_dir).resolve()
        self.by_date = by_date
        self.by_type_and_date = by_type_and_date
        self.dry_run = dry_run
        self.moves: List[Tuple[Path, Path]] = []

    def get_destination_folder(self, file_path: Path) -> Path:
        """Determine target subfolder for a given file."""
        category = get_category(file_path)

        if self.by_date or self.by_type_and_date:
            mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
            date_str = mtime.strftime("%Y/%m")
            if self.by_type_and_date:
                return self.target_dir / category / date_str
            return self.target_dir / date_str

        return self.target_dir / category

    def scan_files(self) -> List[Path]:
        """Scan target directory for files to organize, ignoring hidden files/folders."""
        files_to_move = []
        for entry in self.target_dir.iterdir():
            # Skip hidden files and directories
            if entry.name.startswith("."):
                continue
            if entry.is_file():
                files_to_move.append(entry)
        return files_to_move

    def organize(self) -> List[Tuple[Path, Path]]:
        """Perform organization and return list of (src, dest) paths moved."""
        if not self.target_dir.exists() or not self.target_dir.is_dir():
            raise ValueError(f"Target directory does not exist: {self.target_dir}")

        self.moves = []
        files = self.scan_files()

        for file_path in files:
            dest_dir = self.get_destination_folder(file_path)

            # Skip moving if file is already in its destination folder
            if file_path.parent == dest_dir:
                continue

            target_path = get_unique_destination(dest_dir / file_path.name)
            self.moves.append((file_path, target_path))

            if not self.dry_run:
                dest_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(file_path), str(target_path))

        return self.moves
