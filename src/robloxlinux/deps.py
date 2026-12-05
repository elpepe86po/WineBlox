"""Detección de dependencias del sistema (solo lectura)."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DepStatus:
    name: str
    ok: bool
    detail: str
    required: bool = True


def _which(name: str) -> str | None:
    return shutil.which(name)


def _run(cmd: list[str], timeout: float = 8.0) -> str:
    try:
        out = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return (out.stdout or out.stderr or "").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"error: {exc}"


def detect() -> list[DepStatus]:
    """Lista de dependencias relevantes para Player vía Wine."""
    results: list[DepStatus] = []

    wine = _which("wine")
    results.append(
        DepStatus(
            "wine",
            wine is not None,
            wine or "no encontrado (instalar paquete 'wine' de tu distro)",
            required=True,
        )
    )
    if wine:
        ver = _run([wine, "--version"], timeout=5)
        results[-1] = DepStatus("wine", True, ver, required=True)

    results.append(
        DepStatus(
            "winetricks",
            _which("winetricks") is not None,
            _which("winetricks") or "opcional (para vcrun/dxvk)",
            required=False,
        )
    )

    # Vulkan
    vulkan = _which("vulkaninfo")
    if vulkan:
        summary = _run([vulkan, "--summary"], timeout=10)
        ok = "apiVersion" in summary or "Instance Version" in summary or "VULKANINFO" in summary
        # Prefer explicit version line
        detail = "vulkaninfo OK"
        for line in summary.splitlines():
            if "Instance Version" in line or "apiVersion" in line:
                detail = line.strip()
                break
        results.append(DepStatus("vulkan", ok, detail, required=True))
    else:
        results.append(
            DepStatus("vulkan", False, "vulkaninfo no instalado (paquete vulkan-tools)", required=True)
        )

    # ntsync
    ntsync = Path("/dev/ntsync").exists()
    results.append(
        DepStatus(
            "ntsync",
            ntsync,
            "/dev/ntsync presente" if ntsync else "ausente (kernel ≥6.14 recomendado; opcional)",
            required=False,
        )
    )

    # Display / Hyprland
    session = os.environ.get("XDG_SESSION_TYPE", "")
    wayland = os.environ.get("WAYLAND_DISPLAY")
    display = os.environ.get("DISPLAY")
    results.append(
        DepStatus(
            "display",
            bool(wayland or display),
            f"XDG_SESSION_TYPE={session or '?'} WAYLAND_DISPLAY={wayland or '-'} DISPLAY={display or '-'}",
            required=True,
        )
    )

    # Disk space for prefix (~1 GB+)
    data = Path.home() / ".local" / "share"
    try:
        usage = shutil.disk_usage(data)
        free_gb = usage.free / (1024**3)
        results.append(
            DepStatus(
                "disk",
                free_gb >= 2.0,
                f"{free_gb:.1f} GiB libres en {data}",
                required=True,
            )
        )
    except OSError as exc:
        results.append(DepStatus("disk", False, str(exc), required=True))

    return results


def doctor_report() -> tuple[bool, str]:
    """Devuelve (all_required_ok, texto formateado)."""
    deps = detect()
    lines = []
    all_ok = True
    for d in deps:
        mark = "OK " if d.ok else ("FAIL" if d.required else "warn")
        if d.required and not d.ok:
            all_ok = False
        lines.append(f"[{mark:4}] {d.name:12} {d.detail}")
    return all_ok, "\n".join(lines)
