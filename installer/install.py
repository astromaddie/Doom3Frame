#!/usr/bin/env python3
"""Install the Frame release from an extracted ZIP. All user data stays outside the program."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

from steam import register, stopped

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
STEAM = HOME / ".local/share/Steam"
TARGET = HOME / "Games" / "Doom3Frame"
TITLE = "Doom3Frame"
RUNTIME = "SteamLinuxRuntime_4-arm64"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify():
    found = set()
    for line in (ROOT / "files.sha256").read_text().splitlines():
        sha, name = line.split("  ", 1)
        path = ROOT / name
        require(path.resolve().is_relative_to(ROOT) and path.is_file() and not path.is_symlink()
                and digest(path) == sha, f"Damaged or missing file: {name}")
        found.add(name)
    payload = ROOT / "package"
    for path in payload.rglob("*"):
        require(not path.is_symlink() and (path.is_dir() or str(path.relative_to(ROOT)) in found),
                f"Unexpected file in package: {path}")


def support(args, stage):
    import tarfile
    from urllib.request import urlopen
    from contextlib import closing
    expected = {}
    for line in (ROOT / "support.sha256").read_text().splitlines():
        sha, name = line.split("  ", 1)
        expected[name] = sha
    # Only explicitly listed regular files are read. Never extract an archive tree.
    with tempfile.TemporaryDirectory(dir=stage) as work:
        root = Path(work)
        if args.source:
            remote = args.source.open("rb")
        else:
            print("Downloading the pinned Team-Beef-Studios/Doom3Quest source archive for VR support files")
            remote = urlopen("https://codeload.github.com/Team-Beef-Studios/Doom3Quest/tar.gz/cfb5a20779e4229a375c83e4821a108e1f3c836f", timeout=180)
        with closing(remote), tarfile.open(fileobj=remote, mode="r|gz") as archive:
            for member in archive:
                name = member.name.partition("/")[2]
                if name not in expected:
                    continue
                require(member.isfile() and not Path(name).is_absolute() and ".." not in Path(name).parts,
                        f"Unexpected support path {name}")
                out = root / name
                out.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as src, out.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                require(digest(out) == expected.pop(name), f"Wrong support file {name}")
                if not expected:
                    break
        require(not expected, f"Source archive lacks {len(expected)} support files")
        from zipfile import ZipFile, ZIP_DEFLATED
        sys.path.insert(0, str(ROOT / "package"))
        from steam_saves import with_saves_row
        main = root / "app/src/main"
        base = stage / "vr-support/base"
        base.mkdir(parents=True)
        pk4 = main / "pk4/pak399"
        with ZipFile(base / "pak399.pk4", "w", ZIP_DEFLATED) as mod:
            for path in sorted(pk4.rglob("*")):
                name = path.relative_to(pk4).as_posix()
                if name == "guis/vr_options.gui":
                    mod.writestr(name, with_saves_row(path.read_bytes()))
                elif path.is_file():
                    mod.write(path, name)
        for cfg in (main / "assets").glob("quest?_default.cfg"):
            shutil.copy2(cfg, base / cfg.name)


def prepare(args, stage):
    support(args, stage)
    (stage / "Doom3Frame").chmod(0o755)
    return [(TITLE, "launch.py", RUNTIME)]


def install(args):
    verify()
    if args.check:
        print("Verified installer files for", TITLE)
        return
    require(platform.system() == "Linux" and platform.machine() == "aarch64",
            "Run this in a terminal on Steam Frame.")
    if not args.no_shortcut:
        stopped()
    require(subprocess.run(["pgrep", "-f", "[r]eaper SteamLaunch"], stdout=subprocess.DEVNULL).returncode == 1,
            "Close running games first.")
    require(not TARGET.is_symlink(), f"Refusing to replace a link at {TARGET}")
    marker = TARGET / ".frame-install"
    if TARGET.exists():
        require(marker.is_file() and marker.read_text() == TITLE,
                f"Back up the existing folder {TARGET} before installing.")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TARGET.parent) as work:
        stage = Path(work) / "install"
        stage.mkdir()
        if (ROOT / "package").is_dir():
            shutil.copytree(ROOT / "package", stage, dirs_exist_ok=True)
        entries = prepare(args, stage)
        (stage / ".frame-install").write_text(TITLE)
        for _, path, _ in entries:
            (stage / path).chmod(0o755)
        previous = TARGET.with_name(TARGET.name + ".previous-" + str(time.time_ns()))
        if TARGET.exists():
            TARGET.rename(previous)
        try:
            stage.rename(TARGET)
            if not args.no_shortcut:
                register([(name, TARGET / path, tool) for name, path, tool in entries], STEAM)
        except BaseException:
            if TARGET.exists():
                TARGET.rename(stage)
            if previous.exists():
                previous.rename(TARGET)
            raise
        if previous.exists():
            print("Previous version saved in", previous)
    for name, path, tool in entries:
        print(name, TARGET / path, tool, sep="  ")
    print("Start Steam and open the game from your library." if not args.no_shortcut else
          "Add the paths above as non-Steam games, enable VR and select the indicated compatibility tool.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the download without installing")
    parser.add_argument("--no-shortcut", action="store_true", help="leave Steam files alone")
    parser.add_argument("--source", type=Path, help="local pinned GitHub source tar.gz")
    try:
        install(parser.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
