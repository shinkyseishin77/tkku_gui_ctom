# ui/menubar.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
# from io.storage import save_project, load_project
from project_io.storage import save_project, load_project
from export.exporter import export_code
from runtime.preview import preview_from_project

class MenuBar(ttk.Frame):
    def __init__(self, master, project_getter, on_project_loaded, on_changed):
        super().__init__(master)
        self.get_project = project_getter
        self.on_project_loaded = on_project_loaded
        self.on_changed = on_changed

        m = tk.Menu(master)
        master.config(menu=m)

        filem = tk.Menu(m, tearoff=False)
        m.add_cascade(label="File", menu=filem)
        filem.add_command(label="New", command=self._new)
        filem.add_command(label="Open...", command=self._open)
        filem.add_command(label="Save As...", command=self._saveas)
        filem.add_separator()
        filem.add_command(label="Export Python...", command=self._export)
        filem.add_command(label="Preview", command=self._preview)
        filem.add_separator()
        filem.add_command(label="Quit", command=master.destroy)

        helpm = tk.Menu(m, tearoff=False)
        m.add_cascade(label="Help", menu=helpm)
        helpm.add_command(label="About", command=lambda: messagebox.showinfo("About",
            "Tk UI Generator — Drag & drop generator untuk Tkinter.\n© 2025"))

    def _new(self):
        if not messagebox.askyesno("New Project", "Buat project baru? Perubahan yang belum disimpan akan hilang."):
            return
        self.on_project_loaded("new")

    def _open(self):
        p = filedialog.askopenfilename(title="Open Project", filetypes=[("TkUI Project","*.tkui")])
        if not p: return
        pm = load_project(p)
        self.on_project_loaded(pm)

    def _saveas(self):
        p = filedialog.asksaveasfilename(title="Save Project As", defaultextension=".tkui", filetypes=[("TkUI Project","*.tkui")])
        if not p: return
        save_project(self.get_project(), p)

    def _export(self):
        p = filedialog.asksaveasfilename(title="Export Python File", defaultextension=".py", filetypes=[("Python","*.py")])
        if not p: return
        export_code(self.get_project(), p)
        messagebox.showinfo("Exported", f"Berhasil export: {p}")

    def _preview(self):
        preview_from_project(self.get_project())
