#!/usr/bin/env bash
set -euo pipefail

APP_ID="io.github.angelaguayo.GnomeThemeStudio"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

INSTALL_DIR="$HOME/.local/share/gnome-theme-studio"
BIN_DIR="$HOME/.local/bin"
APPS_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
META_DIR="$HOME/.local/share/metainfo"

echo "Instalando GNOME Theme Studio en $INSTALL_DIR ..."

mkdir -p "$INSTALL_DIR" "$BIN_DIR" "$APPS_DIR" "$ICON_DIR" "$META_DIR"

cp -r "$SCRIPT_DIR/engine" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/base_theme" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/studio" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/gnome-theme-studio" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/gnome-theme-studio"

ln -sf "$INSTALL_DIR/gnome-theme-studio" "$BIN_DIR/gnome-theme-studio"
cp "$SCRIPT_DIR/assets/$APP_ID.svg" "$ICON_DIR/$APP_ID.svg"
cp "$SCRIPT_DIR/data/$APP_ID.desktop" "$APPS_DIR/$APP_ID.desktop"
cp "$SCRIPT_DIR/data/$APP_ID.metainfo.xml" "$META_DIR/$APP_ID.metainfo.xml"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "$HOME/.local/share/icons/hicolor" || true
fi

echo "Instalación completada. Puedes lanzarla desde el menú de aplicaciones o ejecutando: gnome-theme-studio"
