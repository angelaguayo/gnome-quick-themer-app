"""
Main Application Window — Adw.NavigationSplitView with Live Preview,
async SCSS compilation/deployment, and Toast notifications.
"""

import threading
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, GLib

from engine import compiler, installer, presets as presets_mgr
from studio.services import system_settings
from studio.pages.preview_widget import LivePreviewWidget
from studio.pages.presets_page import PresetsPage
from studio.pages.studio_page import StudioPage
from studio.pages.geometry_page import GeometryPage
from studio.pages.appearance_page import AppearancePage
from studio.pages.wallpaper_page import WallpaperPage
from studio.pages.integrations_page import IntegrationsPage
from studio.pages.system_page import SystemPage


NAV_ITEMS = [
    ("presets", "Presets", "view-grid-symbolic"),
    ("studio", "Estudio de Color", "applications-graphics-symbolic"),
    ("geometry", "Geometría y Shell", "view-fullscreen-symbolic"),
    ("appearance", "Iconos y Fuentes", "preferences-desktop-font-symbolic"),
    ("wallpaper", "Wallpapers", "preferences-desktop-wallpaper-symbolic"),
    ("integrations", "Integraciones", "application-x-addon-symbolic"),
    ("system", "Sistema y Salud", "emblem-system-symbolic"),
]


class StudioWindow(Adw.ApplicationWindow):
    """Main window for GNOME Theme Studio."""

    def __init__(self, app: Adw.Application):
        super().__init__(application=app, title="GNOME Theme Studio")
        self.set_default_size(1060, 720)
        self.set_size_request(760, 520)

        # Ensure initial vanilla snapshot exists before first modification
        system_settings.ensure_vanilla_snapshot()

        # Load initial active config from first available preset
        all_presets = presets_mgr.load_presets()
        if "Everforest Dark" in all_presets:
            self._config = dict(all_presets["Everforest Dark"])
            self._config.setdefault("theme_name", "Everforest-Dark")
        elif all_presets:
            first_name = next(iter(all_presets))
            self._config = dict(all_presets[first_name])
            self._config.setdefault("theme_name", first_name)
        else:
            self._config = {"theme_name": "Studio-Theme", "color_scheme": "dark", "accent_color": "#a7c080"}

        self._apply_options = {
            "apply_gtk4": True,
            "apply_wallpaper": True,
            "apply_firefox": True,
            "apply_flatpak": True,
        }
        self._busy = False

        # Root ToastOverlay
        self.toast_overlay = Adw.ToastOverlay()
        self.set_content(self.toast_overlay)

        # NavigationSplitView
        self.split_view = Adw.NavigationSplitView()
        self.split_view.set_min_sidebar_width(220)
        self.split_view.set_max_sidebar_width(270)
        self.toast_overlay.set_child(self.split_view)

        # Sidebar
        sidebar_toolbar = Adw.ToolbarView()
        sb_header = Adw.HeaderBar()
        sb_header.set_show_end_title_buttons(False)
        sb_title = Adw.WindowTitle(title="Theme Studio", subtitle="Navaja Suiza GNOME")
        sb_header.set_title_widget(sb_title)
        sidebar_toolbar.add_top_bar(sb_header)

        self.nav_list = Gtk.ListBox()
        self.nav_list.add_css_class("navigation-sidebar")
        self.nav_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        for page_id, title, icon_name in NAV_ITEMS:
            row = Gtk.ListBoxRow()
            row.page_id = page_id
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            box.set_margin_top(8)
            box.set_margin_bottom(8)
            box.set_margin_start(8)
            box.set_margin_end(8)
            icon = Gtk.Image.new_from_icon_name(icon_name)
            lbl = Gtk.Label(label=title, xalign=0)
            box.append(icon)
            box.append(lbl)
            row.set_child(box)
            self.nav_list.append(row)

        self.nav_list.connect("row-selected", self._on_nav_selected)
        sidebar_toolbar.set_content(self.nav_list)
        self.split_view.set_sidebar(Adw.NavigationPage.new(sidebar_toolbar, "Navegación"))

        # Content ToolbarView
        content_toolbar = Adw.ToolbarView()
        self.content_header = Adw.HeaderBar()
        self.content_title = Adw.WindowTitle(title="Presets", subtitle="")
        self.content_header.set_title_widget(self.content_title)

        # Toggle Preview button
        self.preview_toggle = Gtk.ToggleButton(
            icon_name="view-reveal-symbolic",
            tooltip_text="Mostrar u ocultar vista previa en vivo",
        )
        self.preview_toggle.set_active(True)
        self.preview_toggle.connect("toggled", self._on_preview_toggled)
        self.content_header.pack_start(self.preview_toggle)

        # Spinner + Apply Button
        self.spinner = Adw.Spinner()
        self.spinner.set_visible(False)
        self.content_header.pack_end(self.spinner)

        self.apply_btn = Gtk.Button(label="Aplicar al Sistema")
        self.apply_btn.add_css_class("suggested-action")
        self.apply_btn.set_tooltip_text("Compilar y aplicar el tema actual (Ctrl+Return)")
        self.apply_btn.connect("clicked", lambda _b: self.apply_current_theme())
        self.content_header.pack_end(self.apply_btn)

        # Menu button (About / Quit)
        menu = Gtk.MenuButton(icon_name="open-menu-symbolic")
        menu_model = self._build_app_menu()
        menu.set_menu_model(menu_model)
        self.content_header.pack_end(menu)

        content_toolbar.add_top_bar(self.content_header)

        # Main right-hand vertical box: Live Preview + Stack
        right_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        self.preview_revealer = Gtk.Revealer()
        self.preview_revealer.set_reveal_child(True)
        self.preview_revealer.set_transition_type(Gtk.RevealerTransitionType.SLIDE_DOWN)

        pv_wrap = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        pv_wrap.set_margin_top(10)
        pv_wrap.set_margin_bottom(6)
        pv_wrap.set_margin_start(16)
        pv_wrap.set_margin_end(16)
        self.preview_widget = LivePreviewWidget()
        pv_wrap.append(self.preview_widget)
        self.preview_revealer.set_child(pv_wrap)
        right_box.append(self.preview_revealer)

        self.stack = Gtk.Stack()
        self.stack.set_vexpand(True)
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)

        # Instantiate Pages
        self.presets_page = PresetsPage(
            on_select_preset=self._on_preset_selected,
            on_apply_preset=self._on_preset_quick_apply,
            on_toast=self.show_toast,
        )
        self.studio_page = StudioPage(
            get_config=self.get_config,
            update_config=self.update_config,
            on_presets_changed=self.presets_page.refresh,
            on_toast=self.show_toast,
        )
        self.geometry_page = GeometryPage(
            get_config=self.get_config,
            update_config=self.update_config,
            on_toast=self.show_toast,
        )
        self.appearance_page = AppearancePage(on_toast=self.show_toast)
        self.wallpaper_page = WallpaperPage(
            get_config=self.get_config,
            update_config=self.update_config,
            on_toast=self.show_toast,
        )
        self.integrations_page = IntegrationsPage(
            get_config=self.get_config,
            get_apply_options=lambda: self._apply_options,
            set_apply_option=self._set_apply_option,
            on_toast=self.show_toast,
        )
        self.system_page = SystemPage(
            on_reset_all=self.reset_to_vanilla,
            on_toast=self.show_toast,
        )

        self.stack.add_named(self.presets_page, "presets")
        self.stack.add_named(self.studio_page, "studio")
        self.stack.add_named(self.geometry_page, "geometry")
        self.stack.add_named(self.appearance_page, "appearance")
        self.stack.add_named(self.wallpaper_page, "wallpaper")
        self.stack.add_named(self.integrations_page, "integrations")
        self.stack.add_named(self.system_page, "system")

        right_box.append(self.stack)
        content_toolbar.set_content(right_box)
        self.split_view.set_content(Adw.NavigationPage.new(content_toolbar, "Contenido"))

        # Select initial row
        first_row = self.nav_list.get_row_at_index(0)
        if first_row:
            self.nav_list.select_row(first_row)

        self._refresh_preview()

    @staticmethod
    def _build_app_menu():
        from gi.repository import Gio
        menu = Gio.Menu()
        menu.append("Acerca de GNOME Theme Studio", "app.about")
        menu.append("Salir", "app.quit")
        return menu

    def show_toast(self, message: str):
        toast = Adw.Toast.new(message)
        toast.set_timeout(3)
        self.toast_overlay.add_toast(toast)

    def get_config(self) -> dict:
        return self._config

    def update_config(self, patch: dict):
        self._config.update(patch)
        self._refresh_preview()

    def _refresh_preview(self):
        self.preview_widget.update_preview(self._config)
        self.content_title.set_subtitle(self._config.get("theme_name", ""))

    def _set_apply_option(self, key: str, value: bool):
        self._apply_options[key] = value

    def _on_preview_toggled(self, btn):
        self.preview_revealer.set_reveal_child(btn.get_active())

    def _on_nav_selected(self, _listbox, row):
        if row is None:
            return
        page_id = row.page_id
        self.stack.set_visible_child_name(page_id)
        for pid, title, _ in NAV_ITEMS:
            if pid == page_id:
                self.content_title.set_title(title)
                break
        if page_id == "appearance":
            self.appearance_page.refresh()
        elif page_id == "system":
            self.system_page.refresh_diagnostics()

    def _on_preset_selected(self, name: str, cfg: dict):
        self._config = dict(cfg)
        self._config["theme_name"] = name
        self.studio_page.sync_from_config()
        self.geometry_page.sync_from_config()
        self.wallpaper_page.sync_from_config()
        self._refresh_preview()
        # Switch to Studio tab for editing
        studio_row = self.nav_list.get_row_at_index(1)
        if studio_row:
            self.nav_list.select_row(studio_row)
        self.show_toast(f"Preset '{name}' cargado en Studio.")

    def _on_preset_quick_apply(self, name: str, cfg: dict):
        self._config = dict(cfg)
        self._config["theme_name"] = name
        self.studio_page.sync_from_config()
        self.geometry_page.sync_from_config()
        self.wallpaper_page.sync_from_config()
        self._refresh_preview()
        self.apply_current_theme()

    def _set_busy(self, busy: bool):
        self._busy = busy
        self.apply_btn.set_sensitive(not busy)
        self.spinner.set_visible(busy)

    def apply_current_theme(self):
        if self._busy:
            return
        self._set_busy(True)
        cfg_copy = dict(self._config)
        opts_copy = dict(self._apply_options)

        def _worker():
            try:
                comp = compiler.compile_theme(cfg_copy)
                if not comp.get("success"):
                    err = comp.get("error", "Error de compilación")
                    GLib.idle_add(self._on_apply_done, False, f"Error compilando: {err}")
                    return

                res = installer.install_and_apply_theme(
                    theme_name=comp["theme_name"],
                    compiled_dir=comp["output_dir"],
                    config=cfg_copy,
                    apply_gtk4=opts_copy.get("apply_gtk4", True),
                    apply_wallpaper=opts_copy.get("apply_wallpaper", True),
                    apply_firefox=opts_copy.get("apply_firefox", True),
                    apply_flatpak=opts_copy.get("apply_flatpak", True),
                )
                ok = res.get("success", False)
                msg = (
                    f"Tema '{comp['theme_name']}' aplicado en {comp.get('duration_ms', 0)} ms."
                    if ok
                    else res.get("error", "Error al instalar el tema")
                )
                GLib.idle_add(self._on_apply_done, ok, msg)
            except Exception as e:
                GLib.idle_add(self._on_apply_done, False, str(e))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_apply_done(self, ok: bool, msg: str):
        self._set_busy(False)
        self.show_toast(msg)
        self.system_page.refresh_diagnostics()

    def reset_to_vanilla(self):
        if self._busy:
            return
        self._set_busy(True)

        def _worker():
            try:
                res = installer.reset_to_default()
                ok = res.get("success", False)
                msg = res.get("message", "GNOME restablecido.") if ok else "Error al restablecer."
                GLib.idle_add(self._on_apply_done, ok, msg)
            except Exception as e:
                GLib.idle_add(self._on_apply_done, False, str(e))

        threading.Thread(target=_worker, daemon=True).start()
