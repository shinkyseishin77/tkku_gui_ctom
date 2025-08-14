# ui/palette.py
import tkinter as tk
from tkinter import ttk
from core.models import WIDGET_TYPES

class Palette(ttk.Frame):
    def __init__(self, master, on_pick):
        super().__init__(master)
        self.on_pick = on_pick
        ttk.Label(self, text="Widget Palette", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=8, pady=6)
        self._build_list()

    def _build_list(self):
        frm = ttk.Frame(self)
        frm.pack(fill="both", expand=True, padx=6, pady=6)
        for i, w in enumerate(WIDGET_TYPES):
            btn = ttk.Button(frm, text=w, command=lambda t=w: self.on_pick(t))
            btn.grid(row=i//2, column=i%2, sticky="ew", padx=4, pady=4)
        for c in range(2):
            frm.grid_columnconfigure(c, weight=1)
