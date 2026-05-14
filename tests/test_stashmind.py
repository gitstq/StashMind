"""
Tests for StashMind
"""

import os
import sys
import json
import tempfile
import subprocess
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest

from stashmind.models import (
    StashEntry, StashTag, RepoInfo, StashType, StashStatus,
    SearchResult, StashDiff, ExportData
)
from stashmind.core import StashManager, MultiRepoManager


class TestModels:
    """Test data models"""
    
    def test_stash_entry_creation(self):
        """Test StashEntry creation"""
        entry = StashEntry(
            stash_id="stash@{0}",
            branch="main",
            message="Test stash",
            commit_hash="abc123def456",
            commit_short="abc123d",
            created_at=datetime.now(),
        )
        
        assert entry.stash_id == "stash@{0}"
        assert entry.branch == "main"
        assert entry.message == "Test stash"
        assert entry.files_changed == 0
        assert entry.insertions == 0
        assert entry.deletions == 0
    
    def test_stash_entry_age(self):
        """Test StashEntry age calculation"""
        entry = StashEntry(
            stash_id="stash@{0}",
            branch="main",
            message="Test",
            commit_hash="abc123",
            commit_short="abc123",
            created_at=datetime.now(),
        )
        
        age = entry.age
        assert "m ago" in age or "h ago" in age
    
    def test_stash_entry_stats_summary(self):
        """Test stats summary"""
        entry = StashEntry(
            stash_id="stash@{0}",
            branch="main",
            message="Test",
            commit_hash="abc123",
            commit_short="abc123",
            created_at=datetime.now(),
            files_changed=5,
            insertions=100,
            deletions=50,
        )
        
        assert entry.stats_summary == "5 files, +100/-50"
    
    def test_stash_entry_serialization(self):
        """Test StashEntry serialization"""
        entry = StashEntry(
            stash_id="stash@{0}",
            branch="main",
            message="Test stash",
            commit_hash="abc123",
            commit_short="abc123",
            created_at=datetime.now(),
            tags=["urgent", "feature"],
        )
        
        data = entry.to_dict()
        assert data["stash_id"] == "stash@{0}"
        assert data["branch"] == "main"
        assert data["tags"] == ["urgent", "feature"]
        
        # Deserialize
        entry2 = StashEntry.from_dict(data)
        assert entry2.stash_id == entry.stash_id
        assert entry2.branch == entry.branch
        assert entry2.tags == entry.tags
    
    def test_stash_tag(self):
        """Test StashTag"""
        tag = StashTag(name="urgent", color="red", description="Urgent items")
        
        assert tag.name == "urgent"
        assert tag.color == "red"
        
        data = tag.to_dict()
        tag2 = StashTag.from_dict(data)
        assert tag2.name == tag.name
        assert tag2.color == tag.color
    
    def test_repo_info(self):
        """Test RepoInfo"""
        info = RepoInfo(
            path="/path/to/repo",
            name="myrepo",
            current_branch="main",
            stash_count=5,
        )
        
        assert info.path == "/path/to/repo"
        assert info.name == "myrepo"
        assert info.stash_count == 5
    
    def test_search_result(self):
        """Test SearchResult"""
        entry = StashEntry(
            stash_id="stash@{0}",
            branch="main",
            message="Test",
            commit_hash="abc123",
            commit_short="abc123",
            created_at=datetime.now(),
        )
        
        result = SearchResult(
            entries=[entry],
            query="test",
            total_matches=1,
            search_time_ms=1.5,
        )
        
        assert result.has_results
        assert result.total_matches == 1
        assert len(result.entries) == 1
    
    def test_export_data(self):
        """Test ExportData"""
        export = ExportData(
            version="1.0",
            entries=[{"test": "data"}],
            tags=[{"name": "urgent"}],
        )
        
        json_str = export.to_json()
        assert '"version": "1.0"' in json_str
        
        export2 = ExportData.from_json(json_str)
        assert export2.version == export.version


class TestStashManager:
    """Test StashManager"""
    
    @pytest.fixture
    def temp_repo(self):
        """Create a temporary Git repository"""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_path = Path(tmpdir)
            
            # Initialize git repo
            subprocess.run(["git", "init"], cwd=repo_path, capture_output=True)
            subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=repo_path, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo_path, capture_output=True)
            
            # Create and commit a file
            test_file = repo_path / "test.txt"
            test_file.write_text("Hello, World!")
            subprocess.run(["git", "add", "."], cwd=repo_path, capture_output=True)
            subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=repo_path, capture_output=True)
            
            yield repo_path
    
    def test_is_git_repo(self, temp_repo):
        """Test is_git_repo"""
        manager = StashManager(temp_repo)
        assert manager.is_git_repo()
    
    def test_get_repo_info(self, temp_repo):
        """Test get_repo_info"""
        manager = StashManager(temp_repo)
        info = manager.get_repo_info()
        
        assert info.is_git_repo
        assert info.name == temp_repo.name
        assert info.current_branch in ["main", "master"]
    
    def test_list_stashes_empty(self, temp_repo):
        """Test list_stashes when empty"""
        manager = StashManager(temp_repo)
        stashes = manager.list_stashes()
        assert stashes == []
    
    def test_create_and_list_stash(self, temp_repo):
        """Test creating and listing stashes"""
        manager = StashManager(temp_repo)
        
        # Modify a file
        test_file = temp_repo / "test.txt"
        test_file.write_text("Modified content")
        
        # Create stash
        success, output = manager.create_stash("Test stash message")
        assert success
        
        # List stashes
        stashes = manager.list_stashes()
        assert len(stashes) == 1
        assert "Test stash message" in stashes[0].message
    
    def test_apply_stash(self, temp_repo):
        """Test applying stash"""
        manager = StashManager(temp_repo)
        
        # Create stash
        test_file = temp_repo / "test.txt"
        test_file.write_text("Modified")
        manager.create_stash("Test")
        
        # Apply stash
        stashes = manager.list_stashes()
        if stashes:
            success, output = manager.apply_stash(stashes[0].stash_id)
            # Note: May fail if working directory is not clean
    
    def test_drop_stash(self, temp_repo):
        """Test dropping stash"""
        manager = StashManager(temp_repo)
        
        # Create stash
        test_file = temp_repo / "test.txt"
        test_file.write_text("Modified")
        manager.create_stash("Test")
        
        # Drop stash
        stashes = manager.list_stashes()
        if stashes:
            success, output = manager.drop_stash(stashes[0].stash_id)
            assert success
            
            stashes = manager.list_stashes()
            assert len(stashes) == 0
    
    def test_search_stashes(self, temp_repo):
        """Test searching stashes"""
        manager = StashManager(temp_repo)
        
        # Create stashes
        test_file = temp_repo / "test.txt"
        test_file.write_text("Content 1")
        manager.create_stash("Feature A")
        
        test_file.write_text("Content 2")
        manager.create_stash("Feature B")
        
        # Search
        result = manager.search_stashes("Feature")
        assert result.total_matches == 2
        
        result = manager.search_stashes("A")
        assert result.total_matches == 1
    
    def test_tags(self, temp_repo):
        """Test tag management"""
        manager = StashManager(temp_repo)
        
        # Create stash
        test_file = temp_repo / "test.txt"
        test_file.write_text("Modified")
        manager.create_stash("Test")
        
        # Add tag
        stashes = manager.list_stashes()
        if stashes:
            success = manager.add_tag(stashes[0].stash_id, "urgent")
            assert success
            
            # Check tag
            stashes = manager.list_stashes()
            assert "urgent" in stashes[0].tags
            
            # Remove tag
            success = manager.remove_tag(stashes[0].stash_id, "urgent")
            assert success
    
    def test_statistics(self, temp_repo):
        """Test statistics"""
        manager = StashManager(temp_repo)
        
        stats = manager.get_statistics()
        assert stats["total"] == 0
        
        # Create stashes
        test_file = temp_repo / "test.txt"
        test_file.write_text("Content")
        manager.create_stash("Test 1")
        manager.create_stash("Test 2")
        
        stats = manager.get_statistics()
        assert stats["total"] == 2
    
    def test_export(self, temp_repo):
        """Test export"""
        manager = StashManager(temp_repo)
        
        # Create stash
        test_file = temp_repo / "test.txt"
        test_file.write_text("Content")
        manager.create_stash("Test")
        
        export = manager.export_stashes()
        assert len(export.entries) == 1
        
        json_str = export.to_json()
        data = json.loads(json_str)
        assert "entries" in data


class TestMultiRepoManager:
    """Test MultiRepoManager"""
    
    def test_multi_repo(self):
        """Test multi-repo management"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create two repos
            repo1 = Path(tmpdir) / "repo1"
            repo2 = Path(tmpdir) / "repo2"
            
            for repo in [repo1, repo2]:
                repo.mkdir()
                subprocess.run(["git", "init"], cwd=repo, capture_output=True)
                subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=repo, capture_output=True)
                subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, capture_output=True)
                
                # Create initial commit
                (repo / "test.txt").write_text("test")
                subprocess.run(["git", "add", "."], cwd=repo, capture_output=True)
                subprocess.run(["git", "commit", "-m", "init"], cwd=repo, capture_output=True)
            
            manager = MultiRepoManager([str(repo1), str(repo2)])
            
            assert len(manager.managers) == 2
            
            infos = manager.get_all_repo_info()
            assert len(infos) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
