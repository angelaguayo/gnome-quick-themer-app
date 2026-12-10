"""
Adw.Application Entrypoint — Actions, shortcuts, and About dialog.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio

from studio import __app_id__, __app_name__, __version__
from studio.window import StudioWindow


class ThemeStudioApp(Adw.Application):
    """Main Libadwaita application."""

    def __init__(self):
        super().__init__(
            application_id=__app_id__,
            flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
        )
        self.window: StudioWindow | None = None

    def do_startup(self):
        Adw.Application.do_startup(self)

        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect("activate", lambda *_: self.quit())
        self.add_action(quit_action)
        self.set_accels_for_action("app.quit", ["<Control>q"])

        about_action = Gio.SimpleAction.new("about", None)
        about_action.connect("activate", self._on_about)
        self.add_action(about_action)

        apply_action = Gio.SimpleAction.new("apply", None)
        apply_action.connect("activate", self._on_apply_accel)
        self.add_action(apply_action)
        self.set_accels_for_action("app.apply", ["<Control>Return"])

    def do_activate(self):
        if self.window is None:
            self.window = StudioWindow(self)
        self.window.present()

    def _on_apply_accel(self, *_args):
        if self.window is not None:
            self.window.apply_current_theme()

    def _on_about(self, *_args):
        about = Adw.AboutDialog(
            application_name=__app_name__,
            application_icon=__app_id__,
            version=__version__,
            developer_name="Angel Aguayo",
            license_type=3,  # Gtk.License.MIT_X11
            comments="Suite nativa GTK4 + Libadwaita para personalizar temas, geometría, iconos, fuentes, wallpapers y terminales en GNOME.",
            website="https://github.com/angelaguayo/gnome-quick-themer",
        )
        about.present(self.window)
