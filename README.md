# Doom3Frame for Steam Frame

I ported [Team Beef’s Doom3Quest](https://github.com/Team-Beef-Studios/Doom3Quest) to native ARM64 Linux with SteamVR and OpenXR. Install [the original DOOM 3](https://store.steampowered.com/app/9050/) on the Frame first. The launcher looks for pak000.pk4 through pak008.pk4 in its base folder. BFG Edition uses different data.

## Install on Steam Frame

Extract the [install ZIP](https://github.com/astromaddie/Doom3Frame/releases/tag/v0.1.0) on the headset. Exit Steam fully, open a terminal in the extracted folder and run

```sh
bash install-doom3frame.sh
```

The installer downloads the pinned Doom3Quest source and checks the VR support files before building pak399.pk4 locally. The commercial archives stay in Steam. Launch **Doom3Frame** from your library. Tap View for the PDA or hold it for a second to recenter. Use Menu to pause and X to reload.

I tested the transition to Mars City, tracked views and a combat scene in Hell. Frame delivery varies with the scene. The [native notes](FRAME.md) include the frame timings, controls and snap turn changes. Saves and settings go in `~/.local/share/Doom3Frame`. In the source, but not yet in the v0.1.0 download, saves from the original show up in the load menu with "Steam:" before their names, see [the notes](FRAME.md#saves-from-the-steam-game).

The installer uses Python 3.11 or newer. It adds a VR shortcut to each local Steam profile and backs up changed files beside the originals. Start Steam again after installation. Use `--check` to verify the extracted ZIP or `--no-shortcut` to add the printed path and compatibility tool yourself. For an offline install, pass `--source /path/to/archive.tar.gz` with the [pinned source archive](https://codeload.github.com/Team-Beef-Studios/Doom3Quest/tar.gz/cfb5a20779e4229a375c83e4821a108e1f3c836f).

Run the installer again to update. It keeps the previous program beside `~/Games/Doom3Frame`. To uninstall, remove the shortcut and that program directory. Keep the separate data and save folders.

## Source

The preparation script fetches [the pinned upstream revision](https://github.com/Team-Beef-Studios/Doom3Quest/tree/cfb5a20779e4229a375c83e4821a108e1f3c836f) into a new directory and applies the Frame changes. It leaves existing checkouts alone.

```sh
python3 prepare-source.py source
cd source
```

The numbered patches cover the native port through the import of saves from the Steam game. See [the build commands](FRAME.md#native-build). The engine and game module are covered by the [GPL](COPYING.txt) with the [original terms and third-party notices](LICENSE). The loader comes from [Khronos OpenXR 1.1.63](https://github.com/KhronosGroup/OpenXR-SDK/releases/tag/release-1.1.63).
