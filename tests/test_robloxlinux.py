"""Tests unitarios de RobloxLinux (sin red ni Wine obligatorios)."""

from __future__ import annotations

import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from robloxlinux.config import Paths  # noqa: E402
from robloxlinux.deploy import installer_url, parse_pkg_manifest  # noqa: E402
from robloxlinux.deps import detect, doctor_report  # noqa: E402
from robloxlinux.hyperion import (  # noqa: E402
    HYPERION_SECTION,
    analyze_wine_log,
    pe_sections,
)
from robloxlinux.prefix import find_player_exe, prefix_exists  # noqa: E402


class TestConfig(unittest.TestCase):
    def test_paths_ensure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Paths(data_dir=Path(tmp) / "data")
            p.ensure()
            self.assertTrue(p.data_dir.is_dir())
            self.assertTrue(p.log_dir.is_dir())
            self.assertTrue(p.download_dir.is_dir())

    def test_installer_url_official_cdn(self) -> None:
        url = installer_url("version-abc123")
        self.assertTrue(url.startswith("https://setup.rbxcdn.com/"))
        self.assertTrue(url.endswith("-RobloxPlayerInstaller.exe"))


class TestDeploy(unittest.TestCase):
    def test_parse_pkg_manifest(self) -> None:
        text = "v0\nRobloxApp.zip\n044ef1d9fbf27f83f715f9e5cca0d21e\n140054008\n177362475\n"
        out = parse_pkg_manifest(text)
        self.assertIn("RobloxApp.zip", out)
        md5, size = out["RobloxApp.zip"]
        self.assertEqual(md5, "044ef1d9fbf27f83f715f9e5cca0d21e")
        self.assertEqual(size, 140054008)


class TestHyperion(unittest.TestCase):
    def test_analyze_fatal_app_exit(self) -> None:
        log = "033c:fixme:ntdll:NtRaiseHardError 0x50000018 4 0x3"
        diag = analyze_wine_log(log, 187)
        self.assertTrue(diag.hyperion_block)
        self.assertTrue(diag.status_fatal)
        self.assertTrue(any("0x50000018" in e or "STATUS_FATAL" in e for e in diag.evidence))

    def test_analyze_clean_exit(self) -> None:
        diag = analyze_wine_log("", 0)
        self.assertFalse(diag.hyperion_block)

    def test_pe_sections_fake_mz(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fake.exe"
            # Minimal invalid PE with MZ only
            p.write_bytes(b"MZ" + b"\x00" * 64)
            scan = pe_sections(p)
            self.assertFalse(scan.has_byfron)
            self.assertIsNotNone(scan.error)

    def test_pe_sections_with_byfron(self) -> None:
        """Construye un PE mínimo con sección .byfron."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.exe"
            # DOS header
            dos = bytearray(64)
            dos[0:2] = b"MZ"
            struct.pack_into("<I", dos, 0x3C, 64)  # e_lfanew
            # PE signature + COFF
            pe = bytearray(24)
            pe[0:4] = b"PE\0\0"
            struct.pack_into("<H", pe, 4, 0x8664)  # machine
            struct.pack_into("<H", pe, 6, 1)  # nsec
            struct.pack_into("<H", pe, 20, 0)  # opt header size 0 for simplicity
            # Section header 40 bytes
            sec = bytearray(40)
            sec[0:8] = b".byfron\0"
            path.write_bytes(bytes(dos) + bytes(pe) + bytes(sec))
            scan = pe_sections(path)
            self.assertTrue(scan.has_byfron)
            self.assertIn(HYPERION_SECTION, scan.sections)


class TestDeps(unittest.TestCase):
    def test_detect_returns_rows(self) -> None:
        deps = detect()
        names = {d.name for d in deps}
        self.assertIn("wine", names)
        self.assertIn("vulkan", names)

    def test_doctor_text(self) -> None:
        ok, text = doctor_report()
        self.assertIsInstance(ok, bool)
        self.assertIn("wine", text)


class TestPrefix(unittest.TestCase):
    def test_missing_prefix_no_player(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Paths(data_dir=Path(tmp) / "d", wine_prefix=Path(tmp) / "p")
            p.ensure()
            self.assertFalse(prefix_exists(p))
            self.assertIsNone(find_player_exe(p))


if __name__ == "__main__":
    unittest.main()
