#!/usr/bin/env python3
"""Create a separate source checkout at the upstream revision used for this release."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
UPSTREAM = "Team-Beef-Studios/Doom3Quest"
BASE = "cfb5a20779e4229a375c83e4821a108e1f3c836f"


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 prepare-source.py NEW_DIRECTORY")
    folder = Path(sys.argv[1]).resolve()
    folder.mkdir()
    def git(*args):
        subprocess.run(["git", "-c", "core.autocrlf=false", *args], cwd=folder, check=True)
    git("init", "-q")
    git("fetch", "--no-tags", "--depth=1", "https://github.com/" + UPSTREAM + ".git", BASE)
    git("checkout", "--detach", BASE)
    for patch in sorted(HERE.glob("0*.patch")):
        git("apply", "--index", "--whitespace=nowarn", str(patch))
    print("Prepared", folder)


if __name__ == "__main__":
    main()
