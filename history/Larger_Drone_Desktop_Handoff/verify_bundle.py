"""Read-only SHA-256 verification of the portable handoff. Python standard library only."""
from pathlib import Path
import hashlib
import json
import sys


def main():
    root = Path(__file__).resolve().parent
    manifest = json.loads((root / "MANIFEST.json").read_text(encoding="utf-8"))
    failures = []
    for entry in manifest["files"]:
        path = (root / entry["path"]).resolve()
        if not path.is_relative_to(root):
            failures.append(entry["path"] + ": invalid path")
            continue
        if not path.is_file():
            failures.append(entry["path"] + ": missing")
            continue
        if path.stat().st_size != entry["bytes"]:
            failures.append(entry["path"] + ": size differs")
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            failures.append(entry["path"] + ": SHA-256 differs")
    if failures:
        print("Verification failed:\n" + "\n".join(failures))
        return 1
    print(f"PASS: {len(manifest['files'])} files match the handoff manifest.")
    print("This verifies transfer integrity, not electrical or flight readiness.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
