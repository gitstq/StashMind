"""
StashMind TUI - Terminal User Interface
"""

import os
import sys
from datetime import datetime
from typing import Optional, List, Dict, Any, Callable

# Minimal TUI implementation without external dependencies
# Uses ANSI escape codes for terminal control


class Color:
    """ANSI color codes"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    
    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    # Bright foreground colors
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    
    # Background colors
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    
    @classmethod
    def rgb(cls, r: int, g: int, b: int) -> str:
        """Create RGB color code"""
        return f"\033[38;2;{r};{g};{b}m"


class Style:
    """Text styling utilities"""
    
    @staticmethod
    def bold(text: str) -> str:
        return f"{Color.BOLD}{text}{Color.RESET}"
    
    @staticmethod
    def dim(text: str) -> str:
        return f"{Color.DIM}{text}{Color.RESET}"
    
    @staticmethod
    def red(text: str) -> str:
        return f"{Color.RED}{text}{Color.RESET}"
    
    @staticmethod
    def green(text: str) -> str:
        return f"{Color.GREEN}{text}{Color.RESET}"
    
    @staticmethod
    def yellow(text: str) -> str:
        return f"{Color.YELLOW}{text}{Color.RESET}"
    
    @staticmethod
    def blue(text: str) -> str:
        return f"{Color.BLUE}{text}{Color.RESET}"
    
    @staticmethod
    def cyan(text: str) -> str:
        return f"{Color.CYAN}{text}{Color.RESET}"
    
    @staticmethod
    def magenta(text: str) -> str:
        return f"{Color.MAGENTA}{text}{Color.RESET}"
    
    @staticmethod
    def success(text: str) -> str:
        return f"{Color.BRIGHT_GREEN}✓ {text}{Color.RESET}"
    
    @staticmethod
    def error(text: str) -> str:
        return f"{Color.BRIGHT_RED}✗ {text}{Color.RESET}"
    
    @staticmethod
    def warning(text: str) -> str:
        return f"{Color.BRIGHT_YELLOW}⚠ {text}{Color.RESET}"
    
    @staticmethod
    def info(text: str) -> str:
        return f"{Color.BRIGHT_BLUE}ℹ {text}{Color.RESET}"


class Box:
    """Box drawing utilities"""
    
    HORIZONTAL = "─"
    VERTICAL = "│"
    TOP_LEFT = "╭"
    TOP_RIGHT = "╮"
    BOTTOM_LEFT = "╰"
    BOTTOM_RIGHT = "╯"
    
    @classmethod
    def draw(cls, content: str, title: str = "", width: int = 80) -> str:
        """Draw a box around content"""
        lines = content.split("\n")
        
        # Calculate width
        max_line = max(len(line) for line in lines) if lines else 0
        box_width = max(max_line + 4, width)
        
        # Top border
        if title:
            title_str = f" {title} "
            title_len = len(title_str)
            top = f"{cls.TOP_LEFT}{cls.HORIZONTAL}{title_str}{cls.HORIZONTAL * (box_width - title_len - 2)}{cls.TOP_RIGHT}"
        else:
            top = f"{cls.TOP_LEFT}{cls.HORIZONTAL * (box_width - 2)}{cls.TOP_RIGHT}"
        
        # Content lines
        content_lines = []
        for line in lines:
            padded = line.ljust(box_width - 4)
            content_lines.append(f"{cls.VERTICAL} {padded} {cls.VERTICAL}")
        
        # Bottom border
        bottom = f"{cls.BOTTOM_LEFT}{cls.HORIZONTAL * (box_width - 2)}{cls.BOTTOM_RIGHT}"
        
        return "\n".join([top] + content_lines + [bottom])


class Table:
    """Table rendering utilities"""
    
    def __init__(self, columns: List[Dict[str, Any]]):
        """
        Initialize table.
        
        Args:
            columns: List of column definitions with 'key', 'title', 'width'
        """
        self.columns = columns
        self.rows: List[Dict[str, Any]] = []
    
    def add_row(self, row: Dict[str, Any]) -> None:
        """Add a row to the table"""
        self.rows.append(row)
    
    def render(self, show_header: bool = True) -> str:
        """Render table as string"""
        lines = []
        
        # Header
        if show_header:
            header_parts = []
            separator_parts = []
            for col in self.columns:
                title = col.get("title", col["key"])
                width = col.get("width", 20)
                header_parts.append(title.ljust(width)[:width])
                separator_parts.append("─" * width)
            
            lines.append(" ".join(header_parts))
            lines.append("─".join(separator_parts))
        
        # Rows
        for row in self.rows:
            row_parts = []
            for col in self.columns:
                key = col["key"]
                width = col.get("width", 20)
                value = str(row.get(key, ""))
                row_parts.append(value.ljust(width)[:width])
            lines.append(" ".join(row_parts))
        
        return "\n".join(lines)


class StashMindTUI:
    """
    Terminal User Interface for StashMind.
    Provides interactive dashboard and commands.
    """
    
    def __init__(self, repo_path: str = "."):
        """Initialize TUI"""
        from .core import StashManager
        self.manager = StashManager(repo_path)
        self.running = True
        self.current_view = "list"
        self.selected_index = 0
        self.search_query = ""
        self.filter_branch = ""
        self.message = ""
    
    def clear_screen(self) -> None:
        """Clear terminal screen"""
        os.system("cls" if os.name == "nt" else "clear")
    
    def get_terminal_width(self) -> int:
        """Get terminal width"""
        try:
            return os.get_terminal_size().columns
        except OSError:
            return 80
    
    def print_header(self) -> None:
        """Print application header"""
        width = self.get_terminal_width()
        
        print()
        print(Style.cyan("═" * width))
        print(Style.bold("  🗂️  StashMind - Git Stash Intelligent Management Engine"))
        print(Style.dim("  Lightweight CLI tool for managing Git stashes"))
        print(Style.cyan("═" * width))
        print()
    
    def print_repo_info(self) -> None:
        """Print repository information"""
        info = self.manager.get_repo_info()
        
        if not info.is_git_repo:
            print(Style.error("Not a Git repository"))
            return
        
        print(f"  📁 Repository: {Style.bold(info.name)}")
        print(f"  🌿 Branch: {Style.green(info.current_branch)}")
        print(f"  📦 Stashes: {Style.yellow(str(info.stash_count))}")
        print()
    
    def print_stash_list(self, stashes: List[Any]) -> None:
        """Print stash list"""
        if not stashes:
            print(Style.warning("No stashes found"))
            print()
            print("  Create a stash with: git stash push -m \"message\"")
            return
        
        table = Table([
            {"key": "index", "title": "#", "width": 4},
            {"key": "stash_id", "title": "ID", "width": 12},
            {"key": "branch", "title": "Branch", "width": 15},
            {"key": "message", "title": "Message", "width": 35},
            {"key": "age", "title": "Age", "width": 10},
            {"key": "stats", "title": "Stats", "width": 20},
        ])
        
        for i, stash in enumerate(stashes):
            table.add_row({
                "index": str(i),
                "stash_id": stash.stash_id.split("{")[-1].rstrip("}"),
                "branch": stash.branch[:15],
                "message": stash.message[:35],
                "age": stash.age,
                "stats": stash.stats_summary,
            })
        
        print(table.render())
        
        # Show tags
        print()
        for i, stash in enumerate(stashes):
            if stash.tags:
                tags_str = " ".join(f"[{Style.blue(t)}]" for t in stash.tags)
                print(f"  {i}: {tags_str}")
    
    def print_stash_detail(self, stash: Any) -> None:
        """Print detailed stash information"""
        print()
        print(Box.draw("", f"Stash Details: {stash.stash_id}"))
        print()
        
        print(f"  {Style.bold('ID:')}          {stash.stash_id}")
        print(f"  {Style.bold('Branch:')}      {Style.green(stash.branch)}")
        print(f"  {Style.bold('Message:')}     {stash.message}")
        print(f"  {Style.bold('Commit:')}      {stash.commit_short}")
        print(f"  {Style.bold('Created:')}     {stash.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  {Style.bold('Age:')}         {stash.age}")
        print()
        
        print(f"  {Style.bold('Statistics:')}")
        print(f"    Files changed:  {stash.files_changed}")
        print(f"    Insertions:     {Style.green('+' + str(stash.insertions))}")
        print(f"    Deletions:      {Style.red('-' + str(stash.deletions))}")
        print()
        
        if stash.tags:
            tags_str = ", ".join(Style.blue(t) for t in stash.tags)
            print(f"  {Style.bold('Tags:')}        {tags_str}")
        
        if stash.description:
            print(f"  {Style.bold('Description:')}  {stash.description}")
        
        print()
    
    def print_statistics(self) -> None:
        """Print stash statistics"""
        stats = self.manager.get_statistics()
        
        print()
        print(Box.draw("", "📊 Stash Statistics"))
        print()
        
        print(f"  {Style.bold('Total Stashes:')}     {stats['total']}")
        print(f"  {Style.bold('Total Files:')}       {stats['total_files']}")
        print(f"  {Style.bold('Total Insertions:')}  {Style.green('+' + str(stats['total_insertions']))}")
        print(f"  {Style.bold('Total Deletions:')}   {Style.red('-' + str(stats['total_deletions']))}")
        print()
        
        if stats['by_branch']:
            print(f"  {Style.bold('By Branch:')}")
            for branch, count in list(stats['by_branch'].items())[:5]:
                bar = "█" * min(count, 20)
                print(f"    {branch[:15]:<15} {Style.cyan(bar)} {count}")
            print()
        
        if stats['by_tag']:
            print(f"  {Style.bold('By Tag:')}")
            for tag, count in list(stats['by_tag'].items())[:5]:
                print(f"    {Style.blue(tag)}: {count}")
            print()
        
        if stats['oldest']:
            print(f"  {Style.bold('Oldest:')}  {stats['oldest']}")
        if stats['newest']:
            print(f"  {Style.bold('Newest:')}  {stats['newest']}")
        
        print()
    
    def print_commands(self) -> None:
        """Print available commands"""
        print()
        print(Box.draw("", "⌨️  Commands"))
        print()
        print("  list, ls          List all stashes")
        print("  show <id>         Show stash details")
        print("  apply <id>        Apply stash")
        print("  pop <id>          Apply and drop stash")
        print("  drop <id>         Drop stash")
        print("  create <msg>      Create new stash")
        print("  search <query>    Search stashes")
        print("  tag <id> <tag>    Add tag to stash")
        print("  stats             Show statistics")
        print("  clear             Clear all stashes")
        print("  help              Show this help")
        print("  exit, q           Exit application")
        print()
    
    def print_footer(self) -> None:
        """Print footer"""
        width = self.get_terminal_width()
        print()
        print(Style.dim("─" * width))
        print(Style.dim("  Type 'help' for commands | 'exit' to quit"))
        print(Style.dim("─" * width))
    
    def handle_command(self, command: str) -> None:
        """Handle user command"""
        parts = command.strip().split(maxsplit=2)
        if not parts:
            return
        
        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        if cmd in ["exit", "quit", "q"]:
            self.running = False
            print(Style.info("Goodbye! 👋"))
        
        elif cmd in ["list", "ls"]:
            stashes = self.manager.list_stashes()
            self.print_stash_list(stashes)
        
        elif cmd == "show" and args:
            stash_id = f"stash@{{{args[0]}}}"
            success, output = self.manager.show_stash(stash_id, stat_only=True)
            if success:
                print(output)
            else:
                print(Style.error(f"Failed to show stash: {output}"))
        
        elif cmd == "apply" and args:
            stash_id = f"stash@{{{args[0]}}}"
            success, output = self.manager.apply_stash(stash_id)
            if success:
                print(Style.success(f"Applied {stash_id}"))
            else:
                print(Style.error(f"Failed to apply: {output}"))
        
        elif cmd == "pop" and args:
            stash_id = f"stash@{{{args[0]}}}"
            success, output = self.manager.apply_stash(stash_id, drop=True)
            if success:
                print(Style.success(f"Popped {stash_id}"))
            else:
                print(Style.error(f"Failed to pop: {output}"))
        
        elif cmd == "drop" and args:
            stash_id = f"stash@{{{args[0]}}}"
            success, output = self.manager.drop_stash(stash_id)
            if success:
                print(Style.success(f"Dropped {stash_id}"))
            else:
                print(Style.error(f"Failed to drop: {output}"))
        
        elif cmd == "create":
            message = " ".join(args) if args else f"Stash from StashMind {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            success, output = self.manager.create_stash(message)
            if success:
                print(Style.success("Created new stash"))
            else:
                print(Style.error(f"Failed to create stash: {output}"))
        
        elif cmd == "search" and args:
            query = " ".join(args)
            result = self.manager.search_stashes(query)
            if result.has_results:
                print(f"  Found {result.total_matches} matches for '{query}'")
                self.print_stash_list(result.entries)
            else:
                print(Style.warning(f"No matches found for '{query}'"))
        
        elif cmd == "tag" and len(args) >= 2:
            stash_id = f"stash@{{{args[0]}}}"
            tag = args[1]
            if self.manager.add_tag(stash_id, tag):
                print(Style.success(f"Added tag '{tag}' to {stash_id}"))
            else:
                print(Style.error("Failed to add tag"))
        
        elif cmd == "stats":
            self.print_statistics()
        
        elif cmd == "clear":
            confirm = input("  Clear all stashes? (y/N): ")
            if confirm.lower() == "y":
                success, output = self.manager.clear_stashes()
                if success:
                    print(Style.success("Cleared all stashes"))
                else:
                    print(Style.error(f"Failed to clear: {output}"))
        
        elif cmd == "help":
            self.print_commands()
        
        else:
            print(Style.warning(f"Unknown command: {cmd}"))
            print("  Type 'help' for available commands")
    
    def run(self) -> None:
        """Run interactive TUI"""
        self.clear_screen()
        self.print_header()
        self.print_repo_info()
        
        # Show initial stash list
        stashes = self.manager.list_stashes()
        self.print_stash_list(stashes)
        self.print_footer()
        
        # Main loop
        while self.running:
            try:
                command = input("\n  stashmind> ").strip()
                if command:
                    self.handle_command(command)
            except KeyboardInterrupt:
                print()
                print(Style.info("Goodbye! 👋"))
                break
            except EOFError:
                break


def run_tui(repo_path: str = ".") -> None:
    """Entry point for TUI"""
    tui = StashMindTUI(repo_path)
    tui.run()
