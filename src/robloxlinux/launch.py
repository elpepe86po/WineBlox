"""Lanzamiento del Player oficial con captura de logs y diagnóstico."""

from __future__ import annotations

import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from .config import Paths
from .hyperion import LaunchDiagnosis, analyze_wine_log, inspect_installed, pe_sections
from .prefix import find_player_exe, wine_env

DEFAULT_URI = (
    "roblox-player:1+launchmode:play+robloxLocale:en_us"
    "+gameLocale:en_us+LaunchExp:InApp"
)


@dataclass
class LaunchResult:
    ok: bool
    exit_code: int | None
    diagnosis: LaunchDiagnosis
    log_path: Path
    exe: Path | None


def launch_player(
    paths: Paths,
    uri: str = DEFAULT_URI,
    timeout: int = 45,
    use_uri: bool = True,
) -> LaunchResult:
    paths.ensure()
    exe = find_player_exe(paths)
    if exe is None:
        diag = LaunchDiagnosis(
            hyperion_block=False,
            exit_code=None,
            status_fatal=False,
            summary="No se encontró RobloxPlayerBeta.exe. Ejecuta `robloxlinux install`.",
            evidence=["player missing"],
        )
        log_path = paths.log_dir / "launch-missing.log"
        log_path.write_text(diag.summary + "\n", encoding="utf-8")
        return LaunchResult(False, None, diag, log_path, None)

    # PE scan (read-only) for evidence
    scans = inspect_installed(paths.versions_dir)
    pe_notes = []
    for s in scans:
        flag = " .byfron" if s.has_byfron else ""
        pe_notes.append(f"{s.path.name}: sections={s.sections}{flag}")

    env = wine_env(paths)
    env["WINEDEBUG"] = "+timestamp,+seh"
    cmd = ["wine", str(exe)]
    if use_uri:
        cmd.append(uri)

    log_path = paths.log_dir / f"launch-{time.strftime('%Y%m%d-%H%M%S')}.log"
    try:
        proc = subprocess.run(
            cmd,
            env=env,
            timeout=timeout,
            capture_output=True,
            text=True,
            check=False,
        )
        exit_code = proc.returncode
        log_text = (proc.stderr or "") + "\n" + (proc.stdout or "")
    except subprocess.TimeoutExpired as exc:
        exit_code = 124
        log_text = ((exc.stderr or b"") if isinstance(exc.stderr, bytes) else (exc.stderr or ""))  # type: ignore
        if isinstance(log_text, bytes):
            log_text = log_text.decode("utf-8", errors="replace")
        log_text += "\n[timeout]\n"

    header = "\n".join(pe_notes) + "\n"
    full_log = header + log_text
    log_path.write_text(full_log, encoding="utf-8")

    diag = analyze_wine_log(full_log, exit_code)
    # Strengthen Hyperion conclusion if PE has .byfron and hard error present
    if any(s.has_byfron for s in scans) and diag.status_fatal:
        diag.hyperion_block = True
        if "sección .byfron en binario oficial" not in diag.evidence:
            diag.evidence.append("sección .byfron en binario oficial (lectura PE)")

    # Heuristic success: long-running process without hard error — we use timeout as "still running"
    ok = (not diag.hyperion_block) and exit_code in (0, 124)
    if exit_code == 124 and not diag.hyperion_block:
        diag.summary = "El proceso siguió vivo hasta el timeout (posible ventana abierta)."
        ok = True

    return LaunchResult(ok, exit_code, diag, log_path, exe)


def status(paths: Paths) -> dict:
    exe = find_player_exe(paths)
    scans = inspect_installed(paths.versions_dir)
    return {
        "prefix": str(paths.wine_prefix),
        "prefix_exists": (paths.wine_prefix / "system.reg").is_file(),
        "player_exe": str(exe) if exe else None,
        "pe_scans": [
            {
                "path": str(s.path),
                "has_byfron": s.has_byfron,
                "sections": s.sections,
                "size": s.size,
                "error": s.error,
            }
            for s in scans
        ],
    }
