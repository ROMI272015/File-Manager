import os
import hashlib
from pathlib import Path
from typing import Dict, List, Tuple, Any


def get_file_hash(file_path: Path, chunk_size: int = 8192) -> str:
    """Calculate MD5 hash of a file to detect duplicates."""
    hasher = hashlib.md5()
    with open(file_path, "rb") as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()


class FileExplorer:
    """File manager utilities for analyzing and cleaning directories."""

    def __init__(self, target_dir: Path):
        self.target_dir = Path(target_dir).resolve()

    def get_stats(self) -> Dict[str, Any]:
        """Gather directory usage statistics."""
        stats = {
            "total_size": 0,
            "total_files": 0,
            "categories": {},
            "largest_files": []
        }

        all_files = []
        for root, _, files in os.walk(str(self.target_dir)):
            for name in files:
                file_path = Path(root) / name
                if file_path.name.startswith("."):
                    continue

                try:
                    size = file_path.stat().st_size
                    stats["total_size"] += size
                    stats["total_files"] += 1

                    # Track in category stats (import helper from organizer)
                    from .organizer import get_category
                    cat = get_category(file_path)
                    stats["categories"][cat] = stats["categories"].get(cat, 0) + size

                    all_files.append((file_path, size))
                except (OSError, PermissionError):
                    continue

        # Sort and get top 10 largest files
        all_files.sort(key=lambda x: x[1], reverse=True)
        stats["largest_files"] = all_files[:10]

        return stats

    def find_duplicates(self) -> Dict[str, List[Path]]:
        """Find duplicate files by comparing content hashes."""
        hashes: Dict[str, List[Path]] = {}
        duplicates: Dict[str, List[Path]] = {}

        for root, _, files in os.walk(str(self.target_dir)):
            for name in files:
                file_path = Path(root) / name
                if file_path.name.startswith("."):
                    continue

                try:
                    file_hash = get_file_hash(file_path)
                    if file_hash in hashes:
                        hashes[file_hash].append(file_path)
                        duplicates[file_hash] = hashes[file_hash]
                    else:
                        hashes[file_hash] = [file_path]
                except (OSError, PermissionError):
                    continue

        return duplicates

    def find_empty_folders(self) -> List[Path]:
        """Find all empty subdirectories."""
        empty_dirs = []
        for root, dirs, files in os.walk(str(self.target_dir)):
            root_path = Path(root)
            if root_path == self.target_dir:
                continue
            if not any(root_path.iterdir()):
                empty_dirs.append(root_path)
        return empty_dirs

    def search(self, pattern: str = "", extension: str = "", min_size_mb: float = 0) -> List[Tuple[Path, int]]:
        """Search files by pattern, extension, and/or minimum size."""
        matches = []
        min_bytes = min_size_mb * 1024 * 1024

        ext = extension.lower() if extension else ""
        if ext and not ext.startswith("."):
            ext = f".{ext}"

        for root, _, files in os.walk(str(self.target_dir)):
            for name in files:
                file_path = Path(root) / name
                if file_path.name.startswith("."):
                    continue

                try:
                    # Match extension
                    if ext and file_path.suffix.lower() != ext:
                        continue
                    # Match name pattern
                    if pattern and pattern.lower() not in file_path.name.lower():
                        continue
                    # Match size
                    size = file_path.stat().st_size
                    if size < min_bytes:
                        continue

                    matches.append((file_path, size))
                except (OSError, PermissionError):
                    continue

        return matches
