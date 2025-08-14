# runtime/preview.py
import tkinter as tk
from tkinter import ttk
from core.models import ProjectModel, WidgetNode

def preview_from_project(project: ProjectModel):
    top = tk.Toplevel()
    top.title("[Preview] " + project.name)
    top.geometry(f"{project.width}x{project.height}")
    top.configure(bg=project.bg)

    # Minimal preview: map nodes to actual Tk widgets
    for nid in project.root_children:
        node = project.nodes[nid]
        w = _create_widget(top, node)
        w.place(x=node.geom["x"], y=node.geom["y"], width=node.geom["w"], height=node.geom["h"])

def _create_widget(parent, node: WidgetNode):
    t = node.type
    props = node.props.copy()
    text = props.get("text", t)
    bg = props.get("bg", None)
    fg = props.get("fg", None)
    font = (props.get("font_family","Segoe UI"), int(props.get("font_size",11)))
    common = {}
    if bg: common["background"] = bg
    if t == "Label":
        return ttk.Label(parent, text=text)
    if t == "Button":
        return ttk.Button(parent, text=text)
    if t == "Entry":
        return ttk.Entry(parent)
    if t == "Frame":
        return ttk.Frame(parent)
    if t == "Canvas":
        return tk.Canvas(parent, bg=bg or "#ffffff")
    if t == "Checkbutton":
        return ttk.Checkbutton(parent, text=text)
    if t == "Radiobutton":
        return ttk.Radiobutton(parent, text=text)
    if t == "Text":
        return tk.Text(parent, bg=bg or "#ffffff")
    if t == "Image":
        # placeholder
        return ttk.Label(parent, text=f"[Image] {node.props.get('image_name','?')}")
    return ttk.Label(parent, text=f"Unsupported: {t}")
