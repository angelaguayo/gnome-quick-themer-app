#!/usr/bin/env bash
set -euo pipefail

APP_ID="io.github.angelaguayo.GnomeThemeStudio"

rm -rf "$HOME/.local/share/gnome-theme-studio"
rm -f "$HOME/.local/bin/gnome-theme-studio"
rm -f "$HOME/.local/share/applications/$APP_ID.desktop"
rm -f "$HOME/.local/share/icons/hicolor/scalable/apps/$APP_ID.svg"
rm -f "$HOME/.local/share/metainfo/$APP_ID.metainfo.xml"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" || true
fi

echo "GNOME Theme Studio desinstalado limpiamente."
