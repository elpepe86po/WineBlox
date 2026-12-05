# RobloxLinux / WineBlox

[Español](README.md) | **English** | [Русский](README.ru.md)

**Run the official Windows Roblox Player client on Linux (Wine) — no Android build, no binary patches, no Hyperion bypass.**

> **Status (2026-12):** official install works; **Player launch is blocked by Hyperion** (`STATUS_FATAL_APP_EXIT`). This project documents that wall precisely and is ready if Roblox changes policy.  
> **Studio** (Windows) can run today with [Vinegar](https://github.com/vinegarhq/vinegar) or [TuxBlox](https://github.com/tuxblox/tuxblox).

## Features

- Installer **from official Roblox CDNs only** (`setup.rbxcdn.com`)
- Isolated Wine prefix (no root)
- Dependency detection (Wine, Vulkan, NTSync, Wayland/Hyprland)
- Honest diagnosis of the **Hyperion** block (PE section `.byfron`)
- CLI + **GTK4/libadwaita GUI** (Hyprland-friendly)
- Unit tests with no network

## Structure

```
RobloxLinux/
├── docs/
│   ├── FASE1-investigacion.md
│   └── FASE2-evaluacion.md
├── src/robloxlinux/
├── packaging/
├── scripts/
├── tests/
├── README.md          # Español
├── README.en.md       # English
├── README.ru.md       # Русский
├── LICENSE
└── .gitignore
```

## Requirements

- x86_64, GPU with Vulkan (AMD/RADV recommended)
- `wine` on PATH
- Optional: `winetricks` (fonts, vcrun2022, DXVK)
- Hyprland/Wayland or X11

## Install (user-level, no root)

```bash
git clone <repo>
cd RobloxLinux
./scripts/install-user.sh
robloxlinux doctor
```

## Usage

```bash
robloxlinux doctor     # dependencies
robloxlinux install    # prefix + official installer
robloxlinux launch     # launch and diagnose
robloxlinux status     # PE / .byfron status
robloxlinux recheck    # official version vs installed
robloxlinux gui        # GUI
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Docs

| Document | Content |
|---|---|
| [FASE1-investigacion.md](docs/FASE1-investigacion.md) | Windows client, Wine, Hyperion, projects, graphics |
| [FASE2-evaluacion.md](docs/FASE2-evaluacion.md) | What works, what doesn't, risks, unlock path |

## Constraints

- No Hyperion disable/evasion/patching
- No Roblox binary modification
- Official Roblox CDNs only
- No cookies or credentials exposed
- No Hyprland config changes

## The obstacle (short answer)

**Hyperion** inside `RobloxPlayerBeta.exe` detects Wine and aborts the process.  
For this to work, **Roblox would have to make Hyperion Wine-compatible**. No documented bypass exists (2026); none is implemented here.

## License

MIT — see [LICENSE](LICENSE).  
Roblox is a trademark of Roblox Corporation; this project is not affiliated with Roblox.
