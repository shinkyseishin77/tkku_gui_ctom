# core/utils.py
from __future__ import annotations
import tkinter as tk
from typing import Tuple

def clamp(v, a, b): return max(a, min(b, v))

def rect_contains(x, y, r):
    rx, ry, rw, rh = r
    return (rx <= x <= rx+rw) and (ry <= y <= ry+rh)

def nice_round(n: float, step: int = 5) -> int:
    return int(round(n / step) * step)

def tk_color(hex_color: str) -> str:
    # Accepts #rgb or #rrggbb or named color
    return hex_color

def make_tooltip(widget: tk.Widget, text: str):
    tip = tk.Toplevel(widget)
    tip.withdraw()
    tip.overrideredirect(True)
    lbl = tk.Label(tip, text=text, bg="#111827", fg="#f9fafb", padx=8, pady=4)
    lbl.pack()
    def enter(e):
        tip.deiconify()
        x = widget.winfo_rootx() + 10
        y = widget.winfo_rooty() + widget.winfo_height() + 6
        tip.geometry(f"+{x}+{y}")
    def leave(e):
        tip.withdraw()
    widget.bind("<Enter>", enter)
    widget.bind("<Leave>", leave)
    return tip
