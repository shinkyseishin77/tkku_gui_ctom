# ui/inspector.py
import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox
from core.models import WidgetNode
from core.theme import DEFAULT_THEME
from typing import Dict, Any

class Inspector(ttk.Frame):
    def __init__(self, master, getter_selected_node, apply_changes, project_getter, asset_adder):
        super().__init__(master)
        self.get_selected = getter_selected_node
        self.apply_changes = apply_changes
        self.get_project = project_getter
        self.add_asset = asset_adder
        ttk.Label(self, text="Inspector", font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=8, pady=6)
        self.frm = ttk.Notebook(self)
        self.frm.pack(fill="both", expand=True)
        self.general_tab = ttk.Frame(self.frm)
        self.style_tab = ttk.Frame(self.frm)
        self.asset_tab = ttk.Frame(self.frm)
        self.frm.add(self.general_tab, text="General")
        self.frm.add(self.style_tab, text="Style")
        self.frm.add(self.asset_tab, text="Assets")
        self._build_general()
        self._build_style()
        self._build_assets()

    # -------------------- General Tab --------------------
    def _build_general(self):
        f = self.general_tab
        self.vars: Dict[str, tk.StringVar] = {}
        fields = [("id",""), ("type",""), ("text",""), ("command",""), ("x","0"), ("y","0"), ("w","120"), ("h","40")]
        for i, (name, default) in enumerate(fields):
            ttk.Label(f, text=name).grid(row=i, column=0, sticky="w", padx=6, pady=4)
            var = tk.StringVar(value=default)
            ent = ttk.Entry(f, textvariable=var)
            ent.grid(row=i, column=1, sticky="ew", padx=6, pady=4)
            self.vars[name] = var
            if name in ("id","type"): ent.configure(state="readonly")
        f.grid_columnconfigure(1, weight=1)

        def apply():
            node = self.get_selected()
            if not node: return
            # apply geometry
            try:
                node.geom["x"] = int(self.vars["x"].get())
                node.geom["y"] = int(self.vars["y"].get())
                node.geom["w"] = int(self.vars["w"].get())
                node.geom["h"] = int(self.vars["h"].get())
            except ValueError:
                messagebox.showerror("Invalid value", "x, y, w, h must be integers"); return
            # apply props
            txt = self.vars["text"].get()
            if txt != "":
                node.props["text"] = txt
            cmd = self.vars["command"].get().strip()
            if cmd:
                node.props["command"] = cmd
            self.apply_changes()

        ttk.Button(f, text="Apply", command=apply).grid(row=len(fields), column=0, columnspan=2, sticky="ew", padx=6, pady=8)

    # -------------------- Style Tab --------------------
    def _build_style(self):
        f = self.style_tab
        self.style_vars: Dict[str, tk.StringVar] = {}
        sfields = [("bg",""), ("fg",""), ("font_family", DEFAULT_THEME["font_family"]),
                   ("font_size", str(DEFAULT_THEME["font_size"])), ("bd","1")]
        r = 0
        for name, default in sfields:
            ttk.Label(f, text=name).grid(row=r, column=0, sticky="w", padx=6, pady=4)
            var = tk.StringVar(value=default)
            ent = ttk.Entry(f, textvariable=var)
            ent.grid(row=r, column=1, sticky="ew", padx=6, pady=4)
            self.style_vars[name] = var
            r += 1

        def pick_bg():
            node = self.get_selected()
            if not node: return
            color = colorchooser.askcolor()[1]
            if color:
                self.style_vars["bg"].set(color)

        ttk.Button(f, text="Pick BG", command=pick_bg).grid(row=r, column=0, sticky="ew", padx=6, pady=4)
        ttk.Button(f, text="Apply Style", command=self._apply_style).grid(row=r, column=1, sticky="ew", padx=6, pady=4)
        f.grid_columnconfigure(1, weight=1)

    def _apply_style(self):
        node = self.get_selected()
        if not node: return
        for k, var in self.style_vars.items():
            v = var.get().strip()
            if v == "": continue
            if k == "font_size":
                try: v = int(v)
                except: continue
            if k == "bd":
                try: v = int(v)
                except: continue
            node.props[k] = v
        self.apply_changes()

    # -------------------- Assets Tab --------------------
    def _build_assets(self):
        f = self.asset_tab
        ttk.Button(f, text="Import Gambar...", command=self._import_asset).pack(fill="x", padx=6, pady=6)
        self.asset_list = tk.Listbox(f, height=10)
        self.asset_list.pack(fill="both", expand=True, padx=6, pady=6)
        ttk.Label(f, text="(Tarik item ke Canvas untuk buat Image)").pack(anchor="w", padx=6, pady=2)
        self.asset_list.bind("<B1-Motion>", self._start_drag)
        self.asset_list.bind("<ButtonRelease-1>", self._stop_drag)

        self._dragging = None

    def refresh_assets(self):
        self.asset_list.delete(0, "end")
        pm = self.get_project()
        for name in sorted(pm.assets.keys()):
            self.asset_list.insert("end", name)

    def _import_asset(self):
        paths = filedialog.askopenfilenames(title="Pilih gambar", filetypes=[("Images","*.png;*.gif;*.jpg;*.jpeg;*.bmp;*.tif;*.tiff")])
        if not paths: return
        for p in paths:
            name = os.path.basename(p)
            self.add_asset(name, p)
        self.refresh_assets()

    def _start_drag(self, e):
        # start dragging with a simple tooltip-like label
        if self._dragging: return
        idx = self.asset_list.curselection()
        if not idx: return
        name = self.asset_list.get(idx[0])
        self._dragging = tk.Toplevel(self)
        self._dragging.overrideredirect(True)
        tk.Label(self._dragging, text=f"Image: {name}", bg="#111827", fg="#f9fafb", padx=6, pady=3).pack()
        self._dragging.geometry(f"+{e.x_root+10}+{e.y_root+10}")

    def _stop_drag(self, e):
        if not self._dragging: return
        self._dragging.destroy()
        self._dragging = None

import os
