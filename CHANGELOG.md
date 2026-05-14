# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-05-14

### Added
- 🎉 Initial release of StashMind
- 📋 **Stash List & Visualization** - Beautiful TUI dashboard for viewing all stashes
- 🔍 **Smart Search** - Fuzzy search across messages, branches, and tags
- 🏷️ **Tag Management** - Organize stashes with custom tags and colors
- 📊 **Diff Preview** - View stash changes with detailed statistics
- 🌿 **Branch Tracking** - Track which branch each stash belongs to
- 💾 **Export/Import** - Export stashes to JSON for backup
- 📈 **Statistics** - Comprehensive stash analytics and insights
- 🔄 **Multi-Repo Support** - Manage stashes across multiple repositories
- ⌨️ **Rich CLI** - Full-featured command-line interface
- 🎨 **Colorful Output** - ANSI color support for beautiful terminal output
- 📝 **Description Support** - Add custom descriptions to stashes
- 🌐 **Cross-Platform** - Works on Linux, macOS, and Windows
- 📦 **Zero Dependencies** - Pure Python, no external packages required

### Features
- `stashmind` - Launch interactive TUI dashboard
- `stashmind list` - List all stashes with filters
- `stashmind show <id>` - Show detailed stash information
- `stashmind create <msg>` - Create new stash
- `stashmind apply <id>` - Apply stash
- `stashmind pop <id>` - Pop stash (apply and drop)
- `stashmind drop <id>` - Drop stash
- `stashmind search <query>` - Search stashes
- `stashmind tag <id> <tag>` - Add tag to stash
- `stashmind stats` - Show statistics
- `stashmind export` - Export stashes to JSON
- `stashmind branch <id> <name>` - Create branch from stash

### Technical
- Python 3.8+ support
- Type hints throughout
- Comprehensive test suite
- MIT License

---

## Future Plans

### [1.1.0] - Planned
- Web dashboard interface
- Stash templates
- Auto-cleanup old stashes
- Stash synchronization across machines
- Integration with popular Git hosting services

### [1.2.0] - Planned
- Plugin system
- Custom themes
- Keyboard shortcuts customization
- Stash merge functionality
