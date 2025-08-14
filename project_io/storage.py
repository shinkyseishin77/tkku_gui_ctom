# io/storage.py
import json, os
from core.models import ProjectModel, WidgetNode

def save_project(project: ProjectModel, path: str):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(project.to_dict(), f, indent=2)

def load_project(path: str) -> ProjectModel:
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    return ProjectModel.from_dict(d)
