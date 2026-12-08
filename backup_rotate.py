#!/usr/bin/env python3
"""Rotate backup files: keep the newest N, optionally drop ones older than D days.

Dry-run by default; pass --yes to actually delete. Only regular files matching
the glob pattern inside the given directory are considered (no recursion,
symlinks are skipped), so it is safe to point at a backup folder.
"""

import argparse
import fnmatch
import os
import sys
import time


def collect(directory, pattern):
    entries = []
    for name in os.listdir(directory):
        if not fnmatch.fnmatch(name, pattern):
            continue
        path = os.path.join(directory, name)
        if os.path.islink(path) or not os.path.isfile(path):
            continue
        entries.append((os.path.getmtime(path), path))
    entries.sort(reverse=True)  # newest first
    return entries


def plan(entries, keep, max_age_days, now=None):
    """Return (kept, doomed) path lists, newest first."""
    now = time.time() if now is None else now
    kept, doomed = [], []
    for index, (mtime, path) in enumerate(entries):
        too_many = index >= keep
        too_old = max_age_days is not None and (now - mtime) > max_age_days * 86400
        # A file is kept only if it is within the newest `keep` AND not too old.
        # The newest file is always kept so a stale folder never loses its last backup.
        if index == 0 or not (too_many or too_old):
            kept.append(path)
        else:
            doomed.append(path)
    return kept, doomed


def human_size(path):
    size = os.path.getsize(path)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Keep the newest N backups in a directory and remove the rest."
    )
    parser.add_argument("directory", help="directory holding the backup files")
    parser.add_argument("--pattern", default="*.tar.gz",
                        help="glob pattern for backup files (default: *.tar.gz)")
    parser.add_argument("--keep", type=int, default=7,
                        help="number of newest backups to keep (default: 7)")
    parser.add_argument("--max-age-days", type=float, default=None,
                        help="also remove backups older than this many days")
    parser.add_argument("--yes", action="store_true",
                        help="actually delete (default is a dry-run preview)")
    args = parser.parse_args(argv)

    if args.keep < 1:
        parser.error("--keep must be at least 1")
    if not os.path.isdir(args.directory):
        print(f"error: not a directory: {args.directory}", file=sys.stderr)
        return 2

    entries = collect(args.directory, args.pattern)
    if not entries:
        print(f"No files matching {args.pattern!r} in {args.directory}")
        return 0

    kept, doomed = plan(entries, args.keep, args.max_age_days)
    for path in kept:
        print(f"keep   {os.path.basename(path)}  ({human_size(path)})")
    freed = 0
    for path in doomed:
        freed += os.path.getsize(path)
        verb = "delete" if args.yes else "would delete"
        print(f"{verb:12s} {os.path.basename(path)}  ({human_size(path)})")
        if args.yes:
            os.remove(path)

    mode = "deleted" if args.yes else "dry-run, would delete"
    print(f"\n{len(kept)} kept, {len(doomed)} {mode} ({freed} bytes)")
    if doomed and not args.yes:
        print("Re-run with --yes to apply.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
