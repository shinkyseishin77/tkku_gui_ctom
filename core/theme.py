# core/theme.py
from __future__ import annotations

DEFAULT_THEME = {
    "font_family": "Segoe UI",
    "font_size": 11,
    "fg": "#222222",
    "bg": "#f5f7fb",
    "accent": "#3b82f6",
    "accent_fg": "#ffffff",
    "muted": "#cbd5e1",
    "frame_bg": "#ffffff",
    "canvas_bg": "#ffffff",
    "grid": "#e5e7eb",
}

AUTO_STYLES = {
    "Label": {"bg": "frame_bg", "fg": "fg", "padx": 4, "pady": 2},
    "Button": {"bg": "accent", "fg": "accent_fg", "padx": 10, "pady": 6},
    "Entry": {"bg": "canvas_bg", "fg": "fg", "bd": 1},
    "Frame": {"bg": "frame_bg"},
    "Canvas": {"bg": "canvas_bg"},
    "Checkbutton": {"bg": "frame_bg", "fg": "fg"},
    "Radiobutton": {"bg": "frame_bg", "fg": "fg"},
    "Text": {"bg": "canvas_bg", "fg": "fg", "bd": 1},
    "Image": {"bg": "canvas_bg"},
}

def resolve_style(theme: dict, widget_type: str) -> dict:
    mapping = AUTO_STYLES.get(widget_type, {})
    resolved = {}
    for k, v in mapping.items():
        resolved[k] = theme.get(v, v) if isinstance(v, str) else v
    return resolved
