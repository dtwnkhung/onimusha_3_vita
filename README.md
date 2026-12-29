# Onimusha 3: Demon Siege — PS Vita

**Alpha test build** · [Download](https://github.com/dtwnkhung/onimusha_3_vita/releases) · [Report a bug](https://github.com/dtwnkhung/onimusha_3_vita/issues/new?template=bug_report.yml)

Game data is **not included**. You need your own copy of the English PC version, and a computer to prepare the files once.

## Requirements

- A PS Vita with homebrew enabled (HENkaku/taiHEN) and **VitaShell**.
- **`libshacccg.suprx`** for graphics. In VitaShell, check for `ur0:data/libshacccg.suprx`. If it's already there, skip the setup below.
- **No extra `.skprx` plugins are required** for this build. You don’t need to install `kubridge.skprx` or `fd_fix.skprx` for this game.

### If libshacccg.suprx is missing

1. Make sure **PSM Runtime** is updated to **2.01**.
2. Follow the [ShaRKF00D instructions](https://github.com/OsirizX/ShaRKF00D#readme) to install and run the tool. Wait for it to close.
3. Check that `ur0:data/libshacccg.suprx` now exists. The game loads it directly, so leave `tai/config.txt` unchanged.

## Prepare the game data

A small script turns your PC copy into the `onimusha3` folder the Vita needs. It copies the game files and converts the movies and a few background images. It only reads your PC game folder and never changes it.

You need about **1.1 GB** free on the computer and the same on the Vita.

### 1. Install Python and FFmpeg

You need Python 3.8 or newer and FFmpeg 4.4 or newer.

**Windows** (open PowerShell, then close and reopen it when both are installed):

```powershell
winget install Python.Python.3.13
winget install Gyan.FFmpeg
```

**macOS** (with [Homebrew](https://brew.sh)):

```bash
brew install python ffmpeg
```

**Linux** (Debian or Ubuntu):

```bash
sudo apt install python3 ffmpeg
```

### 2. Run the script

1. Download [`prepare_data.py`](https://github.com/dtwnkhung/onimusha_3_vita/raw/main/tools/prepare_data.py) (right-click, then save the link).
2. Open a terminal in the folder where you saved it.
3. Run it with the path of your PC game folder, the one that contains `ONI3.exe` and `Image`.

Windows:

```powershell
python prepare_data.py "C:\Games\Onimusha 3"
```

macOS or Linux:

```bash
python3 prepare_data.py "/path/to/Onimusha 3"
```

This creates an `onimusha3` folder next to the script. Add `--out "D:\vita"` to create it somewhere else. If the script stops halfway, run it again and it continues from there.

The last lines should look like this:

```text
Done: 1241 game files, 8 movies, 15 backgrounds, 1036 MB.
```

If you see a warning about file counts, your PC copy is a different version or is missing files, and the port may not work with it.

## Installation

1. Copy the whole `onimusha3` folder to `ux0:data/` on your Vita, using USB or FTP in VitaShell.
2. Check that `ux0:data/onimusha3/Image/` exists. If you see two nested `onimusha3` folders, move the inner folder up one level.
3. Open **VitaShell**, select the `.vpk` from the [latest release](https://github.com/dtwnkhung/onimusha_3_vita/releases) and install it.
4. Launch **Onimusha 3** from LiveArea.

When updating, install the new VPK over the old one and keep your existing data folder and saves. You don't need to prepare the data again.

## Settings

Edit `ux0:data/onimusha3/config.ini`, then restart the game.

| Setting | What it does |
| --- | --- |
| `fps_limit=0` | No frame rate limit (default). Use `30` for a steadier 30 FPS. |
| `show_fps=1` | Show the performance display at startup. |
| `trainer=0` | Turn off the trainer shortcut. |

## Controls

| PS Vita | Action |
| --- | --- |
| Left stick / D-pad | Move / navigate menus |
| □ Square | Attack |
| △ Triangle | Use Oni magic |
| × Cross / ○ Circle | Interact, absorb souls, confirm or cancel. Follow the prompts for your language. |
| L | Guard |
| R | Lock on / ready weapon |
| START | Pause |
| SELECT | Open the status menu |
| Rear touchpad, upper left | Tap, release, then touch and hold again within 0.4 seconds to view the map |
| L + R + START | Show or hide the performance display |

## Trainer

Press **L + R + SELECT** during gameplay to open the trainer. Use **L / R** to switch tabs, **↑ / ↓** to move, **×** to select and **○** to close.

Cheats start **off**. For combat cheats, turn on **Trainer Mode (Master)** first, then enable the options you want.

| Tab | What you can do |
| --- | --- |
| Combat | Enable infinite HP, magic, Oni gauge or ammo. One-hit kills exclude bosses. |
| Stats | Add souls, upgrade owned gear or restore HP and MP. |
| Items | Restock healing items, talismans, jewels and ammo. |
| Warp | Jump to a selected area. Use a separate save when testing warps. |
| Checkpoint | Return to areas you have already visited, or start from a prepared test point. |
| System | Turn off all cheats or toggle the performance display. |

## Found a bug?

[Fill out the bug report](https://github.com/dtwnkhung/onimusha_3_vita/issues/new?template=bug_report.yml) with the steps to reproduce the problem. You can also describe what went wrong and include your build, location, screenshots, video or logs. The most useful logs are `boot.log` and `oni3_perf.log` in `ux0:data/onimusha3/`. If `oni3_perf.log` is missing, add `telemetry_log=1` to `config.ini`.

Please don't ask for game files or share them here.
