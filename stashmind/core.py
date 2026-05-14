"""
StashMind Core - Core functionality for Git stash management
"""

import os
import re
import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

from .models import (
    StashEntry, StashTag, RepoInfo, SearchResult, 
    StashDiff, ExportData, StashType, StashStatus
)


class GitError(Exception):
    """Git operation error"""
    pass


class StashManager:
    """
    Core manager for Git stash operations.
    Provides comprehensive stash management capabilities.
    """
    
    def __init__(self, repo_path: str = "."):
        """
        Initialize StashManager.
        
        Args:
            repo_path: Path to Git repository
        """
        self.repo_path = Path(repo_path).resolve()
        self._data_dir = self.repo_path / ".git" / "stashmind"
        self._tags_file = self._data_dir / "tags.json"
        self._metadata_file = self._data_dir / "metadata.json"
        self._ensure_data_dir()
    
    def _ensure_data_dir(self) -> None:
        """Ensure data directory exists"""
        self._data_dir.mkdir(parents=True, exist_ok=True)
    
    def _run_git(self, *args: str, check: bool = True) -> Tuple[bool, str]:
        """
        Run git command.
        
        Args:
            *args: Git command arguments
            check: Whether to check for errors
            
        Returns:
            Tuple of (success, output)
        """
        try:
            result = subprocess.run(
                ["git"] + list(args),
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if check and result.returncode != 0:
                return False, result.stderr.strip()
            return result.returncode == 0, result.stdout.strip()
        except subprocess.TimeoutExpired:
            return False, "Command timed out"
        except FileNotFoundError:
            return False, "Git not found"
        except Exception as e:
            return False, str(e)
    
    def is_git_repo(self) -> bool:
        """Check if current path is a Git repository"""
        success, _ = self._run_git("rev-parse", "--git-dir", check=False)
        return success
    
    def get_repo_info(self) -> RepoInfo:
        """Get repository information"""
        if not self.is_git_repo():
            return RepoInfo(
                path=str(self.repo_path),
                name=self.repo_path.name,
                current_branch="",
                is_git_repo=False,
            )
        
        # Get current branch
        success, branch = self._run_git("branch", "--show-current", check=False)
        if not success:
            branch = "HEAD"
        
        # Get remote URL
        success, remote_url = self._run_git("remote", "get-url", "origin", check=False)
        if not success:
            remote_url = ""
        
        # Get stash count
        stash_count = len(self.list_stashes())
        
        return RepoInfo(
            path=str(self.repo_path),
            name=self.repo_path.name,
            current_branch=branch,
            stash_count=stash_count,
            is_git_repo=True,
            remote_url=remote_url,
        )
    
    def list_stashes(self) -> List[StashEntry]:
        """
        List all stashes in the repository.
        
        Returns:
            List of StashEntry objects
        """
        success, output = self._run_git("stash", "list", check=False)
        if not success or not output:
            return []
        
        stashes = []
        for line in output.split("\n"):
            if not line.strip():
                continue
            
            # Parse stash line: stash@{0}: On branch: message
            match = re.match(
                r'(stash@\{\d+\}):\s+(?:On\s+(\S+):\s+)?(?:WIP on\s+(\S+):\s+)?(.+)',
                line.strip()
            )
            if match:
                stash_id = match.group(1)
                branch = match.group(2) or match.group(3) or "unknown"
                message = match.group(4) or ""
                
                # Get commit hash
                success, commit_hash = self._run_git(
                    "stash", "show", "-s", "--format=%H", stash_id, check=False
                )
                commit_short = commit_hash[:7] if success else "unknown"
                
                # Get stats
                stats = self._get_stash_stats(stash_id)
                
                # Get created time from reflog
                created_at = self._get_stash_time(stash_id)
                
                entry = StashEntry(
                    stash_id=stash_id,
                    branch=branch,
                    message=message,
                    commit_hash=commit_hash if success else "",
                    commit_short=commit_short,
                    created_at=created_at,
                    files_changed=stats.get("files", 0),
                    insertions=stats.get("insertions", 0),
                    deletions=stats.get("deletions", 0),
                    repo_path=str(self.repo_path),
                )
                
                # Load saved metadata
                self._load_entry_metadata(entry)
                stashes.append(entry)
        
        return stashes
    
    def _get_stash_stats(self, stash_id: str) -> Dict[str, int]:
        """Get stash statistics"""
        success, output = self._run_git(
            "stash", "show", "--stat", "--format=", stash_id, check=False
        )
        
        stats = {"files": 0, "insertions": 0, "deletions": 0}
        if not success or not output:
            return stats
        
        # Parse stats from last line
        lines = output.strip().split("\n")
        for line in lines:
            if "insertion" in line or "deletion" in line:
                ins_match = re.search(r'(\d+)\s+insertion', line)
                del_match = re.search(r'(\d+)\s+deletion', line)
                if ins_match:
                    stats["insertions"] = int(ins_match.group(1))
                if del_match:
                    stats["deletions"] = int(del_match.group(1))
        
        # Count files
        stats["files"] = len([l for l in lines if l.strip() and "|" in l])
        
        return stats
    
    def _get_stash_time(self, stash_id: str) -> datetime:
        """Get stash creation time from reflog"""
        # Extract index from stash@{n}
        match = re.search(r'stag@\{(\d+)\}', stash_id)
        if not match:
            return datetime.now()
        
        index = match.group(1)
        success, output = self._run_git(
            "reflog", "show", "--format=%gd %gs", f"refs/stash@{{{index}}}", 
            check=False
        )
        
        if success and output:
            # Try to parse timestamp
            try:
                success, timestamp = self._run_git(
                    "log", "-1", "--format=%ct", f"refs/stash@{{{index}}}",
                    check=False
                )
                if success and timestamp:
                    return datetime.fromtimestamp(int(timestamp))
            except (ValueError, OSError):
                pass
        
        return datetime.now()
    
    def _load_entry_metadata(self, entry: StashEntry) -> None:
        """Load saved metadata for entry"""
        if not self._metadata_file.exists():
            return
        
        try:
            with open(self._metadata_file, "r", encoding="utf-8") as f:
                metadata = json.load(f)
            
            key = entry.commit_hash or entry.stash_id
            if key in metadata:
                data = metadata[key]
                entry.tags = data.get("tags", [])
                entry.description = data.get("description", "")
                if data.get("status"):
                    entry.status = StashStatus(data["status"])
        except (json.JSONDecodeError, IOError):
            pass
    
    def _save_entry_metadata(self, entry: StashEntry) -> None:
        """Save metadata for entry"""
        metadata = {}
        if self._metadata_file.exists():
            try:
                with open(self._metadata_file, "r", encoding="utf-8") as f:
                    metadata = json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        
        key = entry.commit_hash or entry.stash_id
        metadata[key] = {
            "tags": entry.tags,
            "description": entry.description,
            "status": entry.status.value,
        }
        
        with open(self._metadata_file, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    def create_stash(
        self,
        message: str = "",
        include_untracked: bool = False,
        include_index: bool = False,
    ) -> Tuple[bool, str]:
        """
        Create a new stash.
        
        Args:
            message: Stash message
            include_untracked: Include untracked files
            include_index: Include staged changes
            
        Returns:
            Tuple of (success, message)
        """
        args = ["stash", "push"]
        
        if message:
            args.extend(["-m", message])
        
        if include_untracked:
            args.append("--include-untracked")
        
        if include_index:
            args.append("--index")
        
        success, output = self._run_git(*args, check=False)
        return success, output
    
    def apply_stash(
        self,
        stash_id: str,
        drop: bool = False,
        index: bool = False,
    ) -> Tuple[bool, str]:
        """
        Apply a stash.
        
        Args:
            stash_id: Stash identifier (e.g., stash@{0})
            drop: Drop stash after applying
            index: Try to recreate index
            
        Returns:
            Tuple of (success, message)
        """
        args = ["stash", "apply" if not drop else "pop"]
        
        if index:
            args.append("--index")
        
        args.append(stash_id)
        
        success, output = self._run_git(*args, check=False)
        
        if success:
            # Update metadata
            for entry in self.list_stashes():
                if entry.stash_id == stash_id:
                    entry.status = StashStatus.APPLIED
                    self._save_entry_metadata(entry)
                    break
        
        return success, output
    
    def drop_stash(self, stash_id: str) -> Tuple[bool, str]:
        """
        Drop a stash.
        
        Args:
            stash_id: Stash identifier
            
        Returns:
            Tuple of (success, message)
        """
        success, output = self._run_git("stash", "drop", stash_id, check=False)
        return success, output
    
    def clear_stashes(self) -> Tuple[bool, str]:
        """
        Clear all stashes.
        
        Returns:
            Tuple of (success, message)
        """
        success, output = self._run_git("stash", "clear", check=False)
        return success, output
    
    def show_stash(self, stash_id: str, stat_only: bool = False) -> Tuple[bool, str]:
        """
        Show stash contents.
        
        Args:
            stash_id: Stash identifier
            stat_only: Show only statistics
            
        Returns:
            Tuple of (success, diff output)
        """
        args = ["stash", "show"]
        if stat_only:
            args.append("--stat")
        else:
            args.append("-p")
        args.append(stash_id)
        
        success, output = self._run_git(*args, check=False)
        return success, output
    
    def get_stash_diff(self, stash_id: str) -> Optional[StashDiff]:
        """
        Get detailed diff for a stash.
        
        Args:
            stash_id: Stash identifier
            
        Returns:
            StashDiff object or None
        """
        success, stat_output = self._run_git(
            "stash", "show", "--stat", stash_id, check=False
        )
        
        if not success:
            return None
        
        success, name_status = self._run_git(
            "stash", "show", "--name-status", stash_id, check=False
        )
        
        files = []
        if success and name_status:
            for line in name_status.strip().split("\n"):
                if line.strip():
                    parts = line.split("\t", 1)
                    if len(parts) == 2:
                        status, filepath = parts
                        files.append({
                            "status": status,
                            "path": filepath,
                        })
        
        # Check for conflicts
        has_conflicts = "CONFLICT" in stat_output
        
        return StashDiff(
            stash_id=stash_id,
            files=files,
            summary=stat_output,
            has_conflicts=has_conflicts,
        )
    
    def branch_from_stash(
        self,
        stash_id: str,
        branch_name: str,
    ) -> Tuple[bool, str]:
        """
        Create a branch from a stash.
        
        Args:
            stash_id: Stash identifier
            branch_name: New branch name
            
        Returns:
            Tuple of (success, message)
        """
        success, output = self._run_git(
            "stash", "branch", branch_name, stash_id, check=False
        )
        return success, output
    
    def search_stashes(
        self,
        query: str,
        fields: Optional[List[str]] = None,
    ) -> SearchResult:
        """
        Search stashes by query.
        
        Args:
            query: Search query
            fields: Fields to search in (message, branch, files)
            
        Returns:
            SearchResult object
        """
        import time
        start_time = time.time()
        
        if fields is None:
            fields = ["message", "branch"]
        
        query_lower = query.lower()
        matches = []
        
        for entry in self.list_stashes():
            match_score = 0
            
            if "message" in fields and query_lower in entry.message.lower():
                match_score += 10
            
            if "branch" in fields and query_lower in entry.branch.lower():
                match_score += 5
            
            if "description" in fields and query_lower in entry.description.lower():
                match_score += 3
            
            if "tags" in fields:
                for tag in entry.tags:
                    if query_lower in tag.lower():
                        match_score += 2
            
            if match_score > 0:
                matches.append((match_score, entry))
        
        # Sort by score
        matches.sort(key=lambda x: x[0], reverse=True)
        
        search_time = (time.time() - start_time) * 1000
        
        return SearchResult(
            entries=[m[1] for m in matches],
            query=query,
            total_matches=len(matches),
            search_time_ms=search_time,
        )
    
    def filter_stashes(
        self,
        branch: Optional[str] = None,
        tags: Optional[List[str]] = None,
        status: Optional[StashStatus] = None,
        days: Optional[int] = None,
    ) -> List[StashEntry]:
        """
        Filter stashes by criteria.
        
        Args:
            branch: Filter by branch name
            tags: Filter by tags (any match)
            status: Filter by status
            days: Filter by age (within N days)
            
        Returns:
            List of matching StashEntry objects
        """
        from datetime import timedelta
        
        results = []
        now = datetime.now()
        
        for entry in self.list_stashes():
            # Branch filter
            if branch and branch.lower() not in entry.branch.lower():
                continue
            
            # Tags filter
            if tags:
                if not any(t in entry.tags for t in tags):
                    continue
            
            # Status filter
            if status and entry.status != status:
                continue
            
            # Age filter
            if days:
                age_limit = now - timedelta(days=days)
                if entry.created_at < age_limit:
                    continue
            
            results.append(entry)
        
        return results
    
    def add_tag(self, stash_id: str, tag: str) -> bool:
        """Add tag to stash"""
        for entry in self.list_stashes():
            if entry.stash_id == stash_id:
                if tag not in entry.tags:
                    entry.tags.append(tag)
                    self._save_entry_metadata(entry)
                return True
        return False
    
    def remove_tag(self, stash_id: str, tag: str) -> bool:
        """Remove tag from stash"""
        for entry in self.list_stashes():
            if entry.stash_id == stash_id:
                if tag in entry.tags:
                    entry.tags.remove(tag)
                    self._save_entry_metadata(entry)
                return True
        return False
    
    def set_description(self, stash_id: str, description: str) -> bool:
        """Set description for stash"""
        for entry in self.list_stashes():
            if entry.stash_id == stash_id:
                entry.description = description
                self._save_entry_metadata(entry)
                return True
        return False
    
    def get_tags(self) -> List[StashTag]:
        """Get all tags"""
        if not self._tags_file.exists():
            return []
        
        try:
            with open(self._tags_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [StashTag.from_dict(t) for t in data]
        except (json.JSONDecodeError, IOError):
            return []
    
    def create_tag(self, tag: StashTag) -> bool:
        """Create a new tag"""
        tags = self.get_tags()
        
        # Check if exists
        if any(t.name == tag.name for t in tags):
            return False
        
        tags.append(tag)
        
        with open(self._tags_file, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in tags], f, indent=2, ensure_ascii=False)
        
        return True
    
    def delete_tag(self, tag_name: str) -> bool:
        """Delete a tag"""
        tags = self.get_tags()
        new_tags = [t for t in tags if t.name != tag_name]
        
        if len(new_tags) == len(tags):
            return False
        
        with open(self._tags_file, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in new_tags], f, indent=2, ensure_ascii=False)
        
        # Remove from all entries
        for entry in self.list_stashes():
            if tag_name in entry.tags:
                entry.tags.remove(tag_name)
                self._save_entry_metadata(entry)
        
        return True
    
    def export_stashes(
        self,
        stash_ids: Optional[List[str]] = None,
        include_tags: bool = True,
    ) -> ExportData:
        """
        Export stashes to JSON.
        
        Args:
            stash_ids: Specific stash IDs to export (None = all)
            include_tags: Include tag definitions
            
        Returns:
            ExportData object
        """
        stashes = self.list_stashes()
        
        if stash_ids:
            stashes = [s for s in stashes if s.stash_id in stash_ids]
        
        return ExportData(
            entries=[s.to_dict() for s in stashes],
            tags=[t.to_dict() for t in self.get_tags()] if include_tags else [],
            metadata={
                "repo_path": str(self.repo_path),
                "repo_name": self.repo_path.name,
            },
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get stash statistics"""
        stashes = self.list_stashes()
        
        if not stashes:
            return {
                "total": 0,
                "by_branch": {},
                "by_status": {},
                "by_tag": {},
                "total_files": 0,
                "total_insertions": 0,
                "total_deletions": 0,
                "oldest": None,
                "newest": None,
            }
        
        by_branch: Dict[str, int] = {}
        by_status: Dict[str, int] = {}
        by_tag: Dict[str, int] = {}
        total_files = 0
        total_insertions = 0
        total_deletions = 0
        
        for entry in stashes:
            # By branch
            by_branch[entry.branch] = by_branch.get(entry.branch, 0) + 1
            
            # By status
            status_key = entry.status.value
            by_status[status_key] = by_status.get(status_key, 0) + 1
            
            # By tag
            for tag in entry.tags:
                by_tag[tag] = by_tag.get(tag, 0) + 1
            
            # Stats
            total_files += entry.files_changed
            total_insertions += entry.insertions
            total_deletions += entry.deletions
        
        # Sort by count
        by_branch = dict(sorted(by_branch.items(), key=lambda x: x[1], reverse=True))
        by_status = dict(sorted(by_status.items(), key=lambda x: x[1], reverse=True))
        by_tag = dict(sorted(by_tag.items(), key=lambda x: x[1], reverse=True))
        
        # Get oldest and newest
        sorted_stashes = sorted(stashes, key=lambda x: x.created_at)
        
        return {
            "total": len(stashes),
            "by_branch": by_branch,
            "by_status": by_status,
            "by_tag": by_tag,
            "total_files": total_files,
            "total_insertions": total_insertions,
            "total_deletions": total_deletions,
            "oldest": sorted_stashes[0].created_at.isoformat() if sorted_stashes else None,
            "newest": sorted_stashes[-1].created_at.isoformat() if sorted_stashes else None,
        }


class MultiRepoManager:
    """Manager for multiple repositories"""
    
    def __init__(self, repo_paths: Optional[List[str]] = None):
        """
        Initialize MultiRepoManager.
        
        Args:
            repo_paths: List of repository paths
        """
        self.managers: Dict[str, StashManager] = {}
        
        if repo_paths:
            for path in repo_paths:
                self.add_repo(path)
    
    def add_repo(self, path: str) -> bool:
        """Add a repository"""
        manager = StashManager(path)
        if manager.is_git_repo():
            self.managers[str(manager.repo_path)] = manager
            return True
        return False
    
    def remove_repo(self, path: str) -> bool:
        """Remove a repository"""
        path = str(Path(path).resolve())
        if path in self.managers:
            del self.managers[path]
            return True
        return False
    
    def list_all_stashes(self) -> Dict[str, List[StashEntry]]:
        """List stashes from all repositories"""
        result = {}
        
        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {
                executor.submit(m.list_stashes): path
                for path, m in self.managers.items()
            }
            
            for future in as_completed(futures):
                path = futures[future]
                try:
                    result[path] = future.result()
                except Exception:
                    result[path] = []
        
        return result
    
    def get_all_repo_info(self) -> List[RepoInfo]:
        """Get info for all repositories"""
        return [m.get_repo_info() for m in self.managers.values()]
    
    def search_all(self, query: str) -> Dict[str, SearchResult]:
        """Search across all repositories"""
        result = {}
        
        for path, manager in self.managers.items():
            result[path] = manager.search_stashes(query)
        
        return result
    
    def get_total_stash_count(self) -> int:
        """Get total stash count across all repos"""
        return sum(len(m.list_stashes()) for m in self.managers.values())
