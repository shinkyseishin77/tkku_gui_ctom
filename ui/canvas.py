# ui/canvas.py
import tkinter as tk
from tkinter import ttk
from core.models import WidgetNode, gen_id
from core.theme import resolve_style, DEFAULT_THEME
from core.utils import nice_round, clamp

class DesignCanvas(ttk.Frame):
    def __init__(self, master, project, on_select, on_changed):
        super().__init__(master)
        self.project = project
        self.on_select = on_select
        self.on_changed = on_changed
        self.grid_size = 10
        self.snap = True

        self.canvas = tk.Canvas(self, bg=DEFAULT_THEME["canvas_bg"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._draw_grid)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

        # mapping from widget node id to Tk widget
        self.widgets = {}
        self.selected_id = None
        self.drag_offset = (0,0)

        self._build_overlay()

    def _build_overlay(self):
        top = ttk.Frame(self)
        top.place(relx=1.0, rely=0.0, anchor="ne")
        self.snap_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top, text="Snap", variable=self.snap_var, command=self._toggle_snap).pack(side="right", padx=6, pady=6)
        ttk.Button(top, text="Clear", command=self._clear).pack(side="right", padx=6, pady=6)

    def _toggle_snap(self):
        self.snap = self.snap_var.get()

    def _clear(self):
        for wid in list(self.project.root_children):
            self.project.remove_node(wid)
        self.refresh()

    def _draw_grid(self, e=None):
        self.canvas.delete("grid")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        s = self.grid_size
        for x in range(0, w, s):
            self.canvas.create_line(x, 0, x, h, fill="#e5e7eb", tags="grid")
        for y in range(0, h, s):
            self.canvas.create_line(0, y, w, y, fill="#e5e7eb", tags="grid")
        self._redraw_widgets()

    # -------- public API --------
    def add_widget(self, widget_type: str, image_name: str | None = None, at=None):
        nid = gen_id(widget_type.lower())
        node = WidgetNode(id=nid, type=widget_type)
        style = resolve_style(DEFAULT_THEME, widget_type)
        node.props.update(style)
        if widget_type in ("Label","Button"):
            node.props.setdefault("text", widget_type)
        if widget_type == "Image":
            if not image_name:
                return
            node.props["image_name"] = image_name
            node.geom.update({"w": 160, "h": 120})
        if at:
            node.geom["x"], node.geom["y"] = at
        self.project.add_node(node)
        self._create_widget(node)
        self.select(nid)
        self.on_changed()

    def refresh(self):
        self.canvas.delete("all")
        self._draw_grid()
        self.widgets.clear()
        for nid in self.project.root_children:
            self._create_widget(self.project.nodes[nid])

    def select(self, nid: str | None):
        self.selected_id = nid
        self._redraw_widgets()
        if nid:
            self.on_select(self.project.nodes[nid])
        else:
            self.on_select(None)

    # -------- internals --------
    def _create_widget(self, node: WidgetNode):
        x, y, w, h = node.geom["x"], node.geom["y"], node.geom["w"], node.geom["h"]
        # background rect (for selection/drag)
        rect = self.canvas.create_rectangle(x, y, x+w, y+h, fill="", outline="#60a5fa", width=2, tags=("node", node.id))
        # label to display what it is
        label_text = node.props.get("text", node.type)
        if node.type == "Image":
            label_text = f"Image: {node.props.get('image_name','?')}"
        txt = self.canvas.create_text(x+8, y+8, text=label_text, anchor="nw", tags=("node", node.id))
        self.widgets[node.id] = (rect, txt)
        self._apply_style(node)

    def _apply_style(self, node: WidgetNode):
        rect, txt = self.widgets[node.id]
        bg = node.props.get("bg", "")
        if bg:
            # self.canvas.itemconfigure(rect, fill=bg if not bg.startswith("#") else bg+"20")  # light fill
            self.canvas.itemconfigure(rect, fill=bg)
        self.canvas.itemconfigure(txt, font=(node.props.get("font_family","Segoe UI"),
                                            int(node.props.get("font_size",11)),
                                            "bold" if node.type=="Button" else "normal"))

    def _redraw_widgets(self):
        # for nid, (rect, txt) in self.widgets.items():
        #     node = self.project.nodes[nid]
        #     x, y, w, h = node.geom["x"], node.geom["y"], node.geom["w"], node.geom["h"]
        #     self.canvas.coords(rect, x, y, x+w, y+h)
        #     self.canvas.coords(txt, x+8, y+8)
        #     # highlight selection
        #     if nid == self.selected_id:
        #         self.canvas.itemconfigure(rect, outline="#2563eb", width=3)
        #     else:
        #         self.canvas.itemconfigure(rect, outline="#93c5fd", width=2)
        for nid, (rect, txt) in list(self.widgets.items()):
            if nid not in self.project.nodes:
                self.canvas.delete(rect)
                self.canvas.delete(txt)
                del self.widgets[nid]
                continue

            node = self.project.nodes[nid]
            x, y, w, h = node.geom["x"], node.geom["y"], node.geom["w"], node.geom["h"]
            self.canvas.coords(rect, x, y, x+w, y+h)
            self.canvas.coords(txt, x+8, y+8)

            if nid == self.selected_id:
                self.canvas.itemconfigure(rect, outline="#2563eb", width=3)
            else:
                self.canvas.itemconfigure(rect, outline="#93c5fd", width=2)

    def _hit_test(self, x, y):
        items = self.canvas.find_overlapping(x, y, x, y)
        for it in items:
            tags = self.canvas.gettags(it)
            if "node" in tags:
                for t in tags:
                    if t != "node":
                        return t
        return None

    def _on_click(self, e):
        nid = self._hit_test(e.x, e.y)
        if nid:
            self.select(nid)
            node = self.project.nodes[nid]
            self.drag_offset = (e.x - node.geom["x"], e.y - node.geom["y"])
        else:
            self.select(None)

    def _on_drag(self, e):
        if not self.selected_id:
            return
        node = self.project.nodes[self.selected_id]
        x = e.x - self.drag_offset[0]
        y = e.y - self.drag_offset[1]
        if self.snap:
            x = nice_round(x, self.grid_size)
            y = nice_round(y, self.grid_size)
        x = clamp(x, 0, max(0, self.canvas.winfo_width()-node.geom["w"]))
        y = clamp(y, 0, max(0, self.canvas.winfo_height()-node.geom["h"]))
        node.geom["x"], node.geom["y"] = x, y
        self._redraw_widgets()

    def _on_release(self, e):
        if self.selected_id:
            self.on_changed()
