# app.py
import tkinter as tk
from tkinter import ttk, messagebox
from core.models import ProjectModel, WidgetNode
from ui.palette import Palette
from ui.canvas import DesignCanvas
from ui.inspector import Inspector
from ui.menubar import MenuBar
from assets.manager import add_asset

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tk UI Generator")
        self.geometry("1200x720")
        self.minsize(1000, 600)

        self.project = ProjectModel(name="My Desktop App", width=1000, height=700)

        MenuBar(self, lambda: self.project, self._on_project_loaded, self._on_changed)

        root = ttk.Panedwindow(self, orient="horizontal")
        root.pack(fill="both", expand=True)

        self.palette = Palette(root, self._on_pick_widget)
        root.add(self.palette, weight=1)

        self.canvas = DesignCanvas(root, self.project, self._on_select, self._on_changed)
        root.add(self.canvas, weight=4)

        self.inspector = Inspector(root, self._get_selected, self._apply_changes, lambda: self.project, self._add_asset)
        root.add(self.inspector, weight=2)

        self.selected_node = None
        self.status = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status, anchor="w").pack(fill="x")

        self.after(200, self._first_run_hint)

        self.inspector.asset_list.bind("<Double-Button-1>", self._add_image_from_list)

        self.canvas.canvas.bind("<ButtonRelease-1>", self._on_canvas_release, add="+")

    def _first_run_hint(self):
        messagebox.showinfo("Tips", "Klik widget di Palette untuk menambah ke Canvas.\n"
                            "Klik & drag objek di Canvas untuk memindahkan.\n"
                            "Gunakan Inspector untuk ubah properti.\n"
                            "Menu File → Export Python untuk menghasilkan code.")

    def _on_project_loaded(self, pm):
        if pm == "new":
            self.project = ProjectModel()
        else:
            self.project = pm
        self.canvas.project = self.project
        self.canvas.refresh()
        self.inspector.refresh_assets()
        self.status.set("Project loaded")

    def _on_changed(self):
        self.status.set("Changed")

    def _on_pick_widget(self, widget_type: str):
        self.canvas.add_widget(widget_type)

    def _on_select(self, node: WidgetNode | None):
        self.selected_node = node
        if not node:
            for k in ("id","type","text","x","y","w","h","command"):
                self.inspector.vars[k].set("")
            return
        self.inspector.vars["id"].set(node.id)
        self.inspector.vars["type"].set(node.type)
        self.inspector.vars["text"].set(node.props.get("text",""))
        self.inspector.vars["x"].set(str(node.geom["x"]))
        self.inspector.vars["y"].set(str(node.geom["y"]))
        self.inspector.vars["w"].set(str(node.geom["w"]))
        self.inspector.vars["h"].set(str(node.geom["h"]))
        # style
        self.inspector.style_vars["bg"].set(node.props.get("bg",""))
        self.inspector.style_vars["fg"].set(node.props.get("fg",""))
        self.inspector.style_vars["font_family"].set(node.props.get("font_family","Segoe UI"))
        self.inspector.style_vars["font_size"].set(str(node.props.get("font_size",11)))
        self.inspector.style_vars["bd"].set(str(node.props.get("bd",1)))

    def _apply_changes(self):
        self.canvas._redraw_widgets()
        self._on_changed()

    def _get_selected(self):
        return self.selected_node

    def _add_asset(self, name, path):
        add_asset(self.project, name, path)

    def _add_image_from_list(self, e):
        idx = self.inspector.asset_list.curselection()
        if not idx: return
        name = self.inspector.asset_list.get(idx[0])
        self.canvas.add_widget("Image", image_name=name)

    def _on_canvas_release(self, e):
        pass

if __name__ == "__main__":
    App().mainloop()
