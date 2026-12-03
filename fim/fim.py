"""Cryptographic File Integrity Monitor (SHA-256)

Phases 1-2: create a baseline manifest.

Usage:
    python fim.py init <folder> [--manifest PATH]

The manifest is saved OUTSIDE the monitored folder
(default: ~/.fim/manifest.json).
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

DEFAULT_MANIFEST = Path.home() / ".fim" / "manifest.json"
CHUNK_SIZE = 64 * 1024  # read files 64 KB at a time


def hash_file(path):
    """Return the SHA-256 hex digest of a file (read in chunks)."""
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            sha.update(chunk)
    return sha.hexdigest()


def scan_folder(folder, skip=None):
    """Recursively scan `folder`. Returns {relative_path: {"size": n, "sha256": hex}}.

    Symlinks are skipped. Unreadable files are reported and skipped.
    `skip` is an optional file path to exclude (e.g. the manifest).
    """
    folder = Path(folder).resolve()
    skip = Path(skip).resolve() if skip else None
    files = {}

    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames.sort()                      # consistent order
        for name in sorted(filenames):
            full = Path(dirpath) / name
            if full.is_symlink() or (skip and full.resolve() == skip):
                continue
            rel = full.relative_to(folder).as_posix()   # forward slashes everywhere
            try:
                files[rel] = {"size": full.stat().st_size, "sha256": hash_file(full)}
            except OSError as e:
                print(f"WARNING: could not read {rel}: {e}", file=sys.stderr)
    return files


def create_baseline(folder, manifest_path):
    """Scan `folder` and write the baseline manifest to `manifest_path`."""
    folder = Path(folder).resolve()
    manifest_path = Path(manifest_path).expanduser().resolve()

    if not folder.is_dir():
        sys.exit(f"Error: '{folder}' is not a folder.")
    if folder == manifest_path.parent or folder in manifest_path.parents:
        sys.exit("Error: the manifest must be stored OUTSIDE the monitored folder.")

    manifest = {"files": scan_folder(folder)}

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)

    print(f"Baseline created: {len(manifest['files'])} files")
    print(f"Manifest saved to: {manifest_path}")
    return manifest


def main():
    parser = argparse.ArgumentParser(description="SHA-256 file integrity monitor")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="create a baseline for a folder")
    p_init.add_argument("folder")
    p_init.add_argument("--manifest", default=str(DEFAULT_MANIFEST))

    args = parser.parse_args()
    if args.command == "init":
        create_baseline(args.folder, args.manifest)


if __name__ == "__main__":
    main()
