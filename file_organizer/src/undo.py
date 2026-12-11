import json
import os
from pathlib import Path
import shutil
from typing import List, Tuple, Dict, Any, Optional
from datetime import datetime

HISTORY_FILENAME = ".file-organizer-history.json"


class HistoryLogger:
    """Logs moves and handles reversing/undoing file moves."""

    def __init__(self, target_dir: Path):
        self.target_dir = Path(target_dir).resolve()
        self.history_file = self.target_dir / HISTORY_FILENAME

    def save_run(self, moves: List[Tuple[Path, Path]]) -> None:
        """Save a list of moves to the history file."""
        if not moves:
            return

        records = [
            {"src": str(Path(src).resolve()), "dest": str(Path(dest).resolve())}
            for src, dest in moves
        ]

        payload: Dict[str, Any] = {
            "timestamp": datetime.now().isoformat(),
            "target_dir": str(self.target_dir),
            "moves": records,
        }

        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

    def load_last_run(self) -> Optional[Dict[str, Any]]:
        """Load history file if present."""
        if not self.history_file.exists():
            return None
        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def undo(self, dry_run: bool = False) -> List[Tuple[Path, Path]]:
        """Revert the moves recorded in the history file."""
        history = self.load_last_run()
        if not history or "moves" not in history:
            return []

        reverted: List[Tuple[Path, Path]] = []
        moves = history["moves"]

        # Reverse moves in reverse order
        for record in reversed(moves):
            src = Path(record["src"])
            dest = Path(record["dest"])

            # dest is currently where the file is; src is where it came from
            if dest.exists():
                src.parent.mkdir(parents=True, exist_ok=True)
                reverted.append((dest, src))
                if not dry_run:
                    shutil.move(str(dest), str(src))

        # Cleanup empty category folders after undo
        if not dry_run:
            self.clean_empty_folders()
            if self.history_file.exists():
                self.history_file.unlink()

        return reverted

    def clean_empty_folders(self) -> None:
        """Remove empty directories inside target_dir created by organizer."""
        for root, dirs, files in os.walk(str(self.target_dir), topdown=False):
            root_path = Path(root)
            if root_path == self.target_dir:
                continue
            if root_path.name.startswith("."):
                continue
            try:
                # Remove if directory is empty
                if not any(root_path.iterdir()):
                    root_path.rmdir()
            except OSError:
                pass
