"""Interfaz de línea de comandos de RobloxLinux."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import Paths
from .deps import doctor_report
from .deploy import download_installer, fetch_version
from .hyperion import inspect_installed
from .launch import launch_player, status
from .prefix import (
    find_player_exe,
    init_prefix,
    install_winetricks_components,
    prefix_exists,
    run_installer,
)


def _paths() -> Paths:
    p = Paths()
    p.ensure()
    return p


def cmd_doctor(_args: argparse.Namespace) -> int:
    ok, report = doctor_report()
    print(report)
    print()
    print("Resultado:", "dependencias requeridas OK" if ok else "faltan dependencias requeridas")
    return 0 if ok else 1


def cmd_status(_args: argparse.Namespace) -> int:
    paths = _paths()
    st = status(paths)
    print(json.dumps(st, indent=2, ensure_ascii=False))
    if st["player_exe"]:
        scans = inspect_installed(paths.versions_dir)
        for s in scans:
            print(f"\nPE {s.path.name}: byfron={s.has_byfron} size={s.size}")
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    paths = _paths()
    print(f"Rutas: data={paths.data_dir} prefix={paths.wine_prefix}")

    if not prefix_exists(paths):
        print("→ Inicializando prefijo Wine…")
        init_prefix(paths)
    else:
        print("→ Prefijo ya existe.")

    if not args.skip_winetricks:
        print("→ winetricks (corefonts, vcrun2022, dxvk)…")
        ok, tail = install_winetricks_components(paths)
        print("  ", "OK" if ok else f"parcial/skip: {tail[-400:]}")

    print("→ Consultando versión oficial…")
    info = fetch_version()
    print(f"   {info.version}  {info.client_version_upload}")

    print("→ Descargando instalador desde setup.rbxcdn.com…")
    installer = download_installer(paths, info)
    print(f"   {installer} ({installer.stat().st_size} bytes)")

    print("→ Ejecutando instalador oficial (Wine)…")
    code, log_tail = run_installer(paths, installer, timeout=args.timeout)
    print(f"   exit={code}")
    if log_tail.strip():
        print(log_tail[-800:])

    exe = find_player_exe(paths)
    if exe:
        print(f"✓ Player instalado: {exe}")
        scans = inspect_installed(paths.versions_dir)
        for s in scans:
            note = " [contiene .byfron / Hyperion]" if s.has_byfron else ""
            print(f"  - {s.path.name}{note}")
        print(
            "\nNota: la presencia de Hyperion (.byfron) significa que el lanzamiento "
            "bajo Wine probablemente será bloqueado. Usa `robloxlinux launch` para verificar."
        )
        return 0
    print("✗ No se encontró RobloxPlayerBeta.exe tras la instalación.")
    return 1


def cmd_launch(args: argparse.Namespace) -> int:
    paths = _paths()
    result = launch_player(
        paths,
        uri=args.uri,
        timeout=args.timeout,
        use_uri=not args.no_uri,
    )
    print(f"exe: {result.exe}")
    print(f"exit: {result.exit_code}")
    print(f"log: {result.log_path}")
    print(f"{'BLOCKED' if result.diagnosis.hyperion_block else 'OK/OTHER'}: {result.diagnosis.summary}")
    for e in result.diagnosis.evidence:
        print(f"  · {e}")

    if result.diagnosis.hyperion_block:
        print(
            "\nEl obstáculo es Hyperion dentro del binario oficial de Roblox. "
            "Este proyecto no lo evita. Detalle en docs/FASE2-evaluacion.md."
        )
        return 2
    return 0 if result.ok else 1


def cmd_recheck(_args: argparse.Namespace) -> int:
    paths = _paths()
    print("Versión oficial actual:")
    try:
        info = fetch_version()
        print(f"  {info.version} ({info.client_version_upload})")
    except Exception as exc:  # noqa: BLE001
        print(f"  error: {exc}")
    print("\nInstalado:")
    exe = find_player_exe(paths)
    print(f"  {exe or 'nada'}")
    for s in inspect_installed(paths.versions_dir):
        print(f"  {s.path.name}: byfron={s.has_byfron}")
    return 0


def cmd_gui(_args: argparse.Namespace) -> int:
    from .gui import run_gui

    return run_gui()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="robloxlinux",
        description="Instala y diagnostica el Roblox Player oficial de Windows bajo Wine. No evades Hyperion.",
    )
    p.add_argument("--version", action="version", version=f"robloxlinux {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Detectar dependencias").set_defaults(func=cmd_doctor)
    sub.add_parser("status", help="Estado del prefijo y PE").set_defaults(func=cmd_status)

    ins = sub.add_parser("install", help="Prefijo + instalador oficial")
    ins.add_argument("--timeout", type=int, default=300)
    ins.add_argument("--skip-winetricks", action="store_true")
    ins.set_defaults(func=cmd_install)

    lau = sub.add_parser("launch", help="Lanzar Player y diagnosticar")
    lau.add_argument("--uri", default=None)
    lau.add_argument("--timeout", type=int, default=45)
    lau.add_argument("--no-uri", action="store_true")
    lau.set_defaults(func=cmd_launch)

    sub.add_parser("recheck", help="Revisar versión oficial vs instalado").set_defaults(
        func=cmd_recheck
    )
    sub.add_parser("gui", help="Abrir interfaz gráfica").set_defaults(func=cmd_gui)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "uri", None) is None and args.cmd == "launch":
        from .launch import DEFAULT_URI

        args.uri = DEFAULT_URI
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
