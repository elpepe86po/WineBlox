"""GUI GTK4/libadwaita para RobloxLinux (compatible Hyprland/Wayland)."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, GLib, Gtk  # noqa: E402

from . import __version__  # noqa: E402
from .config import Paths  # noqa: E402
from .deps import detect  # noqa: E402
from .deploy import fetch_version  # noqa: E402
from .launch import launch_player, status  # noqa: E402
from .prefix import find_player_exe, init_prefix, prefix_exists  # noqa: E402


class DoctorRow(Adw.ActionRow):
    def __init__(self, name: str, detail: str, ok: bool, required: bool):
        super().__init__()
        self.set_title(name)
        self.set_subtitle(detail)
        if ok:
            icon = "emblem-ok-symbolic"
        elif required:
            icon = "dialog-error-symbolic"
        else:
            icon = "dialog-warning-symbolic"
        img = Gtk.Image.new_from_icon_name(icon)
        img.set_valign(Gtk.Align.CENTER)
        self.add_suffix(img)


class RobloxLinuxWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application):
        super().__init__(application=app, title="RobloxLinux")
        self.set_default_size(720, 560)
        self.paths = Paths()
        self.paths.ensure()

        toolbar = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle.new("RobloxLinux", "Player oficial Windows · Wine"))
        toolbar.add_top_bar(header)

        page = Adw.PreferencesPage()
        page.set_title("Estado")

        # --- Diagnóstico ---
        grp_diag = Adw.PreferencesGroup(title="Diagnóstico del sistema")
        page.add(grp_diag)
        self.diag_rows: list[DoctorRow] = []
        for d in detect():
            row = DoctorRow(d.name, d.detail, d.ok, d.required)
            self.diag_rows.append(row)
            grp_diag.add(row)

        # --- Instalación ---
        grp_inst = Adw.PreferencesGroup(title="Cliente oficial")
        page.add(grp_inst)

        self.row_version = Adw.ActionRow(title="Versión oficial", subtitle="—")
        grp_inst.add(self.row_version)

        self.row_player = Adw.ActionRow(title="RobloxPlayerBeta.exe", subtitle="—")
        grp_inst.add(self.row_player)

        self.row_pe = Adw.ActionRow(title="Hyperion (.byfron)", subtitle="—")
        grp_inst.add(self.row_pe)

        btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        btn_box.set_margin_top(8)
        btn_box.set_margin_bottom(8)

        self.btn_install = Gtk.Button(label="Instalar / Actualizar")
        self.btn_install.add_css_class("suggested-action")
        self.btn_install.connect("clicked", self.on_install)
        btn_box.append(self.btn_install)

        self.btn_launch = Gtk.Button(label="Lanzar Player")
        self.btn_launch.add_css_class("destructive-action")
        self.btn_launch.connect("clicked", self.on_launch)
        btn_box.append(self.btn_launch)

        self.btn_refresh = Gtk.Button(label="Actualizar estado")
        self.btn_refresh.connect("clicked", lambda *_: self.refresh())
        btn_box.append(self.btn_refresh)

        wrap = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        wrap.append(btn_box)
        grp_inst.add(wrap)

        # --- Resultado ---
        grp_out = Adw.PreferencesGroup(title="Último resultado")
        page.add(grp_out)
        self.row_out = Adw.ActionRow(title="—", subtitle="Sin lanzamientos aún")
        grp_out.add(self.row_out)

        # --- Aviso ---
        grp_note = Adw.PreferencesGroup(title="Límite conocido")
        page.add(grp_note)
        note = Adw.ActionRow(
            title="Hyperion bloquea Player bajo Wine",
            subtitle=(
                "El binario oficial contiene .byfron y aborta con STATUS_FATAL_APP_EXIT. "
                "Este programa no evita ese bloqueo. Studio sí puede correr con Wine "
                "(Vinegar/TuxBlox). Detalle en docs/FASE2-evaluacion.md."
            ),
        )
        note.set_icon_name("dialog-information-symbolic")
        grp_note.add(note)

        toolbar.set_content(page)
        self.set_content(toolbar)
        GLib.idle_add(self.refresh)

    def refresh(self) -> bool:
        # deps
        for row, d in zip(self.diag_rows, detect()):
            row.set_subtitle(d.detail)
            if d.ok:
                icon = "emblem-ok-symbolic"
            elif d.required:
                icon = "dialog-error-symbolic"
            else:
                icon = "dialog-warning-symbolic"
            # update suffix image
            for child in list(row.get_last_child() or []):
                pass
            img = Gtk.Image.new_from_icon_name(icon)
            img.set_valign(Gtk.Align.CENTER)
            row.add_suffix(img)

        try:
            info = fetch_version(timeout=10)
            self.row_version.set_subtitle(f"{info.version} · {info.client_version_upload}")
        except Exception as exc:  # noqa: BLE001
            self.row_version.set_subtitle(f"error: {exc}")

        exe = find_player_exe(self.paths)
        self.row_player.set_subtitle(str(exe) if exe else "no instalado")

        if exe:
            from .hyperion import inspect_installed

            scans = inspect_installed(self.paths.versions_dir)
            if any(s.has_byfron for s in scans):
                self.row_pe.set_subtitle("Detectado en binario oficial (esperado)")
                self.row_pe.set_icon_name("dialog-warning-symbolic")
            else:
                self.row_pe.set_subtitle("No encontrado")
                self.row_pe.set_icon_name("emblem-ok-symbolic")
        else:
            self.row_pe.set_subtitle("—")
        return False

    def on_install(self, *_args) -> None:
        self.btn_install.set_sensitive(False)
        self.row_out.set_title("Instalando…")
        self.row_out.set_subtitle("Prefijo + CDN oficial (puede tardar)")
        GLib.idle_add(self._install_worker)

    def _install_worker(self) -> bool:
        try:
            if not prefix_exists(self.paths):
                init_prefix(self.paths)
            from .deploy import download_installer

            info = fetch_version()
            installer = download_installer(self.paths, info)
            from .prefix import run_installer

            code, _ = run_installer(self.paths, installer, timeout=300)
            exe = find_player_exe(self.paths)
            if exe:
                self.row_out.set_title("Instalación completada")
                self.row_out.set_subtitle(f"exit={code} · {exe.name}")
            else:
                self.row_out.set_title("Instalación incompleta")
                self.row_out.set_subtitle(f"exit={code} · falta RobloxPlayerBeta.exe")
        except Exception as exc:  # noqa: BLE001
            self.row_out.set_title("Error de instalación")
            self.row_out.set_subtitle(str(exc))
        self.btn_install.set_sensitive(True)
        GLib.idle_add(self.refresh)
        return False

    def on_launch(self, *_args) -> None:
        self.btn_launch.set_sensitive(False)
        self.row_out.set_title("Lanzando…")
        self.row_out.set_subtitle("Capturando diagnóstico Wine")
        GLib.idle_add(self._launch_worker)

    def _launch_worker(self) -> bool:
        try:
            result = launch_player(self.paths, timeout=40)
            if result.diagnosis.hyperion_block:
                self.row_out.set_title("Bloqueado por Hyperion")
            elif result.ok:
                self.row_out.set_title("Lanzamiento sin bloqueo detectado")
            else:
                self.row_out.set_title("Fallo de lanzamiento")
            ev = "; ".join(result.diagnosis.evidence[:3]) or result.diagnosis.summary
            self.row_out.set_subtitle(ev)
        except Exception as exc:  # noqa: BLE001
            self.row_out.set_title("Error")
            self.row_out.set_subtitle(str(exc))
        self.btn_launch.set_sensitive(True)
        return False


def run_gui() -> int:
    app = Adw.Application(application_id="dev.juanp.RobloxLinux")
    app.connect("activate", _on_activate)
    return app.run(None)


def _on_activate(app: Adw.Application) -> None:
    win = RobloxLinuxWindow(app)
    win.present()
