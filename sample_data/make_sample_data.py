"""Phase 1: Create a sample project folder with .txt, .py, .csv, .json files.

Usage:
    python make_sample_data.py                  # creates ./sample_data (20 files)
    python make_sample_data.py my_folder 50     # creates my_folder with 50 files

Output is deterministic (fixed seed), so the same command always
produces identical file contents.
"""
import json
import random
import shutil
import sys
from pathlib import Path

SUBFOLDERS = ["", "docs", "src", "data", "config", "data/archive"]


def make_file(path: Path, kind: str, i: int, rng: random.Random):
    """Write one file of the given type with some deterministic content."""
    if kind == "txt":
        lines = [f"Note {i}, line {j}: {rng.randint(0, 99999)}" for j in range(rng.randint(3, 10))]
        path.write_text("\n".join(lines) + "\n")
    elif kind == "py":
        path.write_text(
            f"# Sample program {i}\n"
            f"def compute():\n"
            f"    return {rng.randint(1, 1000)} * {rng.randint(1, 1000)}\n\n"
            f"if __name__ == '__main__':\n"
            f"    print(compute())\n"
        )
    elif kind == "csv":
        rows = ["id,name,value"]
        rows += [f"{r},item{r},{rng.randint(0, 9999)}" for r in range(rng.randint(5, 20))]
        path.write_text("\n".join(rows) + "\n")
    elif kind == "json":
        data = {"id": i, "enabled": rng.choice([True, False]), "threshold": rng.randint(1, 100)}
        path.write_text(json.dumps(data, indent=2) + "\n")


def generate(folder, num_files=20, seed=3850):
    """Create `folder` containing `num_files` files spread over subfolders."""
    folder = Path(folder)
    if folder.exists():
        shutil.rmtree(folder)          # start clean so output is reproducible
    rng = random.Random(seed)
    kinds = ["txt", "py", "csv", "json"]

    for sub in SUBFOLDERS:
        (folder / sub).mkdir(parents=True, exist_ok=True)

    for i in range(num_files):
        kind = kinds[i % len(kinds)]                    # rotate through file types
        sub = SUBFOLDERS[i % len(SUBFOLDERS)]           # rotate through subfolders
        make_file(folder / sub / f"file_{i:03d}.{kind}", kind, i, rng)

    # One empty file, useful for testing edge cases
    (folder / "empty.txt").write_text("")
    return folder


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "sample_data"
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    generate(target, count)
    print(f"Created '{target}' with {count} files (+1 empty file).")
