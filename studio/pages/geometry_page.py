"""
Geometry & Shell Page — Window/button radius, borders, GNOME Shell panel opacity,
popup radii, window controls, and Mutter WM behavior.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw

from studio.services import system_settings


LAYOUT_OPTIONS = [
    ("right", "Derecha completo (Min, Max, Cerrar)"),
    ("left", "Izquierda estilo macOS (Cerrar, Min, Max)"),
    ("right-compact", "Derecha compacto (Solo Cerrar)"),
    ("left-compact", "Izquierda compacto (Solo Cerrar)"),
]

CONTROLS_STYLE_OPTIONS = [
    ("traffic-hover", "Semáforo macOS (Hover inteligente)"),
    ("adwaita", "Adwaita Monocromo"),
]

FOCUS_MODES = [
    ("click", "Al hacer clic (Predeterminado)"),
    ("sloppy", "Seguir al ratón (Sloppy)"),
    ("mouse", "Estricto bajo el ratón"),
]

TITLEBAR_ACTIONS = [
    ("toggle-maximize", "Maximizar / Restaurar"),
    ("toggle-shade", "Enrollar ventana"),
    ("minimize", "Minimizar"),
    ("lower", "Enviar al fondo"),
    ("menu", "Menú de ventana"),
    ("none", "Ninguna acción"),
]


class GeometryPage(Adw.PreferencesPage):
    """Controls for GTK/Shell geometry metrics and Mutter WM behavior."""

    def __init__(self, get_config, update_config, on_toast):
        super().__init__()
        self.get_config = get_config
        self.update_config = update_config
        self.on_toast = on_toast
        self._syncing = False

        # Group 1: GTK4 / Libadwaita Geometry
        geom_group = Adw.PreferencesGroup(
            title="Geometría de Ventanas y Controles",
            description="Se compila en el tema SCSS y se refleja en la vista previa.",
        )

        self.win_radius_row = Adw.SpinRow.new_with_range(0, 32, 1)
        self.win_radius_row.set_title("Radio de Ventanas (px)")
        self.win_radius_row.set_subtitle("Esquinas redondeadas para ventanas y diálogos")
        self.win_radius_row.connect("notify::value", self._on_int_metric, "window_radius")
        geom_group.add(self.win_radius_row)

        self.btn_radius_row = Adw.SpinRow.new_with_range(0, 24, 1)
        self.btn_radius_row.set_title("Radio de Botones y Entradas (px)")
        self.btn_radius_row.connect("notify::value", self._on_int_metric, "button_radius")
        geom_group.add(self.btn_radius_row)

        self.border_width_row = Adw.SpinRow.new_with_range(0, 4, 1)
        self.border_width_row.set_title("Grosor de Bordes (px)")
        self.border_width_row.set_subtitle("Contorno dinámico en ventanas y tarjetas")
        self.border_width_row.connect("notify::value", self._on_int_metric, "border_width")
        geom_group.add(self.border_width_row)

        self.ctrl_size_row = Adw.SpinRow.new_with_range(10, 22, 1)
        self.ctrl_size_row.set_title("Tamaño de Botones de Ventana (px)")
        self.ctrl_size_row.connect("notify::value", self._on_int_metric, "window_controls_size")
        geom_group.add(self.ctrl_size_row)

        self.layout_row = Adw.ComboRow(title="Disposición de Botones")
        self.layout_row.set_model(Gtk.StringList.new([lbl for _, lbl in LAYOUT_OPTIONS]))
        self.layout_row.connect("notify::selected", self._on_layout_changed)
        geom_group.add(self.layout_row)

        self.ctrl_style_row = Adw.ComboRow(title="Estilo de Botones")
        self.ctrl_style_row.set_model(Gtk.StringList.new([lbl for _, lbl in CONTROLS_STYLE_OPTIONS]))
        self.ctrl_style_row.connect("notify::selected", self._on_ctrl_style_changed)
        geom_group.add(self.ctrl_style_row)
        self.add(geom_group)

        # Group 2: GNOME Shell Metrics
        shell_group = Adw.PreferencesGroup(
            title="GNOME Shell (Panel Superior y Popups)",
            description="Requiere que la extensión User Themes esté activa al aplicar.",
        )

        self.panel_opacity_row = Adw.SpinRow.new_with_range(0.20, 1.00, 0.05)
        self.panel_opacity_row.set_digits(2)
        self.panel_opacity_row.set_title("Opacidad del Panel Superior")
        self.panel_opacity_row.set_subtitle("1.00 = sólido, menor a 1.00 = translúcido")
        self.panel_opacity_row.connect("notify::value", self._on_float_metric, "panel_opacity")
        shell_group.add(self.panel_opacity_row)

        self.popup_radius_row = Adw.SpinRow.new_with_range(0, 32, 1)
        self.popup_radius_row.set_title("Radio de Menús y Popups (px)")
        self.popup_radius_row.connect("notify::value", self._on_int_metric, "popup_radius")
        shell_group.add(self.popup_radius_row)

        self.qs_radius_row = Adw.SpinRow.new_with_range(0, 48, 2)
        self.qs_radius_row.set_title("Radio de Quick Settings (px)")
        self.qs_radius_row.connect("notify::value", self._on_int_metric, "quick_settings_radius")
        shell_group.add(self.qs_radius_row)
        self.add(shell_group)

        # Group 3: Mutter WM Behavior (Live immediate via GSettings)
        wm_group = Adw.PreferencesGroup(
            title="Comportamiento de Ventanas (Mutter)",
            description="Estos ajustes se aplican de inmediato en el sistema.",
        )

        self.center_row = Adw.SwitchRow(
            title="Centrar ventanas nuevas",
            subtitle="Abre automáticamente las ventanas nuevas en el centro de la pantalla",
        )
        self.center_row.connect("notify::active", self._on_center_toggled)
        wm_group.add(self.center_row)

        self.focus_row = Adw.ComboRow(title="Modo de enfoque")
        self.focus_row.set_model(Gtk.StringList.new([lbl for _, lbl in FOCUS_MODES]))
        self.focus_row.connect("notify::selected", self._on_wm_combo, "focus-mode", FOCUS_MODES)
        wm_group.add(self.focus_row)

        self.dbl_click_row = Adw.ComboRow(title="Doble clic en barra de título")
        self.dbl_click_row.set_model(Gtk.StringList.new([lbl for _, lbl in TITLEBAR_ACTIONS]))
        self.dbl_click_row.connect("notify::selected", self._on_wm_combo, "action-double-click-titlebar", TITLEBAR_ACTIONS)
        wm_group.add(self.dbl_click_row)

        self.mid_click_row = Adw.ComboRow(title="Clic central en barra de título")
        self.mid_click_row.set_model(Gtk.StringList.new([lbl for _, lbl in TITLEBAR_ACTIONS]))
        self.mid_click_row.connect("notify::selected", self._on_wm_combo, "action-middle-click-titlebar", TITLEBAR_ACTIONS)
        wm_group.add(self.mid_click_row)
        self.add(wm_group)

        self.sync_from_config()

    def sync_from_config(self):
        self._syncing = True
        try:
            cfg = self.get_config()
            self.win_radius_row.set_value(int(cfg.get("window_radius", 12)))
            self.btn_radius_row.set_value(int(cfg.get("button_radius", 8)))
            self.border_width_row.set_value(int(cfg.get("border_width", 1)))
            self.ctrl_size_row.set_value(int(cfg.get("window_controls_size", 14)))
            self.panel_opacity_row.set_value(float(cfg.get("panel_opacity", 1.0)))
            self.popup_radius_row.set_value(int(cfg.get("popup_radius", 20)))
            self.qs_radius_row.set_value(int(cfg.get("quick_settings_radius", 36)))

            layout = cfg.get("button_layout", "right")
            for idx, (k, _) in enumerate(LAYOUT_OPTIONS):
                if k == layout:
                    self.layout_row.set_selected(idx)
                    break

            cstyle = cfg.get("window_controls_style", "traffic-hover")
            for idx, (k, _) in enumerate(CONTROLS_STYLE_OPTIONS):
                if k == cstyle:
                    self.ctrl_style_row.set_selected(idx)
                    break

            state = system_settings.get_appearance_state()
            self.center_row.set_active(state["center_new_windows"])
            for idx, (k, _) in enumerate(FOCUS_MODES):
                if k == state["focus_mode"]:
                    self.focus_row.set_selected(idx)
                    break
            for idx, (k, _) in enumerate(TITLEBAR_ACTIONS):
                if k == state["action_double_click_titlebar"]:
                    self.dbl_click_row.set_selected(idx)
                    break
            for idx, (k, _) in enumerate(TITLEBAR_ACTIONS):
                if k == state["action_middle_click_titlebar"]:
                    self.mid_click_row.set_selected(idx)
                    break
        finally:
            self._syncing = False

    def _on_int_metric(self, row, _pspec, key: str):
        if not self._syncing:
            self.update_config({key: int(row.get_value())})

    def _on_float_metric(self, row, _pspec, key: str):
        if not self._syncing:
            self.update_config({key: round(float(row.get_value()), 2)})

    def _on_layout_changed(self, row, _pspec):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(LAYOUT_OPTIONS):
                self.update_config({"button_layout": LAYOUT_OPTIONS[idx][0]})

    def _on_ctrl_style_changed(self, row, _pspec):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(CONTROLS_STYLE_OPTIONS):
                self.update_config({"window_controls_style": CONTROLS_STYLE_OPTIONS[idx][0]})

    def _on_center_toggled(self, row, _pspec):
        if not self._syncing:
            system_settings.set_key("org.gnome.mutter", "center-new-windows", row.get_active())

    def _on_wm_combo(self, row, _pspec, gkey: str, options: list):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(options):
                system_settings.set_key("org.gnome.desktop.wm.preferences", gkey, options[idx][0])
