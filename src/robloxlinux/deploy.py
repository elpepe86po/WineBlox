"""Descarga del instalador oficial de Roblox Player (solo CDN Roblox)."""

from __future__ import annotations

import hashlib
import json
import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from .config import CDN_BASE, CLIENT_VERSION_URL, INSTALLER_NAME, Paths

UA = "RobloxLinux/0.1 (+official-channel; no-redistribution)"


@dataclass
class VersionInfo:
    version: str  # e.g. 0.749.0.7491426
    client_version_upload: str  # e.g. version-a6be0dc9d0dd480e


def fetch_version(timeout: float = 20.0) -> VersionInfo:
    req = urllib.request.Request(CLIENT_VERSION_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return VersionInfo(
        version=data.get("version", ""),
        client_version_upload=data.get("clientVersionUpload", ""),
    )


def installer_url(client_version_upload: str) -> str:
    return f"{CDN_BASE}/{client_version_upload}-{INSTALLER_NAME}"


def download_installer(paths: Paths, info: VersionInfo, progress=None) -> Path:
    """Descarga el instalador oficial. Verifica tamaño > 1 MB y cabecera MZ."""
    paths.ensure()
    dest = paths.download_dir / f"{info.client_version_upload}-{INSTALLER_NAME}"
    if dest.exists() and dest.stat().st_size > 1_000_000:
        if dest.read_bytes()[:2] == b"MZ":
            return dest

    url = installer_url(info.client_version_upload)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    tmp = dest.with_suffix(".part")
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as fh:
        total = int(resp.headers.get("Content-Length") or 0)
        read = 0
        while True:
            chunk = resp.read(1 << 16)
            if not chunk:
                break
            fh.write(chunk)
            read += len(chunk)
            if progress and total:
                progress(read, total)
    if tmp.stat().st_size < 1_000_000:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"Descarga sospechosamente pequeña desde {url}")
    head = tmp.read_bytes()[:2]
    if head != b"MZ":
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"No es un PE válido (MZ): {url}")
    tmp.replace(dest)
    return dest


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def parse_pkg_manifest(text: str) -> dict[str, tuple[str, int]]:
    """Parsea rbxPkgManifest: nombre, md5, size, size (líneas por paquete)."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    # First line may be "v0"
    idx = 0
    if lines and re.fullmatch(r"v\d+", lines[0]):
        idx = 1
    out: dict[str, tuple[str, int]] = {}
    while idx + 3 < len(lines) + 1 and idx + 2 < len(lines):
        name = lines[idx]
        md5 = lines[idx + 1]
        try:
            size = int(lines[idx + 2])
        except ValueError:
            break
        out[name] = (md5, size)
        idx += 3
    return out
