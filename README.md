# Onimusha 3: Demon Siege — PS Vita

**Test build** · [Report a bug](https://github.com/dtwnkhung/onimusha_3_vita/issues/new?template=bug_report.yml)

## Requirements

- A PS Vita with homebrew enabled (HENkaku/taiHEN) and **VitaShell**.
- **`libshacccg.suprx`** for graphics. In VitaShell, check for `ur0:data/libshacccg.suprx`. If it's already there, skip the setup below.
- **No extra `.skprx` plugins are required** for this build. You don’t need to install `kubridge.skprx` or `fd_fix.skprx` for this game.

### If libshacccg.suprx is missing

1. Make sure **PSM Runtime** is updated to **2.01**.
2. Follow the [ShaRKF00D instructions](https://github.com/OsirizX/ShaRKF00D#readme) to install and run the tool. Wait for it to close.
3. Check that `ur0:data/libshacccg.suprx` now exists. The game loads it directly, so leave `tai/config.txt` unchanged.

## Installation

1. Copy the prepared `onimusha3` data folder to `ux0:data/` on your Vita.
2. Check that `ux0:data/onimusha3/Image/` exists. If you see two nested `onimusha3` folders, move the inner folder up one level.
3. Open **VitaShell**, select the test `.vpk` and install it.
4. Launch **Onimusha 3** from LiveArea.

The VPK and game data are distributed separately. When updating the VPK, keep your existing data and saves.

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
| System | Turn off all cheats or toggle the performance display. |

## Found a bug?

[Fill out the bug report](https://github.com/dtwnkhung/onimusha_3_vita/issues/new?template=bug_report.yml) with the steps to reproduce the problem. You can also describe what went wrong and include your build, location, screenshots, video or logs.
