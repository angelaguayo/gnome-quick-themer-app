<div align="center">
  <img src="assets/io.github.angelaguayo.GnomeThemeStudio.svg" alt="GNOME Theme Studio Logo" width="96" height="96" />
  <h1>GNOME Theme Studio</h1>
  <p>
    <strong>Suite nativa GTK 4 + Libadwaita para personalizar GNOME de forma integral, rápida y sin dependencias externas de Python.</strong>
  </p>

  <p>
    <img src="https://img.shields.io/badge/GTK-4.0-4a86cf?style=flat-square&logo=gnome&logoColor=white" alt="GTK 4.0" />
    <img src="https://img.shields.io/badge/Libadwaita-1.x-3584e4?style=flat-square" alt="Libadwaita" />
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white" alt="Python 3" />
    <img src="https://img.shields.io/badge/License-MIT-a7c080?style=flat-square" alt="MIT License" />
  </p>

  <p>
    <a href="https://angelaguayo.github.io/gnome-quick-themer-app/">Sitio Web</a> •
    <a href="#características-principales">Características</a> •
    <a href="#requisitos">Requisitos</a> •
    <a href="#instalación">Instalación</a> •
    <a href="#uso-y-atajos">Uso y Atajos</a> •
    <a href="#arquitectura">Arquitectura</a>
  </p>
</div>

---

**GNOME Theme Studio** (`io.github.angelaguayo.GnomeThemeStudio`) es una aplicación nativa inspirada en `gnome-quick-themer`, diseñada como una "navaja suiza" para personalizar tu escritorio GNOME sin servidores web locales ni paquetes `pip` adicionales.

## Características principales

- **Galería de 28 Presets:** Búsqueda instantánea, filtros (*Todos / Oscuros / Claros / Propios*), muestras de color y aplicación en 1 clic. Incluye Everforest, Tokyo Night, Catppuccin, Nord, Rosé Pine, Dracula, Gruvbox, Kanagawa, Cyberpunk 2077, Nothing OS, Adwaita y más.
- **Vista Previa en Vivo (Live Preview):** Ventana miniatura interactiva en tiempo real que refleja colores, radios de borde, grosor de contorno y estilo de controles antes de aplicar cambios al sistema.
- **Estudio de Color + Extractor Material-You:** Edita los 14 tokens principales y semánticos, importa/exporta paletas `.json` o extrae automáticamente una paleta armónica desde cualquier wallpaper usando `GdkPixbuf`.
- **Geometría, Shell y Mutter:** Ajusta radio de ventanas y botones, grosor de bordes, opacidad del panel superior, radio de popups/Quick Settings, disposición y estilo de controles de ventana, centrado automático y modo de foco.
- **Apariencia (Iconos, Cursores y Fuentes):** Selector nativo de temas de iconos y cursores, tamaño del cursor, fuentes del sistema, escala de texto, *hinting* y *antialiasing*.
- **Wallpapers 4K y Dual Light/Dark:** Generador vectorial SVG (`abstract_waves`, `aurora`, `geometric`) y selector de fondos independientes para modo claro y oscuro.
- **Integraciones del Sistema:** Propagación automática a GTK 4 / Libadwaita (`~/.config/gtk-4.0`), GTK 3, GNOME Shell, Flatpak, Firefox/LibreWolf y sincronización de paletas con **GNOME Ptyxis**, **GNOME Terminal**, **Kitty** y **Alacritty**.
- **Sistema, Diagnóstico y Respaldo:** Verificación de `sassc`, extensión `user-theme`, permisos globales de Flatpak con reparación en 1 clic, snapshots automáticos y restauración limpia a GNOME Vanilla.

---

## Requisitos

La aplicación utiliza únicamente la pila nativa del sistema (Python 3 + PyGObject + GTK 4 + Libadwaita) y el compilador `sassc` para compilar SCSS a CSS.

### Fedora / Nobara
```bash
sudo dnf install python3-gobject gtk4 libadwaita sassc gnome-shell-extension-user-theme
```

### Ubuntu / Debian / Pop!_OS
```bash
sudo apt install python3-gi gir1.2-gtk-4.0 gir1.2-adw-1 sassc gnome-shell-extension-user-theme
```

### Arch Linux / Manjaro / EndeavourOS
```bash
sudo pacman -S python-gobject gtk4 libadwaita sassc gnome-shell-extensions
```

> **Nota sobre GNOME Shell:** Para aplicar temas al panel superior, calendario y Quick Settings de GNOME Shell, asegúrate de tener habilitada la extensión **User Themes** (`user-theme@gnome-shell-extensions.gcampax.github.com`). Puedes activarla directamente desde la pestaña **Sistema y Salud** dentro de la app.

---

## Instalación

### Opción 1: Instalación en el usuario (`~/.local`) — Recomendada

Clona el repositorio y ejecuta el script de instalación:

```bash
git clone https://github.com/angelaguayo/gnome-quick-themer-app.git
cd gnome-quick-themer-app
./install.sh
```

Esto instalará la aplicación en `~/.local/share/gnome-theme-studio`, creará el lanzador en `~/.local/bin/gnome-theme-studio` y registrará el icono, archivo `.desktop` y metadatos para que aparezca en el menú de aplicaciones de GNOME.

### Opción 2: Ejecución directa (sin instalar)

```bash
git clone https://github.com/angelaguayo/gnome-quick-themer-app.git
cd gnome-quick-themer-app
./gnome-theme-studio
```

### Desinstalación

Para eliminar la aplicación por completo del directorio `~/.local`:

```bash
./uninstall.sh
```

---

## Uso y Atajos

| Atajo | Acción |
| :--- | :--- |
| `Ctrl` + `Enter` | Compilar y aplicar la configuración actual al sistema |
| `Ctrl` + `Q` | Cerrar GNOME Theme Studio |

### Secciones de la aplicación

1. **Presets:** Explora los 28 temas incluidos o tus presets guardados.
2. **Estudio de Color:** Personaliza tokens de acento, fondos, superficies y colores semánticos, o extrae una paleta desde una imagen.
3. **Geometría y Shell:** Configura radios de esquina, bordes, opacidad del panel superior y controles de ventana.
4. **Apariencia:** Cambia temas de iconos, cursores y tipografías del sistema.
5. **Wallpapers:** Genera fondos vectoriales 4K o asigna wallpapers separados para modo claro y oscuro.
6. **Integraciones:** Sincroniza con GTK4/Libadwaita, Flatpak, Firefox/LibreWolf y emuladores de terminal.
7. **Sistema y Salud:** Diagnóstico en tiempo real, reparación de permisos Flatpak y restauración a GNOME Vanilla.

---

## Arquitectura

```text
gnome-quick-themer-app/
├── gnome-theme-studio      # Lanzador principal Python
├── install.sh              # Instalador en ~/.local
├── uninstall.sh            # Desinstalador limpio
├── base_theme/             # Plantillas SCSS base (GTK3, GTK4, GNOME Shell, Firefox)
├── engine/                 # Motor de compilación SCSS, presets, wallpapers e instalador
├── studio/                 # Interfaz gráfica GTK 4 + Libadwaita
│   ├── app.py              # Adw.Application, acciones y atajos
│   ├── window.py           # Ventana principal con navegación lateral y Live Preview
│   ├── pages/              # Páginas de cada sección del estudio
│   └── services/           # Diagnóstico, gsettings, extractor de paleta y terminales
├── data/                   # Archivo .desktop y AppStream metainfo.xml
├── assets/                 # Icono SVG de la aplicación
└── docs/                   # Sitio web estático para GitHub Pages
```

---

## Licencia

Distribuido bajo la licencia **MIT**. Consulta el archivo [`LICENSE`](LICENSE) para más detalles.
