"""Rutas y configuración de RobloxLinux (solo usuario, sin root)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _xdg(data_home: Path | None = None) -> Path:
    if data_home:
        return data_home
    env = os.environ.get("XDG_DATA_HOME")
    if env:
        return Path(env)
    return Path.home() / ".local" / "share"


@dataclass
class Paths:
    """Contenedor de rutas del proyecto."""

    data_dir: Path = field(default_factory=lambda: _xdg() / "robloxlinux")
    wine_prefix: Path | None = None
    log_dir: Path | None = None
    download_dir: Path | None = None

    def __post_init__(self) -> None:
        # Override: ROBLOXLINUX_PREFIX (p. ej. ~/.wine-roblox de un experimento previo)
        env_prefix = os.environ.get("ROBLOXLINUX_PREFIX")
        if env_prefix:
            self.wine_prefix = Path(env_prefix).expanduser()
        elif self.wine_prefix is None:
            # Compatibilidad: si ya existe un prefijo de experimento, úsalo
            legacy = Path.home() / ".wine-roblox"
            if (legacy / "system.reg").is_file():
                self.wine_prefix = legacy
            else:
                self.wine_prefix = self.data_dir / "wineprefix"
        if self.log_dir is None:
            self.log_dir = self.data_dir / "logs"
        if self.download_dir is None:
            self.download_dir = self.data_dir / "downloads"

    def ensure(self) -> None:
        for p in (self.data_dir, self.log_dir, self.download_dir):
            p.mkdir(parents=True, exist_ok=True)

    @property
    def versions_dir(self) -> Path:
        # Windows layout inside the prefix
        user = self._windows_user()
        return (
            self.wine_prefix
            / "drive_c"
            / "users"
            / user
            / "AppData"
            / "Local"
            / "Roblox"
            / "Versions"
        )

    @property
    def roblox_local(self) -> Path:
        user = self._windows_user()
        return (
            self.wine_prefix
            / "drive_c"
            / "users"
            / user
            / "AppData"
            / "Local"
            / "Roblox"
        )

    def _windows_user(self) -> str:
        # Wine maps the Linux user name
        return Path.home().name


# CDN oficiales — no usar fuentes de terceros
CLIENT_VERSION_URL = (
    "https://clientsettingscdn.roblox.com/v2/client-version/WindowsPlayer"
)
CDN_BASE = "https://setup.rbxcdn.com"
INSTALLER_NAME = "RobloxPlayerInstaller.exe"
