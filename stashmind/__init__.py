"""
StashMind - Lightweight Git Stash Intelligent Management Engine
轻量级Git Stash智能管理引擎

A powerful CLI tool for managing Git stashes with TUI dashboard,
smart search, tagging, diff preview, and multi-repo support.
"""

__version__ = "1.0.0"
__author__ = "StashMind Team"
__description__ = "Lightweight Git Stash Intelligent Management Engine"

from .core import StashManager
from .tui import StashMindTUI
from .models import StashEntry, StashTag

__all__ = [
    "StashManager",
    "StashMindTUI", 
    "StashEntry",
    "StashTag",
    "__version__",
]
