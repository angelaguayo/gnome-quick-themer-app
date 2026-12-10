"""
System & Diagnostics Page — Health checks with 1-click fixes,
Vanilla GNOME snapshot backup/restore, and full theme reset.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw

from studio.services import diagnostics, system_settings


class SystemPage(Adw.PreferencesPage):
    """Diagnostics, snapshots, and factory reset controls."""

    def __init__(self, on_reset_all, on_toast):
        super().__init__()
        self.on_reset_all = on_reset_all
        self.on_toast = on_toast

        # Group 1: Diagnostics
        self.diag_group = Adw.PreferencesGroup(
            title="Diagnóstico del Sistema",
            description="Verifica dependencias y permisos para que el temado funcione al 100%.",
        )
        refresh_btn = Gtk.Button(icon_name="view-refresh-symbolic", tooltip_text="Volver a comprobar")
        refresh_btn.add_css_class("flat")
        refresh_btn.connect("clicked", lambda _b: self.refresh_diagnostics())
        self.diag_group.set_header_suffix(refresh_btn)
        self._diag_rows: list[Gtk.Widget] = []
        self.add(self.diag_group)

        # Group 2: Backups & Reset
        backup_group = Adw.PreferencesGroup(
            title="Respaldo y Restauración",
            description="Guarda tu estado actual o vuelve al aspecto original de GNOME.",
        )

        snap_row = Adw.ActionRow(
            title="Guardar Snapshot Actual",
            subtitle="Respalda iconos, fuentes, cursor, tema y fondos actuales",
        )
        snap_btn = Gtk.Button(label="Guardar Ahora")
        snap_btn.set_valign(Gtk.Align.CENTER)
        snap_btn.connect("clicked", self._on_save_snapshot)
        snap_row.add_suffix(snap_btn)
        backup_group.add(snap_row)

        restore_row = Adw.ActionRow(
            title="Restaurar Snapshot Guardado",
            subtitle="Aplica el respaldo guardado de fuentes, iconos, cursores y WM",
        )
        restore_btn = Gtk.Button(label="Restaurar Snapshot")
        restore_btn.set_valign(Gtk.Align.CENTER)
        restore_btn.connect("clicked", self._on_restore_snapshot)
        restore_row.add_suffix(restore_btn)
        backup_group.add(restore_row)

        vanilla_row = Adw.ActionRow(
            title="Restablecer GNOME de Fábrica (Vanilla)",
            subtitle="Elimina overrides GTK4/Flatpak/Firefox y vuelve a Adwaita predeterminado",
        )
        vanilla_btn = Gtk.Button(label="Restablecer Todo")
        vanilla_btn.set_valign(Gtk.Align.CENTER)
        vanilla_btn.add_css_class("destructive-action")
        vanilla_btn.connect("clicked", lambda _b: self.on_reset_all())
        vanilla_row.add_suffix(vanilla_btn)
        backup_group.add(vanilla_row)
        self.add(backup_group)

        self.refresh_diagnostics()

    def refresh_diagnostics(self):
        for r in self._diag_rows:
            self.diag_group.remove(r)
        self._diag_rows.clear()

        for item in diagnostics.run_diagnostics():
            row = Adw.ActionRow(title=item.title, subtitle=item.subtitle)
            icon_name = "emblem-ok-symbolic" if item.ok else "dialog-warning-symbolic"
            icon = Gtk.Image.new_from_icon_name(icon_name)
            icon.add_css_class("success" if item.ok else "warning")
            row.add_prefix(icon)

            if item.fixable:
                fix_btn = Gtk.Button(label=item.fix_label)
                fix_btn.set_valign(Gtk.Align.CENTER)
                fix_btn.add_css_class("suggested-action")
                fix_btn.connect("clicked", self._on_fix_clicked, item.id)
                row.add_suffix(fix_btn)

            self.diag_group.add(row)
            self._diag_rows.append(row)

    def _on_fix_clicked(self, _btn, item_id: str):
        ok, msg = diagnostics.apply_fix(item_id)
        self.on_toast(msg)
        if ok:
            self.refresh_diagnostics()

    def _on_save_snapshot(self, _btn):
        if system_settings.save_snapshot():
            self.on_toast("Snapshot del sistema guardado correctamente.")
        else:
            self.on_toast("No se pudo guardar el snapshot.")

    def _on_restore_snapshot(self, _btn):
        if not system_settings.has_snapshot():
            self.on_toast("No hay ningún snapshot guardado todavía.")
            return
        if system_settings.restore_snapshot():
            self.on_toast("Snapshot restaurado.")
        else:
            self.on_toast("Error al restaurar el snapshot.")
