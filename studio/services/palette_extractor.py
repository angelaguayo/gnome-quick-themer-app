"""
Palette Extractor Service — Material-You / Pywal-style color extraction
using GdkPixbuf (zero external pip dependencies).
"""

import colorsys
import gi

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, int(r))):02x}{max(0, min(255, int(g))):02x}{max(0, min(255, int(b))):02x}"


def _hsl_to_hex(h: float, s: float, l: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return _rgb_to_hex(round(r * 255), round(g * 255), round(b * 255))


def _relative_luminance(r: int, g: int, b: int) -> float:
    def _chan(c: float) -> float:
        c /= 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * _chan(r) + 0.7152 * _chan(g) + 0.0722 * _chan(b)


def _contrast_fg(hex_bg: str) -> str:
    hex_bg = hex_bg.lstrip("#")
    r, g, b = int(hex_bg[0:2], 16), int(hex_bg[2:4], 16), int(hex_bg[4:6], 16)
    lum = _relative_luminance(r, g, b)
    return "#141618" if lum > 0.35 else "#f7f7f7"


def extract_palette_from_image(image_path: str, color_scheme: str = "dark") -> dict:
    """
    Loads an image via GdkPixbuf, quantizes its colors, and builds a calibrated
    GNOME Theme Studio palette dict.
    """
    pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(image_path, 64, 64, True)
    pixels = pixbuf.get_pixels()
    n_channels = pixbuf.get_n_channels()
    rowstride = pixbuf.get_rowstride()
    width = pixbuf.get_width()
    height = pixbuf.get_height()

    # Quantize into 16-step RGB buckets to find dominant and vibrant colors
    buckets: dict[tuple[int, int, int], list[int]] = {}
    for y in range(height):
        offset = y * rowstride
        for x in range(width):
            idx = offset + x * n_channels
            r = pixels[idx]
            g = pixels[idx + 1]
            b = pixels[idx + 2]
            if n_channels == 4 and pixels[idx + 3] < 128:
                continue
            key = (r >> 4, g >> 4, b >> 4)
            if key not in buckets:
                buckets[key] = [0, 0, 0, 0]
            buckets[key][0] += r
            buckets[key][1] += g
            buckets[key][2] += b
            buckets[key][3] += 1

    if not buckets:
        raise ValueError("La imagen no contiene píxeles válidos.")

    colors = []
    for r_sum, g_sum, b_sum, count in buckets.values():
        r = r_sum / count
        g = g_sum / count
        b = b_sum / count
        h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
        colors.append({
            "r": r, "g": g, "b": b,
            "h": h, "s": s, "l": l,
            "count": count,
            "vibrance": s * (1.0 - abs(2.0 * l - 1.0)) * (count ** 0.35),
        })

    # Pick most vibrant color for primary accent
    vibrant_sorted = sorted(colors, key=lambda c: c["vibrance"], reverse=True)
    primary = vibrant_sorted[0]

    # Pick secondary accent with distinct hue
    secondary = primary
    for c in vibrant_sorted[1:]:
        hue_diff = min(abs(c["h"] - primary["h"]), 1.0 - abs(c["h"] - primary["h"]))
        if hue_diff > 0.08 and c["s"] > 0.25:
            secondary = c
            break

    # Dominant hue for subtle background tinting
    dominant = max(colors, key=lambda c: c["count"])
    bg_hue = dominant["h"]
    bg_sat = min(0.18, max(0.05, dominant["s"] * 0.28))

    # Calibrate accent saturation/lightness so it pops cleanly
    acc_sat = max(0.45, min(0.85, primary["s"] if primary["s"] > 0.2 else 0.65))
    sec_sat = max(0.40, min(0.80, secondary["s"] if secondary["s"] > 0.2 else 0.55))

    if color_scheme == "light":
        acc_l = max(0.36, min(0.50, primary["l"]))
        sec_l = max(0.38, min(0.52, secondary["l"]))
        accent_color = _hsl_to_hex(primary["h"], acc_sat, acc_l)
        accent_secondary = _hsl_to_hex(secondary["h"], sec_sat, sec_l)

        window_bg = _hsl_to_hex(bg_hue, bg_sat, 0.95)
        sidebar_bg = _hsl_to_hex(bg_hue, bg_sat, 0.91)
        headerbar_bg = _hsl_to_hex(bg_hue, bg_sat, 0.93)
        surface_elevated = _hsl_to_hex(bg_hue, bg_sat * 0.8, 0.98)
        text_primary = _hsl_to_hex(bg_hue, min(0.15, bg_sat), 0.14)
        text_muted = _hsl_to_hex(bg_hue, min(0.12, bg_sat), 0.42)
        border_color = _hsl_to_hex(bg_hue, bg_sat, 0.84)
        border_active = _hsl_to_hex(bg_hue, bg_sat, 0.74)
    else:
        acc_l = max(0.56, min(0.72, primary["l"]))
        sec_l = max(0.54, min(0.70, secondary["l"]))
        accent_color = _hsl_to_hex(primary["h"], acc_sat, acc_l)
        accent_secondary = _hsl_to_hex(secondary["h"], sec_sat, sec_l)

        window_bg = _hsl_to_hex(bg_hue, bg_sat, 0.14)
        sidebar_bg = _hsl_to_hex(bg_hue, bg_sat, 0.11)
        headerbar_bg = _hsl_to_hex(bg_hue, bg_sat, 0.12)
        surface_elevated = _hsl_to_hex(bg_hue, bg_sat, 0.19)
        text_primary = _hsl_to_hex(bg_hue, min(0.12, bg_sat), 0.91)
        text_muted = _hsl_to_hex(bg_hue, min(0.10, bg_sat), 0.62)
        border_color = _hsl_to_hex(bg_hue, bg_sat, 0.23)
        border_active = _hsl_to_hex(bg_hue, bg_sat, 0.30)

    return {
        "color_scheme": color_scheme,
        "accent_color": accent_color,
        "accent_fg": _contrast_fg(accent_color),
        "accent_secondary": accent_secondary,
        "window_bg": window_bg,
        "sidebar_bg": sidebar_bg,
        "surface_elevated": surface_elevated,
        "headerbar_bg": headerbar_bg,
        "text_primary": text_primary,
        "text_muted": text_muted,
        "border_color": border_color,
        "border_active": border_active,
    }
