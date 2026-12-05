"""Gestión del prefijo Wine (creación, DXVK opcional, sin root)."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .config import Paths


def wine_env(paths: Paths) -> dict[str, str]:
    env = os.environ.copy()
    env["WINEPREFIX"] = str(paths.wine_prefix)
    env["WINEARCH"] = "win64"
    env.setdefault("WINEDEBUG", "-all")
    # Prefer XWayland for games by default; Hyprland sets DISPLAY
    return env


def prefix_exists(paths: Paths) -> bool:
    return (paths.wine_prefix / "system.reg").is_file()


def init_prefix(paths: Paths, windows_version: str = "win10") -> None:
    paths.ensure()
    env = wine_env(paths)
    if not prefix_exists(paths):
        subprocess.run(
            ["wine", "wineboot", "--init"],
            env=env,
            check=True,
            timeout=180,
            capture_output=True,
            text=True,
        )
    subprocess.run(
        ["wine", "winecfg", "-v", windows_version],
        env=env,
        check=False,
        timeout=60,
        capture_output=True,
        text=True,
    )


def install_winetricks_components(paths: Paths, components: list[str] | None = None) -> tuple[bool, str]:
    """Instala corefonts/vcrun2022/dxvk si winetricks existe. Best-effort."""
    components = components or ["corefonts", "vcrun2022", "dxvk"]
    if not subprocess.run(["which", "winetricks"], capture_output=True).returncode == 0:
        return False, "winetricks no está instalado (opcional)"
    env = wine_env(paths)
    try:
        proc = subprocess.run(
            ["winetricks", "-q", *components],
            env=env,
            timeout=600,
            capture_output=True,
            text=True,
            check=False,
        )
        ok = proc.returncode == 0
        tail = (proc.stdout or proc.stderr or "")[-2000:]
        return ok, tail
    except subprocess.TimeoutExpired:
        return False, "timeout en winetricks"


def find_player_exe(paths: Paths) -> Path | None:
    versions = paths.versions_dir
    if not versions.is_dir():
        return None
    # Prefer newest version-* directory
    candidates = sorted(
        (p for p in versions.glob("version-*") if p.is_dir()),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for c in candidates:
        exe = c / "RobloxPlayerBeta.exe"
        if exe.is_file():
            return exe
    return None


def find_studio_exe(paths: Paths) -> Path | None:
    versions = paths.versions_dir
    if not versions.is_dir():
        return None
    for c in sorted(versions.glob("version-*"), key=lambda p: p.stat().st_mtime, reverse=True):
        for name in ("RobloxStudioBeta.exe", "RobloxStudio.exe"):
            exe = c / name
            if exe.is_file():
                return exe
    return None


def run_installer(paths: Paths, installer: Path, timeout: int = 300) -> tuple[int, str]:
    env = wine_env(paths)
    try:
        proc = subprocess.run(
            ["wine", str(installer)],
            env=env,
            timeout=timeout,
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode, (proc.stderr or "")[-4000:]
    except subprocess.TimeoutExpired:
        return 124, "timeout"
