"""
Wallpaper Page — Algorithmic 4K SVG wallpaper generator & custom Light/Dark image picker.
"""

import os
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, Gio

from engine import wallpaper_generator, installer
from studio.services import system_settings


WALLPAPER_STYLES = [
    ("abstract_waves", "Ondas Abstractas (Abstract Waves)"),
    ("aurora", "Aurora Boreal (Aurora)"),
    ("geometric", "Geométrico (Geometric)"),
]


class WallpaperPage(Adw.PreferencesPage):
    """4K SVG generator + local Light/Dark wallpaper controls."""

    def __init__(self, get_config, update_config, on_toast):
        super().__init__()
        self.get_config = get_config
        self.update_config = update_config
        self.on_toast = on_toast
        self._syncing = False

        # Group 0: Predefined Preset Wallpaper (optional, overrides SVG generation)
        preset_wp_group = Adw.PreferencesGroup(
            title="Wallpaper Predefinido del Preset",
            description="Si defines una imagen aquí, se usará al aplicar el preset. Si está vacío, se generará el SVG 4K automáticamente.",
        )

        self.preset_wp_row = Adw.ActionRow(
            title="Imagen Predefinida",
            subtitle="No definido — se generará SVG 4K automáticamente",
        )
        self.clear_preset_wp_btn = Gtk.Button(icon_name="edit-clear-symbolic")
        self.clear_preset_wp_btn.set_valign(Gtk.Align.CENTER)
        self.clear_preset_wp_btn.add_css_class("flat")
        self.clear_preset_wp_btn.set_tooltip_text("Quitar wallpaper predefinido (usar generador SVG)")
        self.clear_preset_wp_btn.connect("clicked", self._on_clear_preset_wp)
        self.preset_wp_row.add_suffix(self.clear_preset_wp_btn)

        pick_preset_wp_btn = Gtk.Button(label="Elegir…")
        pick_preset_wp_btn.set_valign(Gtk.Align.CENTER)
        pick_preset_wp_btn.connect("clicked", self._on_pick_wp, "preset")
        self.preset_wp_row.add_suffix(pick_preset_wp_btn)

        preset_wp_group.add(self.preset_wp_row)
        self.add(preset_wp_group)

        # Group 1: Algorithmic 4K SVG Generator
        gen_group = Adw.PreferencesGroup(
            title="Generador Vectorial 4K",
            description="Crea un fondo de pantalla SVG nítido usando la paleta actual.",
        )

        self.style_row = Adw.ComboRow(title="Estilo Algorítmico")
        self.style_row.set_model(Gtk.StringList.new([lbl for _, lbl in WALLPAPER_STYLES]))
        self.style_row.connect("notify::selected", self._on_style_changed)
        gen_group.add(self.style_row)

        gen_action_row = Adw.ActionRow(
            title="Generar y Aplicar Wallpaper",
            subtitle="Guarda el SVG en ~/.local/share/backgrounds y lo activa al instante",
        )
        gen_btn = Gtk.Button(label="Generar Ahora")
        gen_btn.set_valign(Gtk.Align.CENTER)
        gen_btn.add_css_class("suggested-action")
        gen_btn.connect("clicked", self._on_generate_now)
        gen_action_row.add_suffix(gen_btn)
        gen_group.add(gen_action_row)
        self.add(gen_group)

        # Group 2: Custom Light / Dark Images
        custom_group = Adw.PreferencesGroup(
            title="Fondos Personalizados (Modo Claro / Oscuro)",
            description="Asigna imágenes locales independientes para cada modo de color de GNOME.",
        )

        light_row = Adw.ActionRow(
            title="Fondo para Modo Claro",
            subtitle="Actualiza picture-uri",
        )
        light_btn = Gtk.Button(label="Elegir imagen…")
        light_btn.set_valign(Gtk.Align.CENTER)
        light_btn.connect("clicked", self._on_pick_wp, "light")
        light_row.add_suffix(light_btn)
        custom_group.add(light_row)

        dark_row = Adw.ActionRow(
            title="Fondo para Modo Oscuro",
            subtitle="Actualiza picture-uri-dark",
        )
        dark_btn = Gtk.Button(label="Elegir imagen…")
        dark_btn.set_valign(Gtk.Align.CENTER)
        dark_btn.connect("clicked", self._on_pick_wp, "dark")
        dark_row.add_suffix(dark_btn)
        custom_group.add(dark_row)

        both_row = Adw.ActionRow(
            title="Mismo fondo para ambos modos",
            subtitle="Aplica la misma imagen a modo claro y oscuro",
        )
        both_btn = Gtk.Button(label="Elegir imagen…")
        both_btn.set_valign(Gtk.Align.CENTER)
        both_btn.connect("clicked", self._on_pick_wp, "both")
        both_row.add_suffix(both_btn)
        custom_group.add(both_row)
        self.add(custom_group)

        self.sync_from_config()

    def sync_from_config(self):
        self._syncing = True
        try:
            cfg = self.get_config()
            wp_path = str(cfg.get("wallpaper_path") or "").strip()
            if wp_path:
                self.preset_wp_row.set_subtitle(wp_path)
                self.clear_preset_wp_btn.set_sensitive(True)
            else:
                self.preset_wp_row.set_subtitle("No definido — se generará SVG 4K automáticamente")
                self.clear_preset_wp_btn.set_sensitive(False)

            style = cfg.get("wallpaper_style", "abstract_waves")
            for idx, (k, _) in enumerate(WALLPAPER_STYLES):
                if k == style:
                    self.style_row.set_selected(idx)
                    break
        finally:
            self._syncing = False

    def _on_clear_preset_wp(self, _btn):
        self.update_config({"wallpaper_path": ""})
        self.sync_from_config()
        self.on_toast("Wallpaper predefinido quitado; se usará el generador SVG 4K.")

    def _on_style_changed(self, row, _pspec):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(WALLPAPER_STYLES):
                self.update_config({"wallpaper_style": WALLPAPER_STYLES[idx][0]})

    def _on_generate_now(self, _btn):
        cfg = self.get_config()
        style = cfg.get("wallpaper_style", "abstract_waves")
        name = cfg.get("theme_name", "Studio-Theme").replace(" ", "-")
        os.makedirs(installer.BACKGROUNDS_DIR, exist_ok=True)
        out_path = os.path.join(installer.BACKGROUNDS_DIR, f"{name}-{style}.svg")
        svg = wallpaper_generator.generate_svg_wallpaper(cfg, style=style)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)
        system_settings.set_wallpaper_uris(light_uri=out_path, dark_uri=out_path)
        self.on_toast(f"Wallpaper 4K ({style}) generado y aplicado.")

    def _on_pick_wp(self, _btn, target: str):
        dialog = Gtk.FileDialog(title="Seleccionar fondo de pantalla")
        img_filter = Gtk.FileFilter()
        img_filter.set_name("Imágenes")
        img_filter.add_mime_type("image/png")
        img_filter.add_mime_type("image/jpeg")
        img_filter.add_mime_type("image/webp")
        img_filter.add_mime_type("image/svg+xml")
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(img_filter)
        dialog.set_filters(filters)
        dialog.open(self.get_root(), None, self._on_wp_chosen, target)

    def _on_wp_chosen(self, dialog, result, target: str):
        try:
            gfile = dialog.open_finish(result)
            path = gfile.get_path()
            if target == "preset":
                self.update_config({"wallpaper_path": path})
                self.sync_from_config()
                self.on_toast("Wallpaper predefinido guardado en la configuración del preset.")
                return
            if target == "light":
                system_settings.set_wallpaper_uris(light_uri=path)
            elif target == "dark":
                system_settings.set_wallpaper_uris(dark_uri=path)
            else:
                system_settings.set_wallpaper_uris(light_uri=path, dark_uri=path)
            self.on_toast("Fondo de pantalla actualizado.")
        except Exception as e:
            if "dismissed" not in str(e).lower():
                self.on_toast(f"No se pudo cambiar el fondo: {e}")
