# core/models.py
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional
import uuid

WIDGET_TYPES = [
    "Label", "Button", "Entry", "Frame", "Canvas", "Checkbutton",
    "Radiobutton", "Text", "Image"
]

def gen_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"

@dataclass
class WidgetNode:
    id: str
    type: str
    parent: Optional[str] = None  # parent widget id (Frame/Canvas) or None for root
    props: Dict[str, Any] = field(default_factory=dict)  # widget properties (text, bg, fg, etc)
    geom: Dict[str, Any] = field(default_factory=lambda: {"x": 20, "y": 20, "w": 120, "h": 40})
    children: List[str] = field(default_factory=list)  # list of child ids

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "WidgetNode":
        return WidgetNode(**d)

@dataclass
class ProjectModel:
    name: str = "Untitled"
    width: int = 1000
    height: int = 700
    bg: str = "#f5f7fb"
    nodes: Dict[str, WidgetNode] = field(default_factory=dict)  # id -> node
    root_children: List[str] = field(default_factory=list)  # ids of children attached to root
    assets: Dict[str, str] = field(default_factory=dict)  # asset_name -> absolute path

    def add_node(self, node: WidgetNode):
        self.nodes[node.id] = node
        if node.parent:
            parent = self.nodes.get(node.parent)
            if parent:
                parent.children.append(node.id)
        else:
            self.root_children.append(node.id)

    def remove_node(self, node_id: str):
        node = self.nodes.get(node_id)
        if not node: return
        # remove from parent's children or root
        if node.parent and node.parent in self.nodes:
            parent = self.nodes[node.parent]
            if node_id in parent.children:
                parent.children.remove(node_id)
        else:
            if node_id in self.root_children:
                self.root_children.remove(node_id)
        # remove children recursively
        for cid in list(node.children):
            self.remove_node(cid)
        self.nodes.pop(node_id, None)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "width": self.width,
            "height": self.height,
            "bg": self.bg,
            "nodes": {k: v.to_dict() for k, v in self.nodes.items()},
            "root_children": list(self.root_children),
            "assets": dict(self.assets),
        }

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "ProjectModel":
        pm = ProjectModel(name=d.get("name","Untitled"), width=d.get("width",1000),
                          height=d.get("height",700), bg=d.get("bg","#f5f7fb"))
        pm.nodes = {k: WidgetNode.from_dict(v) for k, v in d.get("nodes", {}).items()}
        pm.root_children = d.get("root_children", [])
        pm.assets = d.get("assets", {})
        return pm
