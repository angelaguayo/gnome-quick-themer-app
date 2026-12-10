"""
Integrations Page — Firefox, Flatpak, and Terminal palette synchronization
(Ptyxis, Kitty, Alacritty, GNOME Terminal).
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw

from studio.services import terminal_themer


class IntegrationsPage(Adw.PreferencesPage):
    """Controls for applying themes beyond GTK/Shell to browsers and terminals."""

    def __init__(self, get_config, get_apply_options, set_apply_option, on_toast):
        super().__init__()
        self.get_config = get_config
        self.get_apply_options = get_apply_options
        self.set_apply_option = set_apply_option
        self.on_toast = on_toast

        # Group 1: Automatic Apply Targets
        targets_group = Adw.PreferencesGroup(
            title="Objetivos al Aplicar Tema",
            description="Elige qué capas del sistema se actualizan al pulsar 'Aplicar al Sistema'.",
        )

        opts = self.get_apply_options()

        self.gtk4_row = Adw.SwitchRow(
            title="GTK 4 / Libadwaita",
            subtitle="Inyecta gtk.css compilado en ~/.config/gtk-4.0/",
        )
        self.gtk4_row.set_active(opts.get("apply_gtk4", True))
        self.gtk4_row.connect("notify::active", lambda r, _: self.set_apply_option("apply_gtk4", r.get_active()))
        targets_group.add(self.gtk4_row)

        self.wp_row = Adw.SwitchRow(
            title="Wallpaper 4K a juego",
            subtitle="Genera y aplica el fondo SVG acorde al preset",
        )
        self.wp_row.set_active(opts.get("apply_wallpaper", True))
        self.wp_row.connect("notify::active", lambda r, _: self.set_apply_option("apply_wallpaper", r.get_active()))
        targets_group.add(self.wp_row)

        self.ff_row = Adw.SwitchRow(
            title="Firefox / LibreWolf / Waterfox",
            subtitle="Inyecta userChrome.css y habilita legacyUserProfileCustomizations",
        )
        self.ff_row.set_active(opts.get("apply_firefox", True))
        self.ff_row.connect("notify::active", lambda r, _: self.set_apply_option("apply_firefox", r.get_active()))
        targets_group.add(self.ff_row)

        self.fp_row = Adw.SwitchRow(
            title="Aplicaciones Flatpak",
            subtitle="Propaga gtk.css a ~/.var/app/*/config/gtk-4.0/",
        )
        self.fp_row.set_active(opts.get("apply_flatpak", True))
        self.fp_row.connect("notify::active", lambda r, _: self.set_apply_option("apply_flatpak", r.get_active()))
        targets_group.add(self.fp_row)
        self.add(targets_group)

        # Group 2: Terminal Sync
        term_group = Adw.PreferencesGroup(
            title="Sincronización con Terminales",
            description="Exporta o aplica la paleta activa de Studio a tus emuladores de terminal.",
        )

        detected = terminal_themer.detect_terminals()
        term_defs = [
            ("ptyxis", "GNOME Ptyxis", "Escribe paleta nativa en ~/.local/share/org.gnome.Ptyxis/palettes/", terminal_themer.apply_ptyxis_palette),
            ("gnome_terminal", "GNOME Terminal", "Actualiza colores del perfil predeterminado vía dconf", terminal_themer.apply_gnome_terminal_palette),
            ("kitty", "Kitty", "Genera ~/.config/kitty/gnome-theme-studio.conf", terminal_themer.apply_kitty_palette),
            ("alacritty", "Alacritty", "Genera ~/.config/alacritty/gnome-theme-studio.toml", terminal_themer.apply_alacritty_palette),
        ]

        for key, title, sub, fn in term_defs:
            is_inst = detected.get(key, False)
            status_txt = "Detectado" if is_inst else "No detectado (aún puedes generar config)"
            row = Adw.ActionRow(title=title, subtitle=f"{sub} • {status_txt}")
            btn = Gtk.Button(label="Sincronizar")
            btn.set_valign(Gtk.Align.CENTER)
            if is_inst:
                btn.add_css_class("suggested-action")
            btn.connect("clicked", self._on_sync_terminal, fn, title)
            row.add_suffix(btn)
            term_group.add(row)

        self.add(term_group)

    def _on_sync_terminal(self, _btn, fn, title: str):
        ok, msg = fn(self.get_config())
        if ok:
            self.on_toast(f"{title}: {msg}")
        else:
            self.on_toast(f"Error en {title}: {msg}")
