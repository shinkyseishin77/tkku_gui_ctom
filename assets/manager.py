# assets/manager.py
import os
from typing import Dict

def add_asset(project, name: str, path: str):
    project.assets[name] = path

def list_assets(project):
    return dict(project.assets)

def ensure_assets_copied(project, target_dir: str) -> Dict[str, str]:
    """
    Copy all assets into target_dir/assets and return a mapping name->relative path
    """
    out_dir = os.path.join(target_dir, "assets")
    os.makedirs(out_dir, exist_ok=True)
    mapping = {}
    for name, src in project.assets.items():
        ext = os.path.splitext(name)[1]
        safe_name = name.replace(" ", "_")
        dst = os.path.join(out_dir, safe_name)
        try:
            with open(src, "rb") as fsrc, open(dst, "wb") as fdst:
                fdst.write(fsrc.read())
            mapping[name] = os.path.join("assets", safe_name)
        except Exception as e:
            print("WARN: gagal copy asset", name, e)
    return mapping
