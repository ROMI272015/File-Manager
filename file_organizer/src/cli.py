import argparse
import sys
from pathlib import Path
from typing import List, Tuple

from organizer import FileOrganizer
from undo import HistoryLogger
from explorer import FileExplorer


def format_size(size_bytes: int) -> str:
    """Format bytes into human-readable string."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} PB"


def handle_organize(args: argparse.Namespace):
    target = Path(args.directory).resolve()
    organizer = FileOrganizer(
        target,
        by_date=args.by_date,
        by_type_and_date=args.by_type_and_date,
        dry_run=args.dry_run
    )

    print(f"{'Previewing' if args.dry_run else 'Organizing'}: {target}")
    try:
        moves = organizer.organize()
        if not moves:
            print("No files to organize.")
            return

        for src, dest in moves:
            print(f"  {src.name} -> {dest.relative_to(target)}")

        print(f"\nDone. {len(moves)} files {'would be ' if args.dry_run else ''}moved.")

        if not args.dry_run:
            HistoryLogger(target).save_run(moves)
            print(f"History saved. Use 'undo' command to revert.")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def handle_undo(args: argparse.Namespace):
    target = Path(args.directory).resolve()
    logger = HistoryLogger(target)

    print(f"{'Previewing undo' if args.dry_run else 'Undoing last run'}: {target}")
    moves = logger.undo(dry_run=args.dry_run)

    if not moves:
        print("No history found to undo.")
        return

    for src, dest in moves:
        print(f"  Restored: {dest.name}")

    print(f"\nDone. {len(moves)} files {'would be ' if args.dry_run else ''}restored.")


def handle_stats(args: argparse.Namespace):
    target = Path(args.directory).resolve()
    explorer = FileExplorer(target)
    print(f"Analyzing: {target}...\n")
    stats = explorer.get_stats()

    print(f"Total Files: {stats['total_files']}")
    print(f"Total Size:  {format_size(stats['total_size'])}\n")

    print("Breakdown by Category:")
    sorted_cats = sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True)
    for cat, size in sorted_cats:
        print(f"  {cat:15}: {format_size(size)}")

    print("\nTop 10 Largest Files:")
    for path, size in stats['largest_files']:
        print(f"  {format_size(size):10} : {path.relative_to(target)}")


def handle_clean(args: argparse.Namespace):
    target = Path(args.directory).resolve()
    explorer = FileExplorer(target)

    print(f"Scanning for duplicates in {target}...")
    dupes = explorer.find_duplicates()
    if dupes:
        print(f"Found {len(dupes)} sets of duplicate files:")
        for file_hash, paths in dupes.items():
            print(f"\n  MD5: {file_hash}")
            for p in paths:
                print(f"    - {p.relative_to(target)}")
    else:
        print("No duplicates found.")

    print(f"\nScanning for empty folders...")
    empty = explorer.find_empty_folders()
    if empty:
        print(f"Found {len(empty)} empty folders:")
        for p in empty:
            print(f"  - {p.relative_to(target)}")
    else:
        print("No empty folders found.")


def handle_search(args: argparse.Namespace):
    target = Path(args.directory).resolve()
    explorer = FileExplorer(target)
    print(f"Searching in {target}...")

    results = explorer.search(
        pattern=args.pattern,
        extension=args.extension,
        min_size_mb=args.min_size
    )

    if not results:
        print("No matches found.")
        return

    print(f"Found {len(results)} matches:\n")
    for path, size in results:
        print(f"  {format_size(size):10} : {path.relative_to(target)}")


def main():
    parser = argparse.ArgumentParser(
        description="File Organizer & Manager - A tool to tidy and explore your files."
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # organize
    p_org = subparsers.add_parser("organize", help="Organize files into subfolders")
    p_org.add_argument("directory", nargs="?", default=".", help="Target directory (default: current)")
    p_org.add_argument("--by-date", action="store_true", help="Organize by YYYY/MM")
    p_org.add_argument("--by-type-and-date", action="store_true", help="Organize by Type/YYYY/MM")
    p_org.add_argument("--dry-run", action="store_true", help="Preview moves without acting")

    # undo
    p_undo = subparsers.add_parser("undo", help="Revert the last organization run")
    p_undo.add_argument("directory", nargs="?", default=".", help="Target directory")
    p_undo.add_argument("--dry-run", action="store_true", help="Preview undo")

    # stats
    p_stats = subparsers.add_parser("stats", help="Show directory statistics")
    p_stats.add_argument("directory", nargs="?", default=".", help="Directory to analyze")

    # clean
    p_clean = subparsers.add_parser("clean", help="Find duplicates and empty folders")
    p_clean.add_argument("directory", nargs="?", default=".", help="Directory to scan")

    # search
    p_srch = subparsers.add_parser("search", help="Search for files")
    p_srch.add_argument("directory", nargs="?", default=".", help="Directory to search")
    p_srch.add_argument("--pattern", "-p", help="Search pattern in filename")
    p_srch.add_argument("--extension", "-e", help="Search by extension (e.g. .pdf)")
    p_srch.add_argument("--min-size", "-s", type=float, default=0, help="Minimum file size in MB")

    args = parser.parse_args()

    if args.command == "organize":
        handle_organize(args)
    elif args.command == "undo":
        handle_undo(args)
    elif args.command == "stats":
        handle_stats(args)
    elif args.command == "clean":
        handle_clean(args)
    elif args.command == "search":
        handle_search(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
