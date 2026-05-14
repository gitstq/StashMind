"""
StashMind Models - Data structures for stash management
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
import json
import hashlib


class StashType(Enum):
    """Stash entry type"""
    NORMAL = "normal"
    INDEX = "index"
    UNTRACKED = "untracked"
    ALL = "all"


class StashStatus(Enum):
    """Stash status"""
    ACTIVE = "active"
    APPLIED = "applied"
    DROPPED = "dropped"
    ARCHIVED = "archived"


@dataclass
class StashTag:
    """Tag for organizing stashes"""
    name: str
    color: str = "blue"
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "color": self.color,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StashTag":
        return cls(
            name=data["name"],
            color=data.get("color", "blue"),
            description=data.get("description", ""),
            created_at=datetime.fromisoformat(data["created_at"]) if "created_at" in data else datetime.now(),
        )


@dataclass
class StashEntry:
    """Represents a single stash entry"""
    stash_id: str  # stash@{n}
    branch: str
    message: str
    commit_hash: str
    commit_short: str
    created_at: datetime
    stash_type: StashType = StashType.NORMAL
    status: StashStatus = StashStatus.ACTIVE
    tags: List[str] = field(default_factory=list)
    files_changed: int = 0
    insertions: int = 0
    deletions: int = 0
    repo_path: str = ""
    description: str = ""
    
    def __post_init__(self):
        """Generate unique identifier"""
        if not self.stash_id:
            self.stash_id = self.generate_id()
    
    @staticmethod
    def generate_id() -> str:
        """Generate unique stash ID"""
        timestamp = datetime.now().isoformat()
        return hashlib.md5(timestamp.encode()).hexdigest()[:8]
    
    @property
    def display_name(self) -> str:
        """Get display name for UI"""
        if self.message:
            return self.message[:50]
        return f"stash-{self.commit_short}"
    
    @property
    def stats_summary(self) -> str:
        """Get statistics summary"""
        return f"{self.files_changed} files, +{self.insertions}/-{self.deletions}"
    
    @property
    def age(self) -> str:
        """Get human-readable age"""
        delta = datetime.now() - self.created_at
        if delta.days == 0:
            hours = delta.seconds // 3600
            if hours == 0:
                minutes = delta.seconds // 60
                return f"{minutes}m ago"
            return f"{hours}h ago"
        elif delta.days < 7:
            return f"{delta.days}d ago"
        elif delta.days < 30:
            weeks = delta.days // 7
            return f"{weeks}w ago"
        else:
            months = delta.days // 30
            return f"{months}mo ago"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "stash_id": self.stash_id,
            "branch": self.branch,
            "message": self.message,
            "commit_hash": self.commit_hash,
            "commit_short": self.commit_short,
            "created_at": self.created_at.isoformat(),
            "stash_type": self.stash_type.value,
            "status": self.status.value,
            "tags": self.tags,
            "files_changed": self.files_changed,
            "insertions": self.insertions,
            "deletions": self.deletions,
            "repo_path": self.repo_path,
            "description": self.description,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StashEntry":
        """Create from dictionary"""
        return cls(
            stash_id=data["stash_id"],
            branch=data["branch"],
            message=data["message"],
            commit_hash=data["commit_hash"],
            commit_short=data["commit_short"],
            created_at=datetime.fromisoformat(data["created_at"]),
            stash_type=StashType(data.get("stash_type", "normal")),
            status=StashStatus(data.get("status", "active")),
            tags=data.get("tags", []),
            files_changed=data.get("files_changed", 0),
            insertions=data.get("insertions", 0),
            deletions=data.get("deletions", 0),
            repo_path=data.get("repo_path", ""),
            description=data.get("description", ""),
        )


@dataclass
class RepoInfo:
    """Repository information"""
    path: str
    name: str
    current_branch: str
    stash_count: int = 0
    is_git_repo: bool = True
    remote_url: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "path": self.path,
            "name": self.name,
            "current_branch": self.current_branch,
            "stash_count": self.stash_count,
            "is_git_repo": self.is_git_repo,
            "remote_url": self.remote_url,
        }


@dataclass
class SearchResult:
    """Search result container"""
    entries: List[StashEntry]
    query: str
    total_matches: int
    search_time_ms: float
    
    @property
    def has_results(self) -> bool:
        return len(self.entries) > 0


@dataclass
class StashDiff:
    """Stash diff information"""
    stash_id: str
    files: List[Dict[str, Any]]
    summary: str
    has_conflicts: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "stash_id": self.stash_id,
            "files": self.files,
            "summary": self.summary,
            "has_conflicts": self.has_conflicts,
        }


@dataclass
class ExportData:
    """Export data container"""
    version: str = "1.0"
    exported_at: datetime = field(default_factory=datetime.now)
    entries: List[Dict[str, Any]] = field(default_factory=list)
    tags: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps({
            "version": self.version,
            "exported_at": self.exported_at.isoformat(),
            "entries": self.entries,
            "tags": self.tags,
            "metadata": self.metadata,
        }, indent=2, ensure_ascii=False)
    
    @classmethod
    def from_json(cls, json_str: str) -> "ExportData":
        """Create from JSON string"""
        data = json.loads(json_str)
        return cls(
            version=data.get("version", "1.0"),
            exported_at=datetime.fromisoformat(data["exported_at"]),
            entries=data.get("entries", []),
            tags=data.get("tags", []),
            metadata=data.get("metadata", {}),
        )
