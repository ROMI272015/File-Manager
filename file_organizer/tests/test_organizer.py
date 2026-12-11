import unittest
import shutil
from pathlib import Path
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from organizer import FileOrganizer, get_category
from undo import HistoryLogger
from explorer import FileExplorer


class TestFileOrganizer(unittest.TestCase):

    def setUp(self):
        self.test_dir = Path("/tmp/file_organizer_test_env")
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
        self.test_dir.mkdir(parents=True)

        # Create dummy files
        (self.test_dir / "report.pdf").touch()
        (self.test_dir / "photo.jpg").touch()
        (self.test_dir / "script.py").touch()
        (self.test_dir / "archive.zip").touch()
        (self.test_dir / "random.unknown").touch()

    def tearDown(self):
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)

    def test_get_category(self):
        self.assertEqual(get_category(Path("test.pdf")), "Documents")
        self.assertEqual(get_category(Path("test.JPG")), "Images")
        self.assertEqual(get_category(Path("test.unknown")), "Others")

    def test_organize_dry_run(self):
        organizer = FileOrganizer(self.test_dir, dry_run=True)
        moves = organizer.organize()
        self.assertEqual(len(moves), 5)
        # Check that files were NOT actually moved in dry run
        self.assertTrue((self.test_dir / "report.pdf").exists())

    def test_organize_and_undo(self):
        organizer = FileOrganizer(self.test_dir, dry_run=False)
        moves = organizer.organize()
        self.assertEqual(len(moves), 5)

        # Check files moved to categories
        self.assertTrue((self.test_dir / "Documents" / "report.pdf").exists())
        self.assertTrue((self.test_dir / "Images" / "photo.jpg").exists())

        # Save history and test undo
        logger = HistoryLogger(self.test_dir)
        logger.save_run(moves)

        reverted = logger.undo(dry_run=False)
        self.assertEqual(len(reverted), 5)

        # Check files restored to root
        self.assertTrue((self.test_dir / "report.pdf").exists())
        self.assertTrue((self.test_dir / "photo.jpg").exists())

    def test_explorer_stats(self):
        explorer = FileExplorer(self.test_dir)
        stats = explorer.get_stats()
        self.assertEqual(stats["total_files"], 5)


if __name__ == "__main__":
    unittest.main()
