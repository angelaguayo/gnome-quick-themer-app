"""
Diagnostics Service — Checks GNOME theming prerequisites and provides 1-click fixes.
"""

import os
import shutil
import subprocess
from dataclasses import dataclass

from engine import installer


@dataclass
class DiagnosticItem:
    id: str
    title: str
    subtitle: str
    ok: bool
    fixable: bool = False
    fix_label: str = "Reparar"


def run_diagnostics() -> list[DiagnosticItem]:
    """Runs health checks for GNOME Theme Studio."""
    items: list[DiagnosticItem] = []

    # 1. sassc compiler
    sassc_path = shutil.which("sassc")
    items.append(DiagnosticItem(
        id="sassc",
        title="Compilador SCSS (sassc)",
        subtitle=f"Encontrado en {sassc_path}" if sassc_path else "No instalado — requerido para compilar temas",
        ok=sassc_path is not None,
        fixable=False,
    ))

    # 2. user-theme GNOME Shell extension
    ext_active = False
    ext_installed = False
    if shutil.which("gnome-extensions"):
        proc = subprocess.run(
            ["gnome-extensions", "info", installer.USER_THEME_UUID],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        if proc.returncode == 0:
            ext_installed = True
            up = proc.stdout.upper()
            ext_active = "ACTIVE" in up or "ENABLED" in up

    if ext_active:
        sub = "Extensión user-theme activa (permite cambiar el Shell)"
    elif ext_installed:
        sub = "Instalada pero desactivada"
    else:
        sub = "No instalada (gnome-shell-extension-user-theme)"

    items.append(DiagnosticItem(
        id="user_theme",
        title="Extensión User Themes",
        subtitle=sub,
        ok=ext_active,
        fixable=ext_installed and not ext_active,
        fix_label="Activar",
    ))

    # 3. Flatpak gtk-4.0 global override
    if shutil.which("flatpak"):
        proc = subprocess.run(
            ["flatpak", "override", "--user", "--show"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        has_fp = "xdg-config/gtk-4.0" in (proc.stdout or "")
        items.append(DiagnosticItem(
            id="flatpak",
            title="Permisos Flatpak para GTK4",
            subtitle="Override global xdg-config/gtk-4.0 activo" if has_fp else "Sin permiso global (algunas apps Flatpak ignorarán el tema)",
            ok=has_fp,
            fixable=not has_fp,
            fix_label="Conceder permiso",
        ))
    else:
        items.append(DiagnosticItem(
            id="flatpak",
            title="Flatpak",
            subtitle="Flatpak no está instalado en el sistema",
            ok=True,
            fixable=False,
        ))

    # 4. Firefox profiles
    ff_dirs = installer.get_firefox_profile_dirs()
    items.append(DiagnosticItem(
        id="firefox",
        title="Perfiles de Firefox / LibreWolf",
        subtitle=f"{len(ff_dirs)} perfil(es) detectado(s)" if ff_dirs else "No se detectaron perfiles de Firefox",
        ok=len(ff_dirs) > 0,
        fixable=False,
    ))

    # 5. GTK4 ~/.config/gtk-4.0/gtk.css active
    gtk4_css = os.path.expanduser("~/.config/gtk-4.0/gtk.css")
    items.append(DiagnosticItem(
        id="gtk4_css",
        title="Hoja de estilos Libadwaita",
        subtitle=f"Activa en {gtk4_css}" if os.path.exists(gtk4_css) else "Sin tema Libadwaita personalizado aplicado aún",
        ok=os.path.exists(gtk4_css),
        fixable=False,
    ))

    return items


def apply_fix(item_id: str) -> tuple[bool, str]:
    """Applies a 1-click fix for a fixable diagnostic item."""
    if item_id == "user_theme":
        proc = subprocess.run(
            ["gnome-extensions", "enable", installer.USER_THEME_UUID],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        if proc.returncode == 0:
            return True, "Extensión User Themes activada."
        return False, proc.stderr.strip() or "No se pudo activar user-theme."

    if item_id == "flatpak":
        proc = subprocess.run(
            ["flatpak", "override", "--user", "--filesystem=xdg-config/gtk-4.0:ro"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        if proc.returncode == 0:
            return True, "Permiso Flatpak xdg-config/gtk-4.0:ro concedido."
        return False, proc.stderr.strip() or "No se pudo aplicar override de Flatpak."

    return False, "No hay reparación automática disponible."
