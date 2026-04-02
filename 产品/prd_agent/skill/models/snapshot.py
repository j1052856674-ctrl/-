"""
PRD Agent - 快照模型
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
import json
import hashlib
import os


class ContentType(Enum):
    """内容类型"""
    PRD = "prd"
    PROTOTYPE = "prototype"
    FLOW = "flow"


@dataclass
class ContentBlock:
    """内容块 - PRD中的可独立比对单元"""
    id: str
    type: str
    title: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    hash: str = ""

    def __post_init__(self):
        if not self.hash:
            self.hash = self._calculate_hash()

    def _calculate_hash(self) -> str:
        content_str = f"{self.id}:{self.title}:{self.content}"
        return hashlib.md5(content_str.encode()).hexdigest()[:16]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "title": self.title,
            "content": self.content,
            "metadata": self.metadata,
            "hash": self.hash
        }


@dataclass
class Snapshot:
    """版本快照"""
    id: str
    version: int
    name: str
    created_at: str
    created_by: str
    input_params: Dict[str, Any]
    contents: Dict[ContentType, List[ContentBlock]] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "version": self.version,
            "name": self.name,
            "created_at": self.created_at,
            "created_by": self.created_by,
            "input_params": self.input_params,
            "contents": {
                k.value: [b.to_dict() for b in v]
                for k, v in self.contents.items()
            },
            "metadata": self.metadata,
            "tags": self.tags
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Snapshot':
        contents = {}
        for k, v in data.get("contents", {}).items():
            content_type = ContentType(k)
            contents[content_type] = [ContentBlock(**b) for b in v]
        return cls(
            id=data["id"],
            version=data["version"],
            name=data["name"],
            created_at=data["created_at"],
            created_by=data["created_by"],
            input_params=data["input_params"],
            contents=contents,
            metadata=data.get("metadata", {}),
            tags=data.get("tags", [])
        )


class SnapshotStore:
    """快照存储管理"""

    def __init__(self, storage_path: str = "./snapshots"):
        self.storage_path = storage_path
        self._snapshots: Dict[str, List[Snapshot]] = {}
        self._load_all()

    def _load_all(self):
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)
            return

        for filename in os.listdir(self.storage_path):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(self.storage_path, filename), 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        snapshot = Snapshot.from_dict(data)
                        if snapshot.name not in self._snapshots:
                            self._snapshots[snapshot.name] = []
                        self._snapshots[snapshot.name].append(snapshot)
                except Exception as e:
                    print(f"[SnapshotStore] 加载失败 {filename}: {e}")

    def save(self, snapshot: Snapshot):
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)

        filename = f"{snapshot.name}_{snapshot.version:03d}_{snapshot.id[:8]}.json"
        filepath = os.path.join(self.storage_path, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(snapshot.to_dict(), f, ensure_ascii=False, indent=2)

        if snapshot.name not in self._snapshots:
            self._snapshots[snapshot.name] = []
        self._snapshots[snapshot.name].append(snapshot)

    def get_latest(self, name: str) -> Optional[Snapshot]:
        snapshots = self._snapshots.get(name, [])
        if not snapshots:
            return None
        return max(snapshots, key=lambda s: s.version)

    def get_history(self, name: str) -> List[Snapshot]:
        return sorted(self._snapshots.get(name, []), key=lambda s: s.version)

    def get_next_version(self, name: str) -> int:
        latest = self.get_latest(name)
        return (latest.version + 1) if latest else 1