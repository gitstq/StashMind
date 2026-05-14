#!/usr/bin/env python3
"""
StashMind CLI - Command Line Interface
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from .core import StashManager, MultiRepoManager
from .models import StashTag, StashStatus
from .tui import StashMindTUI, Style
from . import __version__


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="stashmind",
        description="🗂️ StashMind - Lightweight Git Stash Intelligent Management Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  stashmind                    Launch interactive TUI dashboard
  stashmind list               List all stashes
  stashmind show 0             Show details of stash@{0}
  stashmind create "WIP"       Create new stash with message
  stashmind apply 0            Apply stash@{0}
  stashmind pop 0              Pop stash@{0}
  stashmind drop 0             Drop stash@{0}
  stashmind search "feature"   Search stashes by keyword
  stashmind tag 0 urgent       Add tag to stash@{0}
  stashmind stats              Show stash statistics
  stashmind export -o backup   Export stashes to JSON

For more information, visit: https://github.com/gitstq/StashMind
        """,
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    
    parser.add_argument(
        "-C", "--repo",
        default=".",
        help="Path to Git repository (default: current directory)",
    )
    
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output in JSON format",
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # List command
    list_parser = subparsers.add_parser("list", aliases=["ls"], help="List all stashes")
    list_parser.add_argument("-b", "--branch", help="Filter by branch")
    list_parser.add_argument("-t", "--tag", help="Filter by tag")
    list_parser.add_argument("-d", "--days", type=int, help="Filter by age (within N days)")
    
    # Show command
    show_parser = subparsers.add_parser("show", help="Show stash details")
    show_parser.add_argument("index", type=int, help="Stash index")
    show_parser.add_argument("-p", "--patch", action="store_true", help="Show patch/diff")
    
    # Create command
    create_parser = subparsers.add_parser("create", help="Create new stash")
    create_parser.add_argument("message", nargs="?", default="", help="Stash message")
    create_parser.add_argument("-u", "--untracked", action="store_true", help="Include untracked files")
    create_parser.add_argument("-i", "--index", action="store_true", help="Include staged changes")
    
    # Apply command
    apply_parser = subparsers.add_parser("apply", help="Apply stash")
    apply_parser.add_argument("index", type=int, help="Stash index")
    apply_parser.add_argument("-i", "--index-staged", action="store_true", help="Try to recreate index")
    
    # Pop command
    pop_parser = subparsers.add_parser("pop", help="Apply and drop stash")
    pop_parser.add_argument("index", type=int, help="Stash index")
    
    # Drop command
    drop_parser = subparsers.add_parser("drop", help="Drop stash")
    drop_parser.add_argument("index", type=int, help="Stash index")
    
    # Clear command
    subparsers.add_parser("clear", help="Clear all stashes")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search stashes")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("-f", "--field", action="append", help="Fields to search (message, branch, tags)")
    
    # Tag command
    tag_parser = subparsers.add_parser("tag", help="Manage stash tags")
    tag_parser.add_argument("index", type=int, help="Stash index")
    tag_parser.add_argument("tag", help="Tag name")
    tag_parser.add_argument("-r", "--remove", action="store_true", help="Remove tag")
    
    # Untag command
    untag_parser = subparsers.add_parser("untag", help="Remove tag from stash")
    untag_parser.add_argument("index", type=int, help="Stash index")
    untag_parser.add_argument("tag", help="Tag name")
    
    # Describe command
    describe_parser = subparsers.add_parser("describe", help="Set stash description")
    describe_parser.add_argument("index", type=int, help="Stash index")
    describe_parser.add_argument("description", help="Description text")
    
    # Branch command
    branch_parser = subparsers.add_parser("branch", help="Create branch from stash")
    branch_parser.add_argument("index", type=int, help="Stash index")
    branch_parser.add_argument("name", help="Branch name")
    
    # Stats command
    subparsers.add_parser("stats", help="Show stash statistics")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export stashes")
    export_parser.add_argument("-o", "--output", help="Output file (default: stdout)")
    export_parser.add_argument("-i", "--index", type=int, action="append", help="Specific stash indices to export")
    
    # Tags command
    tags_parser = subparsers.add_parser("tags", help="Manage tags")
    tags_parser.add_argument("-c", "--create", metavar="NAME", help="Create new tag")
    tags_parser.add_argument("-d", "--delete", metavar="NAME", help="Delete tag")
    tags_parser.add_argument("--color", help="Tag color")
    tags_parser.add_argument("--desc", help="Tag description")
    
    return parser


def cmd_list(manager: StashManager, args) -> None:
    """List stashes"""
    stashes = manager.list_stashes()
    
    # Apply filters
    if args.branch:
        stashes = [s for s in stashes if args.branch.lower() in s.branch.lower()]
    
    if args.tag:
        stashes = [s for s in stashes if args.tag in s.tags]
    
    if args.days:
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=args.days)
        stashes = [s for s in stashes if s.created_at >= cutoff]
    
    if args.json:
        data = [s.to_dict() for s in stashes]
        print(json.dumps(data, indent=2, default=str))
    else:
        if not stashes:
            print("No stashes found")
            return
        
        print(f"\n📦 Found {len(stashes)} stash(es):\n")
        print(f"{'#':<4} {'ID':<12} {'Branch':<15} {'Message':<35} {'Age':<10}")
        print("─" * 80)
        
        for i, stash in enumerate(stashes):
            idx = stash.stash_id.split("{")[-1].rstrip("}")
            print(f"{i:<4} {idx:<12} {stash.branch[:15]:<15} {stash.message[:35]:<35} {stash.age:<10}")
            
            if stash.tags:
                tags_str = " ".join(f"[{t}]" for t in stash.tags)
                print(f"     Tags: {tags_str}")


def cmd_show(manager: StashManager, args) -> None:
    """Show stash details"""
    stash_id = f"stash@{{{args.index}}}"
    stashes = manager.list_stashes()
    
    stash = None
    for s in stashes:
        if s.stash_id == stash_id:
            stash = s
            break
    
    if not stash:
        print(f"Error: Stash {stash_id} not found", file=sys.stderr)
        sys.exit(1)
    
    if args.json:
        print(json.dumps(stash.to_dict(), indent=2, default=str))
        return
    
    print(f"\n📦 Stash: {stash.stash_id}")
    print(f"   Branch: {stash.branch}")
    print(f"   Message: {stash.message}")
    print(f"   Commit: {stash.commit_short}")
    print(f"   Created: {stash.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Age: {stash.age}")
    print(f"   Files: {stash.files_changed}, +{stash.insertions}/-{stash.deletions}")
    
    if stash.tags:
        print(f"   Tags: {', '.join(stash.tags)}")
    
    if stash.description:
        print(f"   Description: {stash.description}")
    
    # Show diff
    if args.patch:
        print("\n" + "─" * 80)
        success, diff = manager.show_stash(stash_id, stat_only=False)
        if success:
            print(diff)
    else:
        print("\n" + "─" * 80)
        success, stat = manager.show_stash(stash_id, stat_only=True)
        if success:
            print(stat)


def cmd_create(manager: StashManager, args) -> None:
    """Create new stash"""
    message = args.message or f"Stash from StashMind {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    
    success, output = manager.create_stash(
        message=message,
        include_untracked=args.untracked,
        include_index=args.index,
    )
    
    if success:
        print(f"✓ Created stash: {message}")
    else:
        print(f"✗ Failed to create stash: {output}", file=sys.stderr)
        sys.exit(1)


def cmd_apply(manager: StashManager, args, drop: bool = False) -> None:
    """Apply or pop stash"""
    stash_id = f"stash@{{{args.index}}}"
    
    success, output = manager.apply_stash(
        stash_id,
        drop=drop,
        index=getattr(args, 'index_staged', False),
    )
    
    action = "Popped" if drop else "Applied"
    
    if success:
        print(f"✓ {action} {stash_id}")
    else:
        print(f"✗ Failed to {action.lower()} stash: {output}", file=sys.stderr)
        sys.exit(1)


def cmd_drop(manager: StashManager, args) -> None:
    """Drop stash"""
    stash_id = f"stash@{{{args.index}}}"
    
    success, output = manager.drop_stash(stash_id)
    
    if success:
        print(f"✓ Dropped {stash_id}")
    else:
        print(f"✗ Failed to drop stash: {output}", file=sys.stderr)
        sys.exit(1)


def cmd_clear(manager: StashManager, args) -> None:
    """Clear all stashes"""
    stashes = manager.list_stashes()
    
    if not stashes:
        print("No stashes to clear")
        return
    
    confirm = input(f"⚠️  Clear all {len(stashes)} stash(es)? [y/N]: ")
    
    if confirm.lower() == "y":
        success, output = manager.clear_stashes()
        if success:
            print("✓ Cleared all stashes")
        else:
            print(f"✗ Failed to clear: {output}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Cancelled")


def cmd_search(manager: StashManager, args) -> None:
    """Search stashes"""
    fields = args.field if args.field else ["message", "branch", "tags"]
    
    result = manager.search_stashes(args.query, fields)
    
    if args.json:
        data = {
            "query": result.query,
            "total_matches": result.total_matches,
            "search_time_ms": result.search_time_ms,
            "entries": [s.to_dict() for s in result.entries],
        }
        print(json.dumps(data, indent=2, default=str))
        return
    
    if not result.has_results:
        print(f"No matches found for '{args.query}'")
        return
    
    print(f"\n🔍 Found {result.total_matches} match(es) for '{args.query}' ({result.search_time_ms:.1f}ms):\n")
    
    for i, stash in enumerate(result.entries):
        print(f"  {i}. [{stash.stash_id}] {stash.message[:50]}")
        print(f"     Branch: {stash.branch} | Age: {stash.age}")


def cmd_tag(manager: StashManager, args) -> None:
    """Add or remove tag"""
    stash_id = f"stash@{{{args.index}}}"
    
    if args.remove:
        success = manager.remove_tag(stash_id, args.tag)
        action = "Removed"
    else:
        success = manager.add_tag(stash_id, args.tag)
        action = "Added"
    
    if success:
        print(f"✓ {action} tag '{args.tag}' {('from' if args.remove else 'to')} {stash_id}")
    else:
        print(f"✗ Failed to modify tag", file=sys.stderr)
        sys.exit(1)


def cmd_untag(manager: StashManager, args) -> None:
    """Remove tag from stash"""
    stash_id = f"stash@{{{args.index}}}"
    
    success = manager.remove_tag(stash_id, args.tag)
    
    if success:
        print(f"✓ Removed tag '{args.tag}' from {stash_id}")
    else:
        print(f"✗ Failed to remove tag", file=sys.stderr)
        sys.exit(1)


def cmd_describe(manager: StashManager, args) -> None:
    """Set stash description"""
    stash_id = f"stash@{{{args.index}}}"
    
    success = manager.set_description(stash_id, args.description)
    
    if success:
        print(f"✓ Set description for {stash_id}")
    else:
        print(f"✗ Failed to set description", file=sys.stderr)
        sys.exit(1)


def cmd_branch(manager: StashManager, args) -> None:
    """Create branch from stash"""
    stash_id = f"stash@{{{args.index}}}"
    
    success, output = manager.branch_from_stash(stash_id, args.name)
    
    if success:
        print(f"✓ Created branch '{args.name}' from {stash_id}")
    else:
        print(f"✗ Failed to create branch: {output}", file=sys.stderr)
        sys.exit(1)


def cmd_stats(manager: StashManager, args) -> None:
    """Show statistics"""
    stats = manager.get_statistics()
    
    if args.json:
        print(json.dumps(stats, indent=2, default=str))
        return
    
    print("\n📊 Stash Statistics\n")
    print(f"  Total Stashes:     {stats['total']}")
    print(f"  Total Files:       {stats['total_files']}")
    print(f"  Total Insertions:  +{stats['total_insertions']}")
    print(f"  Total Deletions:   -{stats['total_deletions']}")
    
    if stats['by_branch']:
        print("\n  By Branch:")
        for branch, count in list(stats['by_branch'].items())[:5]:
            bar = "█" * min(count, 20)
            print(f"    {branch[:15]:<15} {bar} {count}")
    
    if stats['by_tag']:
        print("\n  By Tag:")
        for tag, count in list(stats['by_tag'].items())[:5]:
            print(f"    [{tag}]: {count}")
    
    if stats['oldest']:
        print(f"\n  Oldest: {stats['oldest']}")
    if stats['newest']:
        print(f"  Newest: {stats['newest']}")


def cmd_export(manager: StashManager, args) -> None:
    """Export stashes"""
    stash_ids = None
    if args.index:
        stash_ids = [f"stash@{{{i}}}" for i in args.index]
    
    export_data = manager.export_stashes(stash_ids)
    json_output = export_data.to_json()
    
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(json_output)
        print(f"✓ Exported to {args.output}")
    else:
        print(json_output)


def cmd_tags(manager: StashManager, args) -> None:
    """Manage tags"""
    if args.create:
        tag = StashTag(
            name=args.create,
            color=args.color or "blue",
            description=args.desc or "",
        )
        
        if manager.create_tag(tag):
            print(f"✓ Created tag '{args.create}'")
        else:
            print(f"✗ Tag '{args.create}' already exists", file=sys.stderr)
            sys.exit(1)
    
    elif args.delete:
        if manager.delete_tag(args.delete):
            print(f"✓ Deleted tag '{args.delete}'")
        else:
            print(f"✗ Tag '{args.delete}' not found", file=sys.stderr)
            sys.exit(1)
    
    else:
        # List tags
        tags = manager.get_tags()
        
        if args.json:
            print(json.dumps([t.to_dict() for t in tags], indent=2))
            return
        
        if not tags:
            print("No tags defined")
            return
        
        print("\n🏷️  Tags:\n")
        for tag in tags:
            print(f"  [{tag.name}] - {tag.description or '(no description)'}")


def main() -> None:
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Disable colors if requested
    if args.no_color:
        import os
        os.environ["NO_COLOR"] = "1"
    
    # Initialize manager
    manager = StashManager(args.repo)
    
    if not manager.is_git_repo():
        print("Error: Not a Git repository", file=sys.stderr)
        sys.exit(1)
    
    # Handle commands
    if args.command is None:
        # Launch interactive TUI
        tui = StashMindTUI(args.repo)
        tui.run()
    
    elif args.command in ["list", "ls"]:
        cmd_list(manager, args)
    
    elif args.command == "show":
        cmd_show(manager, args)
    
    elif args.command == "create":
        cmd_create(manager, args)
    
    elif args.command == "apply":
        cmd_apply(manager, args)
    
    elif args.command == "pop":
        cmd_apply(manager, args, drop=True)
    
    elif args.command == "drop":
        cmd_drop(manager, args)
    
    elif args.command == "clear":
        cmd_clear(manager, args)
    
    elif args.command == "search":
        cmd_search(manager, args)
    
    elif args.command == "tag":
        cmd_tag(manager, args)
    
    elif args.command == "untag":
        cmd_untag(manager, args)
    
    elif args.command == "describe":
        cmd_describe(manager, args)
    
    elif args.command == "branch":
        cmd_branch(manager, args)
    
    elif args.command == "stats":
        cmd_stats(manager, args)
    
    elif args.command == "export":
        cmd_export(manager, args)
    
    elif args.command == "tags":
        cmd_tags(manager, args)
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
