# Doom3Frame

Open Doom3Frame in Steam on the Frame. The Linux ARM64 build runs the engine and game module locally. SteamVR supplies head tracking, controller input and the OpenXR compositor. Install the original Doom 3 (Steam app 9050) in any Steam library on the headset. The launcher reads the nine base game archives there. Native settings and saves go under `~/.local/share/Doom3Frame`, or `$XDG_DATA_HOME/Doom3Frame` when set.

## Native build

In an ARM64 Linux build environment, install CMake, Ninja, GNU Make, GCC, Python 3 and the development packages for SDL2, OpenGL/GLX, EGL/GLES, X11, OpenXR, OpenAL, Ogg, Vorbis and zlib. The engine uses the source lists from the Quest build. I cross-built the headset binaries with GCC's aarch64-linux-gnu toolchain and Frame headers and libraries.

```sh
cmake -S native -B build/frame -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/frame
python3 native/package.py build/frame /path/to/arm64/libopenxr_loader.so.1 dist/Doom3Frame
```

I used the Khronos OpenXR 1.1.63 loader. Put the packaged directory on the Frame, add its executable `launch.py` to Steam, set the start directory to its containing folder and select the ARM64 Steam Linux Runtime (`SteamLinuxRuntime_4-arm64`). To load the opening map directly, use Steam launch options `+map game/mars_city1`. Clear the launch options to start normally.

## Frame controls

The native build uses the Frame interaction profile. Weapon shortcuts select weapons you've picked up.

| Control | In game |
| --- | --- |
| Left / right bumper | Previous / next weapon |
| X | Reload |
| Y | In right-handed play, equip the Soul Cube or the expansion's Artifact once acquired. Press again to return to your previous weapon. In left-handed play, jump. |
| Left D-pad up | Flashlight |
| Left D-pad down | Select the machine gun in right-handed play. Crouch in left-handed play. |
| Left D-pad left / right | Pistol / shotgun |
| Left View | Tap for the PDA, hold for one second to recenter the body. In a menu, press to go back. |
| Right Menu | Open the pause menu |


## Saves from the Steam game

This is newer than the v0.1.0 download, so for now you need to build it yourself. I tested it on a PC with the demo's data.

Saves from the original Doom 3 show up in the normal load menu with "Steam:" before their names. `launch.py` looks for them before the game starts, in every Steam library that has the original. A save comes in once. If you delete the copy here it stays deleted until you save over it in the original, and then the new one comes in. A copy you have saved over here is never replaced. The original's folder is only read, and saves made here never go back to it. Steam downloads your cloud saves when it installs or starts the original, so do one of those first if they're missing.

To turn this off, set Copy Steam Saves to No on the VR options page. It applies from the next start.

A save from the original's last version (1.3.1) loads where you left it, with the level, monsters, scripts, health, ammo and weapons as they were. The original's player and weapon objects don't fit this port, so I read past them and put the port's own player in the same place with the same inventory. An older save can only start its level again with what you carried. Those say "(level start)" in the menu. The game does the same if your copy of Doom 3 has different scripts from the one that made the save.

A save holds raw script memory from a 32-bit build. The game compiles the original's scripts first to learn what each number meant, then moves everything to the same names in the port's scripts. `game/script/Script_Retail.cpp` does that part and `native/steam_saves.py` does the copying.

I leave out Resurrection of Evil because this package doesn't include the expansion. Doom 3 BFG Edition is another engine with another save format, so its saves aren't copied.

## Performance

I set the Doom3Frame shortcut to 2160 × 2160 per eye and 120 Hz in SteamVR. The engine uses the recommended swapchain size at startup. Physics and scripts run on their own 60 Hz clock. Adjust the per-game resolution and refresh rate in SteamVR before starting the game.

The native renderer calls `glFlush` when it hands the stereo image to OpenXR. I moved the blocking `glFinish` to swapchain teardown so the CPU can work while the GPU finishes drawing.

I compared the previous build (`836da89`) and the new one on the Frame at 2160 × 2160 per eye and 120 Hz. I launched each map through Steam with fresh test settings, counted successful OpenXR stereo submissions in three-second windows and skipped the first three windows after load. These are the averages from two longer runs per build at each spawn point. I measured 15 seconds per baseline run and 27 seconds per optimized run.

| Steam launch options | Previous FPS | Optimized FPS |
| --- | --- | --- |
| `+map game/delta1` | 65.3, 68.8 | 120.0, 120.0 |
| `+map game/hell1` | 79.3, 79.6 | 118.2, 117.3 |

I checked both eye images and compared SteamVR's `vrcmd --stats` counters over the measurement windows. In Delta, SteamVR presented 6,523 frames across the two optimized runs with zero reprojections. In Hell, one three-second window in each run dipped to 104 and 99 FPS respectively. SteamVR counted 173 and 215 reprojected frames in those runs. The earlier Mars City check reached 72 FPS at 1728 × 1728 and 120 FPS at 2160 × 2160.

I also sampled 18 seconds at two points deeper in the maps with the headset stationary. I appended `+wait 40 +god +setviewpos 3488 -424 216 180` to the Delta launch options and measured 120 FPS in the reactor room. In Hell I used `+wait 40 +god +setviewpos -2496 4864 -96 270`. With enemies active there, I measured 61.2 FPS on the previous build and 85.9 and 80.8 FPS on the optimized build. The slowest three-second window on the optimized build averaged 64.5 FPS. Enemy movement varied between runs.

SteamVR accepted 24 bindings on the Frame controller profile. I checked the six new gameplay actions for one impulse per press and checked the View tap, hold and menu behavior. For a tracking regression check, I interrupted view and controller tracking during map startup and sampled the player origin and the bounds of spawned entities for nonfinite values.

### Hell combat

I counted GPU samples per draw in a separate profiling run. One batch of explosion smoke covered 83,980,800 samples, the equivalent of drawing both eyes nine times. On the native Frame build I fade overlapping Imp and Hell Knight smoke as it fills the view. Both eyes use the same fade. Up close, the smoke looks thinner.

I kept 10 of the 40 cloud layers and 15 of the 30 layers in the large fire effect. I doubled the additive colour on the remaining fire layers to keep the glow close to the original. The surviving particles keep their original timing and random sequence.

I ran the same encounter through Steam at 2160 × 2160 per eye and 120 Hz with fresh settings and a stationary headset. I used these launch options.

```text
+map game/hell1 +wait 40 +god +setviewpos -2496 4864 -96 270 +wait 10 +echo ROOM_CHECK +getviewpos
```

I skipped three 3-second windows after `ROOM_CHECK`, then counted successful OpenXR stereo submissions for six more windows. I took the difference between SteamVR's `vrcmd --stats` counters at the start and end of each measurement. The enemies moved differently on each run.

| Native build | FPS per run | Mean FPS | Slowest 3 seconds | Reprojected / presented |
| --- | --- | --- | --- | --- |
| `4b38939` | 83.7, 80.8, 74.6, 81.5 | 80.2 | 68.8 | 4,919 / 8,710 (56.5%) |
| Particle changes | 110.0, 110.9, 100.7 | 107.2 | 95.6 | 2,134 / 6,541 (32.6%) |

I checked both eye images during combat. The particle changes alone still dipped below 120 FPS.

### Hell at 120 Hz

I used the OpenXR visibility loop for each eye to skip shading outside the lenses. I left an 8% margin around each outline. On this Frame the padded outlines cover about 79% of the left image and 75% of the right. Both images are still 2160 × 2160. The renderer draws the full image if the runtime can't provide a usable pair of outlines.

In Hell's main view I use trilinear filtering for the lighting pass. It can soften textures at grazing angles. The saved anisotropy setting stays at 4× and the other passes keep their usual filters. I also fade the three secondary glow sprites in close Imp and Hell Knight explosions. The main flash stays visible.

I repeated the stationary encounter above on the Frame. I skipped the same nine seconds of warm-up on each launch. I measured 18 seconds per run on the previous build and 30 seconds per run on the new one.

| Native build | FPS per run | Mean FPS | Slowest 3 seconds | Reprojected / presented |
| --- | --- | --- | --- | --- |
| `91b60fa` | 115.84, 108.77 | 112.31 | 102.96 | 823 / 4,347 |
| Visibility mask, lighting and glow changes | 120.00, 120.01, 120.01 | 120.01 | 119.98 | 0 / 10,861 |

I counted 0 gaps in predicted display times on the new build. SteamVR reported 0 dropped frames. My target for a locked run is one stereo submission per display interval at 120 Hz, with no reprojections or drops. These numbers cover this encounter after warm-up. I checked the full eye images and 1:1 crops from both eyes.
