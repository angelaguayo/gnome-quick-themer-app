"""
System Settings Service — Native Gio.Settings / dconf wrapper for GNOME customization.
Handles icons, cursors, fonts, text scaling, WM behavior, and vanilla snapshots.
"""

import json
import os
import subprocess
from gi.repository import Gio, GLib

CONFIG_DIR = os.path.expanduser("~/.config/gnome-theme-studio")
SNAPSHOT_FILE = os.path.join(CONFIG_DIR, "vanilla_snapshot.json")


def _get_settings(schema_id: str) -> Gio.Settings | None:
    """Safely returns a Gio.Settings instance if the schema is installed."""
    source = Gio.SettingsSchemaSource.get_default()
    if source is None:
        return None
    schema = source.lookup(schema_id, True)
    if schema is None:
        return None
    return Gio.Settings.new_full(schema, None, None)


def get_key(schema_id: str, key: str, default=None):
    """Reads a GSettings key safely."""
    settings = _get_settings(schema_id)
    if settings is None:
        return default
    try:
        val = settings.get_value(key)
        return val.unpack()
    except Exception:
        return default


def set_key(schema_id: str, key: str, value) -> bool:
    """Writes a GSettings key safely using its schema type."""
    settings = _get_settings(schema_id)
    if settings is None:
        return False
    try:
        schema = settings.get_property("settings-schema")
        key_obj = schema.get_key(key)
        fmt = key_obj.get_value_type().dup_string()
        variant = GLib.Variant(fmt, value)
        ok = settings.set_value(key, variant)
        Gio.Settings.sync()
        return ok
    except Exception as e:
        print(f"Error setting {schema_id}.{key} = {value}: {e}")
        return False


def reset_key(schema_id: str, key: str) -> bool:
    """Resets a GSettings key to its schema default."""
    settings = _get_settings(schema_id)
    if settings is None:
        return False
    try:
        settings.reset(key)
        Gio.Settings.sync()
        return True
    except Exception:
        return False


def _scan_icon_dirs() -> tuple[list[str], list[str]]:
    """Scans standard icon directories and returns (icon_themes, cursor_themes)."""
    search_dirs = [
        os.path.expanduser("~/.icons"),
        os.path.expanduser("~/.local/share/icons"),
        "/usr/local/share/icons",
        "/usr/share/icons",
    ]
    icon_themes = set()
    cursor_themes = set()

    for base in search_dirs:
        if not os.path.isdir(base):
            continue
        try:
            for entry in os.listdir(base):
                full = os.path.join(base, entry)
                if not os.path.isdir(full):
                    continue
                if entry in ("default", "hicolor", "locolor"):
                    continue
                if os.path.isdir(os.path.join(full, "cursors")):
                    cursor_themes.add(entry)
                if os.path.isfile(os.path.join(full, "index.theme")):
                    # Check if it has icon directories (not cursor-only)
                    has_icons = any(
                        os.path.isdir(os.path.join(full, sub))
                        for sub in ("scalable", "apps", "places", "actions", "16x16", "24x24", "32x32", "48x48")
                    )
                    if has_icons:
                        icon_themes.add(entry)
        except OSError:
            continue

    return sorted(icon_themes, key=str.lower), sorted(cursor_themes, key=str.lower)


def list_icon_themes() -> list[str]:
    """Returns sorted list of installed icon themes."""
    icons, _ = _scan_icon_dirs()
    return icons or ["Adwaita"]


def list_cursor_themes() -> list[str]:
    """Returns sorted list of installed cursor themes."""
    _, cursors = _scan_icon_dirs()
    return cursors or ["Adwaita"]


def get_appearance_state() -> dict:
    """Returns current system appearance, font, and WM settings."""
    return {
        "icon_theme": get_key("org.gnome.desktop.interface", "icon-theme", "Adwaita"),
        "cursor_theme": get_key("org.gnome.desktop.interface", "cursor-theme", "Adwaita"),
        "cursor_size": get_key("org.gnome.desktop.interface", "cursor-size", 24),
        "font_name": get_key("org.gnome.desktop.interface", "font-name", "Adwaita Sans 11"),
        "document_font_name": get_key("org.gnome.desktop.interface", "document-font-name", "Adwaita Sans 11"),
        "monospace_font_name": get_key("org.gnome.desktop.interface", "monospace-font-name", "Adwaita Mono 11"),
        "titlebar_font": get_key("org.gnome.desktop.wm.preferences", "titlebar-font", "Adwaita Sans Bold 11"),
        "text_scaling_factor": float(get_key("org.gnome.desktop.interface", "text-scaling-factor", 1.0)),
        "font_hinting": get_key("org.gnome.desktop.interface", "font-hinting", "slight"),
        "font_antialiasing": get_key("org.gnome.desktop.interface", "font-antialiasing", "grayscale"),
        "color_scheme": get_key("org.gnome.desktop.interface", "color-scheme", "default"),
        "center_new_windows": bool(get_key("org.gnome.mutter", "center-new-windows", False)),
        "focus_mode": get_key("org.gnome.desktop.wm.preferences", "focus-mode", "click"),
        "action_double_click_titlebar": get_key("org.gnome.desktop.wm.preferences", "action-double-click-titlebar", "toggle-maximize"),
        "action_middle_click_titlebar": get_key("org.gnome.desktop.wm.preferences", "action-middle-click-titlebar", "none"),
        "action_right_click_titlebar": get_key("org.gnome.desktop.wm.preferences", "action-right-click-titlebar", "menu"),
        "button_layout": get_key("org.gnome.desktop.wm.preferences", "button-layout", "appmenu:close"),
    }


def ensure_vanilla_snapshot() -> bool:
    """Creates an initial snapshot of GNOME settings if one doesn't exist yet."""
    if os.path.exists(SNAPSHOT_FILE):
        return False
    return save_snapshot()


def save_snapshot() -> bool:
    """Saves current GNOME appearance & WM state as a restorable snapshot."""
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        state = get_appearance_state()
        state["gtk_theme"] = get_key("org.gnome.desktop.interface", "gtk-theme", "Adwaita")
        state["accent_color"] = get_key("org.gnome.desktop.interface", "accent-color", "blue")
        state["picture_uri"] = get_key("org.gnome.desktop.background", "picture-uri", "")
        state["picture_uri_dark"] = get_key("org.gnome.desktop.background", "picture-uri-dark", "")
        with open(SNAPSHOT_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving snapshot: {e}")
        return False


def has_snapshot() -> bool:
    return os.path.exists(SNAPSHOT_FILE)


def restore_snapshot() -> bool:
    """Restores GNOME settings from the saved snapshot."""
    if not os.path.exists(SNAPSHOT_FILE):
        return False
    try:
        with open(SNAPSHOT_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)

        iface_keys = {
            "icon_theme": "icon-theme",
            "cursor_theme": "cursor-theme",
            "cursor_size": "cursor-size",
            "font_name": "font-name",
            "document_font_name": "document-font-name",
            "monospace_font_name": "monospace-font-name",
            "text_scaling_factor": "text-scaling-factor",
            "font_hinting": "font-hinting",
            "font_antialiasing": "font-antialiasing",
            "color_scheme": "color-scheme",
            "gtk_theme": "gtk-theme",
            "accent_color": "accent-color",
        }
        for k, gkey in iface_keys.items():
            if k in state and state[k] is not None:
                set_key("org.gnome.desktop.interface", gkey, state[k])

        wm_keys = {
            "titlebar_font": "titlebar-font",
            "focus_mode": "focus-mode",
            "action_double_click_titlebar": "action-double-click-titlebar",
            "action_middle_click_titlebar": "action-middle-click-titlebar",
            "action_right_click_titlebar": "action-right-click-titlebar",
            "button_layout": "button-layout",
        }
        for k, gkey in wm_keys.items():
            if k in state and state[k] is not None:
                set_key("org.gnome.desktop.wm.preferences", gkey, state[k])

        if "center_new_windows" in state:
            set_key("org.gnome.mutter", "center-new-windows", bool(state["center_new_windows"]))
        if state.get("picture_uri"):
            set_key("org.gnome.desktop.background", "picture-uri", state["picture_uri"])
        if state.get("picture_uri_dark"):
            set_key("org.gnome.desktop.background", "picture-uri-dark", state["picture_uri_dark"])

        return True
    except Exception as e:
        print(f"Error restoring snapshot: {e}")
        return False


def set_wallpaper_uris(light_uri: str | None = None, dark_uri: str | None = None) -> None:
    """Sets light and/or dark wallpaper URIs."""
    if light_uri:
        uri = light_uri if light_uri.startswith("file://") else f"file://{os.path.abspath(light_uri)}"
        set_key("org.gnome.desktop.background", "picture-uri", uri)
    if dark_uri:
        uri = dark_uri if dark_uri.startswith("file://") else f"file://{os.path.abspath(dark_uri)}"
        set_key("org.gnome.desktop.background", "picture-uri-dark", uri)
    set_key("org.gnome.desktop.background", "picture-options", "zoom")
