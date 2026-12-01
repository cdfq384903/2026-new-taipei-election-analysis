#!/usr/bin/env python3
"""Verify the original research files and optionally run the existing Phase 15 audit."""

import csv, hashlib, pathlib, argparse, tempfile, shutil, subprocess, sys

root = pathlib.Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--reproduce", action="store_true")
args = parser.parse_args()
with (root / "MANIFEST.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
errors = []
for row in rows:
    p = root / row["relative_path"]
    h = hashlib.sha256()
    if not p.is_file():
        errors.append(f"MISSING {p}")
        continue
    with p.open("rb") as f:
        for b in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(b)
    if p.stat().st_size != int(row["bytes"]) or h.hexdigest() != row["sha256"]:
        errors.append(f"MISMATCH {p}")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"{len(rows)} files verified (SHA-256).")
if args.reproduce:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for row in rows:
            p = root / row["relative_path"]
            if p.suffix not in (".rar", ".tar"):
                shutil.copy2(p, tmp / p.name)
        subprocess.run(
            [sys.executable, str(tmp / "phase15_reproduce.py"), str(tmp)], check=True
        )
