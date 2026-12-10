"""
Studio Page — Full palette editor, Material-You wallpaper color extractor,
and JSON import/export.
"""

import json
import os
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, Gdk, Gio

from engine import presets as presets_mgr
from studio.services import palette_extractor


COLOR_FIELDS = [
    ("accent_color", "Color de Acento", "Botones primarios, switches y selección activa"),
    ("accent_fg", "Texto sobre Acento", "Color de texto dentro de botones de acento"),
    ("accent_secondary", "Acento Secundario", "Detalles de calendario, dock y SVGs"),
    ("window_bg", "Fondo de Ventana", "Superficie principal de aplicaciones"),
    ("sidebar_bg", "Fondo de Barra Lateral", "Paneles laterales en Archivos y Configuración"),
    ("headerbar_bg", "Fondo de Barra Superior", "Headerbar y barra de título"),
    ("surface_elevated", "Superficie Elevada", "Tarjetas, popovers y listas"),
    ("text_primary", "Texto Principal", "Etiquetas y contenido legible"),
    ("text_muted", "Texto Atenuado", "Subtítulos y descripciones"),
    ("border_color", "Borde Normal", "Contorno de ventanas y tarjetas"),
    ("border_active", "Borde Activo / Focus", "Contorno al enfocar controles"),
    ("destructive_color", "Color Destructivo", "Alertas de error o eliminación"),
    ("warning_color", "Color de Advertencia", "Indicadores de precaución"),
    ("info_color", "Color Informativo", "Estados informativos y badges"),
]


class StudioPage(Adw.PreferencesPage):
    """Deep color & palette customization studio."""

    def __init__(self, get_config, update_config, on_presets_changed, on_toast):
        super().__init__()
        self.get_config = get_config
        self.update_config = update_config
        self.on_presets_changed = on_presets_changed
        self.on_toast = on_toast
        self._color_buttons: dict[str, Gtk.ColorDialogButton] = {}
        self._syncing = False

        # Group 1: Material-You Wallpaper Extractor & Import/Export
        tools_group = Adw.PreferencesGroup(
            title="Generación Inteligente e Intercambio",
            description="Extrae una paleta armónica desde cualquier imagen o comparte archivos JSON.",
        )

        extract_row = Adw.ActionRow(
            title="Extraer paleta desde imagen",
            subtitle="Genera colores de acento y superficies desde tu wallpaper favorito",
        )
        extract_btn = Gtk.Button(label="Elegir imagen…")
        extract_btn.set_valign(Gtk.Align.CENTER)
        extract_btn.add_css_class("suggested-action")
        extract_btn.connect("clicked", self._on_pick_image)
        extract_row.add_suffix(extract_btn)
        tools_group.add(extract_row)

        io_row = Adw.ActionRow(
            title="Importar / Exportar Preset",
            subtitle="Guarda o carga una configuración completa en formato .json",
        )
        io_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        io_box.set_valign(Gtk.Align.CENTER)
        imp_btn = Gtk.Button(label="Importar")
        imp_btn.connect("clicked", self._on_import_json)
        exp_btn = Gtk.Button(label="Exportar")
        exp_btn.connect("clicked", self._on_export_json)
        io_box.append(imp_btn)
        io_box.append(exp_btn)
        io_row.add_suffix(io_box)
        tools_group.add(io_row)
        self.add(tools_group)

        # Group 2: Theme Identity & Save
        id_group = Adw.PreferencesGroup(title="Identidad del Tema")
        self.name_row = Adw.EntryRow(title="Nombre del Preset")
        self.name_row.connect("changed", self._on_name_changed)
        id_group.add(self.name_row)

        self.scheme_row = Adw.ComboRow(title="Esquema Base")
        self.scheme_row.set_model(Gtk.StringList.new(["Oscuro (dark)", "Claro (light)"]))
        self.scheme_row.connect("notify::selected", self._on_scheme_changed)
        id_group.add(self.scheme_row)

        save_row = Adw.ActionRow(
            title="Guardar en Mis Presets",
            subtitle="Disponible aquí y en la extensión de GNOME Quick Themer",
        )
        save_btn = Gtk.Button(label="Guardar Preset")
        save_btn.set_valign(Gtk.Align.CENTER)
        save_btn.connect("clicked", self._on_save_preset)
        save_row.add_suffix(save_btn)
        id_group.add(save_row)
        self.add(id_group)

        # Group 3: Color Tokens
        colors_group = Adw.PreferencesGroup(
            title="Paleta de Colores",
            description="Cada cambio actualiza la vista previa al instante.",
        )
        color_dialog = Gtk.ColorDialog(with_alpha=False)
        for key, title, subtitle in COLOR_FIELDS:
            row = Adw.ActionRow(title=title, subtitle=subtitle)
            btn = Gtk.ColorDialogButton(dialog=color_dialog)
            btn.set_valign(Gtk.Align.CENTER)
            btn.connect("notify::rgba", self._on_color_picked, key)
            row.add_suffix(btn)
            colors_group.add(row)
            self._color_buttons[key] = btn
        self.add(colors_group)

        self.sync_from_config()

    def sync_from_config(self):
        self._syncing = True
        try:
            cfg = self.get_config()
            self.name_row.set_text(cfg.get("theme_name", "Custom-Studio-Theme"))
            self.scheme_row.set_selected(1 if cfg.get("color_scheme") == "light" else 0)
            for key, btn in self._color_buttons.items():
                rgba = Gdk.RGBA()
                if rgba.parse(cfg.get(key, "#888888")):
                    btn.set_rgba(rgba)
        finally:
            self._syncing = False

    def _on_name_changed(self, row):
        if self._syncing:
            return
        self.update_config({"theme_name": row.get_text().strip() or "Custom-Studio-Theme"})

    def _on_scheme_changed(self, row, _pspec):
        if self._syncing:
            return
        scheme = "light" if row.get_selected() == 1 else "dark"
        self.update_config({"color_scheme": scheme})

    def _on_color_picked(self, btn, _pspec, key: str):
        if self._syncing:
            return
        rgba = btn.get_rgba()
        hex_val = "#{:02x}{:02x}{:02x}".format(
            round(rgba.red * 255),
            round(rgba.green * 255),
            round(rgba.blue * 255),
        )
        self.update_config({key: hex_val})

    def _on_save_preset(self, _btn):
        cfg = dict(self.get_config())
        name = (self.name_row.get_text() or cfg.get("theme_name", "")).strip()
        if not name:
            self.on_toast("Escribe un nombre válido para el preset.")
            return
        cfg["theme_name"] = name
        if presets_mgr.save_custom_preset(name, cfg):
            self.on_presets_changed()
            self.on_toast(f"Preset '{name}' guardado correctamente.")
        else:
            self.on_toast("Error al guardar el preset.")

    def _on_pick_image(self, _btn):
        dialog = Gtk.FileDialog(title="Seleccionar imagen para extraer paleta")
        img_filter = Gtk.FileFilter()
        img_filter.set_name("Imágenes")
        img_filter.add_mime_type("image/png")
        img_filter.add_mime_type("image/jpeg")
        img_filter.add_mime_type("image/webp")
        img_filter.add_mime_type("image/svg+xml")
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(img_filter)
        dialog.set_filters(filters)
        dialog.open(self.get_root(), None, self._on_image_chosen)

    def _on_image_chosen(self, dialog, result):
        try:
            gfile = dialog.open_finish(result)
            path = gfile.get_path()
            scheme = "light" if self.scheme_row.get_selected() == 1 else "dark"
            extracted = palette_extractor.extract_palette_from_image(path, color_scheme=scheme)
            base_name = os.path.splitext(os.path.basename(path))[0]
            extracted["theme_name"] = f"Wallpaper-{base_name[:18]}"
            self.update_config(extracted)
            self.sync_from_config()
            self.on_toast("Paleta extraída del wallpaper.")
        except Exception as e:
            if "dismissed" not in str(e).lower():
                self.on_toast(f"No se pudo extraer la paleta: {e}")

    def _on_export_json(self, _btn):
        dialog = Gtk.FileDialog(title="Exportar configuración JSON")
        cfg = self.get_config()
        dialog.set_initial_name(f"{cfg.get('theme_name', 'theme')}.json")
        dialog.save(self.get_root(), None, self._on_export_finish)

    def _on_export_finish(self, dialog, result):
        try:
            gfile = dialog.save_finish(result)
            with open(gfile.get_path(), "w", encoding="utf-8") as f:
                json.dump(self.get_config(), f, indent=2, ensure_ascii=False)
            self.on_toast("Configuración exportada a JSON.")
        except Exception as e:
            if "dismissed" not in str(e).lower():
                self.on_toast(f"Error al exportar: {e}")

    def _on_import_json(self, _btn):
        dialog = Gtk.FileDialog(title="Importar configuración JSON")
        f_filter = Gtk.FileFilter()
        f_filter.set_name("Archivos JSON")
        f_filter.add_pattern("*.json")
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(f_filter)
        dialog.set_filters(filters)
        dialog.open(self.get_root(), None, self._on_import_finish)

    def _on_import_finish(self, dialog, result):
        try:
            gfile = dialog.open_finish(result)
            with open(gfile.get_path(), "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict) or "accent_color" not in data:
                self.on_toast("El archivo JSON no tiene un formato de tema válido.")
                return
            self.update_config(data)
            self.sync_from_config()
            self.on_toast(f"Tema '{data.get('theme_name', 'Importado')}' cargado en Studio.")
        except Exception as e:
            if "dismissed" not in str(e).lower():
                self.on_toast(f"Error al importar: {e}")
