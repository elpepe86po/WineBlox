"""Detección de Hyperion/Byfron sin modificar binarios.

Solo lectura de secciones PE y de logs de Wine.
Nunca parchea ni altera archivos de Roblox.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path

# STATUS_FATAL_APP_EXIT
STATUS_FATAL_APP_EXIT = 0x50000018
HYPERION_SECTION = ".byfron"


@dataclass
class PeScan:
    path: Path
    sections: list[str]
    has_byfron: bool
    size: int
    error: str | None = None


def pe_sections(path: Path) -> PeScan:
    """Lee nombres de secciones de un PE (solo lectura)."""
    try:
        data = path.read_bytes()
        if data[:2] != b"MZ":
            return PeScan(path, [], False, len(data), "no PE (MZ)")
        e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
        if data[e_lfanew : e_lfanew + 4] != b"PE\0\0":
            return PeScan(path, [], False, len(data), "firma PE inválida")
        nsec = struct.unpack_from("<H", data, e_lfanew + 6)[0]
        optsize = struct.unpack_from("<H", data, e_lfanew + 20)[0]
        sec_off = e_lfanew + 24 + optsize
        names: list[str] = []
        for i in range(nsec):
            off = sec_off + i * 40
            raw = data[off : off + 8]
            name = raw.split(b"\0")[0].decode("latin1", errors="replace")
            names.append(name)
        return PeScan(path, names, HYPERION_SECTION in names, len(data))
    except OSError as exc:
        return PeScan(path, [], False, 0, str(exc))


@dataclass
class LaunchDiagnosis:
    hyperion_block: bool
    exit_code: int | None
    status_fatal: bool
    summary: str
    evidence: list[str]


def analyze_wine_log(log_text: str, exit_code: int | None) -> LaunchDiagnosis:
    evidence: list[str] = []
    status_fatal = f"{STATUS_FATAL_APP_EXIT:x}" in log_text.lower() or "0x50000018" in log_text.lower()
    if "NtRaiseHardError" in log_text and status_fatal:
        evidence.append("NtRaiseHardError 0x50000018 (STATUS_FATAL_APP_EXIT)")
    if "NtRaiseHardError" in log_text and not status_fatal:
        # still capture any hard error
        for line in log_text.splitlines():
            if "NtRaiseHardError" in line:
                evidence.append(line.strip()[:200])
    if exit_code in (187, 0xBB):
        evidence.append(f"exit code {exit_code} (coincide con bloqueo observado)")
    if "InstallerFailedToLaunchClient" in log_text:
        evidence.append("InstallerFailedToLaunchClient (cliente no señaló arranque)")

    # Heurística: hard error fatal + exit 187 = bloqueo Hyperion observado
    hyperion = bool(status_fatal and (exit_code in (187, 0xBB, None) or "NtRaiseHardError" in log_text))
    if hyperion and not evidence:
        evidence.append("firma combinada STATUS_FATAL_APP_EXIT + salida anormal")

    if hyperion:
        summary = (
            "BLOQUEO HYPERION: el cliente oficial aborta bajo Wine "
            "(STATUS_FATAL_APP_EXIT). No es un fallo de DXVK ni de dependencias."
        )
    elif exit_code == 0:
        summary = "Proceso terminó con código 0 (revisar si hubo ventana jugable)."
        evidence.append("exit 0")
    else:
        summary = f"Salida anormal (exit={exit_code}) sin firma clara de Hyperion."
        if exit_code is not None:
            evidence.append(f"exit={exit_code}")

    return LaunchDiagnosis(
        hyperion_block=hyperion,
        exit_code=exit_code,
        status_fatal=status_fatal,
        summary=summary,
        evidence=evidence,
    )


def inspect_installed(paths_versions: Path) -> list[PeScan]:
    scans: list[PeScan] = []
    if not paths_versions.is_dir():
        return scans
    for exe in paths_versions.glob("version-*/RobloxPlayerBeta.exe"):
        scans.append(pe_sections(exe))
    for dll in paths_versions.glob("version-*/RobloxPlayerBeta.dll"):
        scans.append(pe_sections(dll))
    return scans
