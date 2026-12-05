"""Colours, fonts and asset helpers shared by the Open3u interface."""

from __future__ import annotations

import os
import sys

import customtkinter as ctk

APP_NAME = "Open3u"
APP_TAGLINE = "Upgrade e flash firmware iOS"
APP_VERSION = "1.0.0"

BG = "#EDF1F7"
SURFACE = "#FFFFFF"
SURFACE_MUTED = "#F4F6FA"
BORDER = "#DEE4EE"
TEXT = "#12161F"
TEXT_MUTED = "#6B7585"

ACCENT = "#0A7CFF"
ACCENT_HOVER = "#0068D9"
ACCENT_SOFT = "#E8F1FF"

DANGER = "#E5372C"
DANGER_HOVER = "#C42A20"
DANGER_SOFT = "#FDECEA"

SUCCESS = "#149A5B"
SUCCESS_SOFT = "#E6F6EE"

WARNING = "#D98300"
WARNING_SOFT = "#FFF4E2"

CONSOLE_BG = "#0F1420"
CONSOLE_FG = "#CFE0F5"

_UI_FAMILY = {"darwin": "Helvetica Neue", "win32": "Segoe UI"}.get(
    sys.platform, "DejaVu Sans"
)
_MONO_FAMILY = {"darwin": "Menlo", "win32": "Consolas"}.get(
    sys.platform, "DejaVu Sans Mono"
)


def ui_font(size: int, weight: str = "normal") -> tuple:
    """A Tk font tuple for interface text."""
    if weight == "normal":
        return (_UI_FAMILY, size)
    return (_UI_FAMILY, size, weight)


def mono_font(size: int) -> tuple:
    """A Tk font tuple for console output."""
    return (_MONO_FAMILY, size)


def resource_path(*parts: str) -> str:
    """Path of a bundled resource, from the sources and from a PyInstaller build."""
    base = getattr(sys, "_MEIPASS", None)
    if base is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


ICON_PNG = resource_path("assets", "icon.png")
ICON_ICO = resource_path("assets", "icon.ico")


def _load_icon(size: int | None = None):
    from PIL import Image

    if not os.path.isfile(ICON_PNG):
        return None
    image = Image.open(ICON_PNG).convert("RGBA")
    if size:
        image = image.resize((size, size), Image.LANCZOS)
    return image


def icon_image(size: int = 44):
    """A CTkImage with the application icon, or None when the asset is missing."""
    try:
        image = _load_icon(size)
    except Exception:
        return None
    if image is None:
        return None
    return ctk.CTkImage(light_image=image, dark_image=image, size=(size, size))


def apply_window_icon(window) -> None:
    """Best effort window icon on Linux, macOS and Windows."""
    try:
        from PIL import ImageTk

        image = _load_icon(256)
        if image is not None:
            photo = ImageTk.PhotoImage(image)
            window.iconphoto(True, photo)
            window._open3u_icon = photo  # keep a reference alive
    except Exception:
        pass
    if os.name == "nt" and os.path.isfile(ICON_ICO):
        try:
            window.iconbitmap(ICON_ICO)
        except Exception:
            pass
