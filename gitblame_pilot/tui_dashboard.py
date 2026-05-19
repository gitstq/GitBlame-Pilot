#!/usr/bin/env python3
"""
GitBlame-Pilot - TUI Dashboard
交互式终端仪表盘 - 实时可视化代码归属数据
"""

import os
import sys
import time
from datetime import datetime

from gitblame_pilot.analyzer import BlameAnalyzer, RepoBlameResult
from gitblame_pilot.report import ReportGenerator


class TUIDashboard:
    """Interactive terminal UI dashboard for blame visualization."""

    # ANSI color codes
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "bg_blue": "\033[44m",
        "bg_dark": "\033[48;5;236m",
    }

    def __init__(self, repo_path: str = ".", exclude_patterns=None):
        self.repo_path = os.path.abspath(repo_path)
        self.exclude_patterns = exclude_patterns or []
        self.result = None
        self.reporter = None
        self.current_tab = 0
        self.scroll_offset = 0
        self.tabs = ["Overview", "Contributors", "Files", "Languages", "Aging", "Health"]
        self.running = True

    def _color(self, text: str, *color_names: str) -> str:
        """Apply ANSI colors to text."""
        codes = "".join(self.COLORS.get(c, "") for c in color_names)
        return f"{codes}{text}{self.COLORS['reset']}"

    def _clear_screen(self):
        """Clear terminal screen."""
        print("\033[2J\033[H", end="", flush=True)

    def _draw_header(self):
        """Draw dashboard header."""
        width = os.get_terminal_size().columns
        title = "🔍 GitBlame-Pilot Dashboard"
        path = self.repo_path

        # Title bar
        print(self._color("═" * width, "dim"))
        print(f"  {self._color(title, 'bold', 'cyan')}  "
              f"{self._color(path, 'dim')}")
        print(self._color("═" * width, "dim"))

        # Tab bar
        tab_line = "  "
        for i, tab in enumerate(self.tabs):
            if i == self.current_tab:
                tab_line += f" {self._color(f' {tab} ', 'bold', 'bg_blue', 'white')} "
            else:
                tab_line += f" {tab} "
        print(tab_line)
        print(self._color("─" * width, "dim"))

    def _draw_footer(self):
        """Draw dashboard footer."""
        width = os.get_terminal_size().columns
        nav = "← → Switch Tabs  |  ↑ ↓ Scroll  |  R Refresh  |  Q Quit"
        print(self._color("─" * width, "dim"))
        print(f"  {self._color(nav, 'dim')}")

    def _draw_overview(self):
        """Draw overview tab."""
        s = self.result.stats
        collab = s.get("collaboration_score", {})
        grade = collab.get("grade", "N/A")
        total_score = collab.get("total", 0)

        print()
        print(f"  {self._color('📊 Repository Overview', 'bold', 'white')}")
        print()

        # Key metrics in a grid
        metrics = [
            ("📁 Files", f"{s['total_files']:,}", "blue"),
            ("📝 Lines", f"{s['total_lines']:,}", "blue"),
            ("💻 Code", f"{s['total_code_lines']:,}", "green"),
            ("💬 Comments", f"{s['total_comment_lines']:,}", "yellow"),
            ("👥 Authors", f"{s['unique_authors']}", "magenta"),
            ("📋 Commits", f"{s['unique_commits']:,}", "cyan"),
            ("🚌 Bus Factor", f"{s['bus_factor']}", "yellow" if s['bus_factor'] <= 2 else "green"),
            ("📅 Avg Age", f"{s['avg_age_days']}d", "red" if s['avg_age_days'] > 180 else "green"),
        ]

        for i in range(0, len(metrics), 4):
            row = metrics[i:i + 4]
            line = "  "
            for label, value, color in row:
                line += f"{label}: {self._color(value, color)}    "
            print(line)

        print()
        print(f"  {self._color('🏆 Team Health Score', 'bold', 'white')}")
        score_color = "green" if total_score >= 70 else "yellow" if total_score >= 50 else "red"
        print(f"  {self._color(f'  {total_score}/100  Grade: {grade}', 'bold', score_color)}")
        print()

        # Score breakdown
        breakdown = collab.get("breakdown", {})
        labels = {
            "author_diversity": "👥 Author Diversity",
            "bus_factor": "🚌 Bus Factor",
            "ownership": "📊 Ownership Balance",
            "freshness": "🌱 Code Freshness"
        }
        for key, label in labels.items():
            val = breakdown.get(key, 0)
            filled = int(val / 25 * 20)
            bar = self._color("█" * filled, "green") + self._color("░" * (20 - filled), "dim")
            print(f"  {label:<25} {bar} {val}/25")

        print()
        print(f"  {self._color('🌐 Top Languages', 'bold', 'white')}")
        print()
        total = max(s["total_lines"], 1)
        for lang, count in list(s["language_distribution"].items())[:8]:
            pct = count / total * 100
            filled = int(pct / 2)
            bar = self._color("█" * filled, "cyan") + self._color("░" * (25 - filled), "dim")
            print(f"  {lang:<18} {bar} {self._color(f'{pct:.1f}%', 'white')}")

    def _draw_contributors(self):
        """Draw contributors tab."""
        s = self.result.stats
        total = max(s["total_lines"], 1)

        print()
        print(f"  {self._color('👥 Contributors', 'bold', 'white')}")
        print()

        sorted_authors = list(s["author_lines"].items())
        max_display = min(len(sorted_authors), os.get_terminal_size().lines - 12)

        start = self.scroll_offset
        end = min(start + max_display, len(sorted_authors))

        for i in range(start, end):
            name, count = sorted_authors[i]
            pct = count / total * 100
            files = s["author_files"].get(name, 0)
            filled = int(pct / 2)
            bar = self._color("█" * filled, "blue") + self._color("░" * (25 - filled), "dim")

            print(f"  {self._color(f'#{i + 1}', 'dim')} {name}")
            print(f"      {count:,} lines ({self._color(f'{pct:.1f}%', 'white')}) | "
                  f"{files} files")
            print(f"      {bar}")
            print()

    def _draw_files(self):
        """Draw files tab."""
        print()
        print(f"  {self._color('📁 Files Analysis', 'bold', 'white')}")
        print()

        sorted_files = sorted(self.result.file_results,
                              key=lambda f: f.stats["total_lines"], reverse=True)
        max_display = min(len(sorted_files), os.get_terminal_size().lines - 10)

        start = self.scroll_offset
        end = min(start + max_display, len(sorted_files))

        print(f"  {'File':<40} {'Lines':>8} {'Authors':>8} {'Bus':>5} {'Age':>6}")
        print(f"  {'─' * 40} {'─' * 8} {'─' * 8} {'─' * 5} {'─' * 6}")

        for i in range(start, end):
            fr = sorted_files[i]
            fs = fr.stats
            name = fr.filepath[:38] + ".." if len(fr.filepath) > 40 else fr.filepath
            bus_color = "red" if fs["bus_factor"] == 1 else "yellow" if fs["bus_factor"] == 2 else "green"
            age_color = "red" if fs["avg_age_days"] > 180 else "yellow" if fs["avg_age_days"] > 90 else "green"
            age_str = f'{fs["avg_age_days"]}d'
            print(f"  {self._color(name, 'cyan'):<40} "
                  f"{fs['total_lines']:>8,} "
                  f"{fs['unique_authors']:>8} "
                  f"{self._color(str(fs['bus_factor']), bus_color):>5} "
                  f"{self._color(age_str, age_color):>6}")

    def _draw_languages(self):
        """Draw languages tab."""
        s = self.result.stats
        total = max(s["total_lines"], 1)

        print()
        print(f"  {self._color('🌐 Language Distribution', 'bold', 'white')}")
        print()

        sorted_langs = sorted(s["language_distribution"].items(),
                              key=lambda x: x[1], reverse=True)

        print(f"  {'Language':<22} {'Lines':>10} {'%':>7}  {'Distribution'}")
        print(f"  {'─' * 22} {'─' * 10} {'─' * 7}  {'─' * 30}")

        for lang, count in sorted_langs:
            pct = count / total * 100
            filled = int(pct / 2)
            bar = self._color("█" * filled, "magenta") + self._color("░" * (30 - filled), "dim")
            print(f"  {lang:<22} {count:>10,} {pct:>6.1f}%  {bar}")

    def _draw_aging(self):
        """Draw aging tab."""
        print()
        print(f"  {self._color('📅 Code Aging Analysis', 'bold', 'white')}")
        print()

        # Age distribution
        buckets = {
            "< 7 days": 0, "7-30 days": 0, "30-90 days": 0,
            "90-180 days": 0, "180-365 days": 0, "1-2 years": 0, "> 2 years": 0
        }
        bucket_ranges = [
            ("< 7 days", 0, 7), ("7-30 days", 7, 30), ("30-90 days", 30, 90),
            ("90-180 days", 90, 180), ("180-365 days", 180, 365),
            ("1-2 years", 365, 730), ("> 2 years", 730, 99999)
        ]

        total_lines = 0
        for fr in self.result.file_results:
            for line in fr.lines:
                total_lines += 1
                age = line.age_days
                for name, min_d, max_d in bucket_ranges:
                    if min_d <= age < max_d:
                        buckets[name] += 1
                        break

        print(f"  {'Age Range':<18} {'Lines':>10} {'%':>7}  {'Distribution'}")
        print(f"  {'─' * 18} {'─' * 10} {'─' * 7}  {'─' * 30}")

        for name, min_d, max_d in bucket_ranges:
            count = buckets[name]
            pct = count / max(total_lines, 1) * 100
            color = "green" if min_d < 30 else "yellow" if min_d < 180 else "red"
            filled = int(pct / 2)
            bar = self._color("█" * filled, color) + self._color("░" * (30 - filled), "dim")
            print(f"  {name:<18} {count:>10,} {pct:>6.1f}%  {bar}")

        print()
        print(f"  {self._color('🏗️  Top Legacy Files (>180 days)', 'bold', 'white')}")
        print()

        legacy_files = []
        for fr in self.result.file_results:
            legacy_count = sum(1 for l in fr.lines if l.age_days >= 180)
            if legacy_count > 0:
                legacy_files.append((fr.filepath, fr.stats["total_lines"],
                                     legacy_count, fr.stats["avg_age_days"]))

        legacy_files.sort(key=lambda x: x[2], reverse=True)
        max_display = min(len(legacy_files), 15)

        for filepath, total, legacy, avg_age in legacy_files[:max_display]:
            pct = legacy / max(total, 1) * 100
            print(f"  {self._color(filepath[:50], 'cyan')}")
            print(f"    {legacy:,}/{total:,} lines ({pct:.1f}%) | avg age: {avg_age}d")

    def _draw_health(self):
        """Draw health tab."""
        s = self.result.stats
        collab = s.get("collaboration_score", {})

        print()
        print(f"  {self._color('🏥 Team Collaboration Health', 'bold', 'white')}")
        print()

        total_score = collab.get("total", 0)
        grade = collab.get("grade", "N/A")
        score_color = "green" if total_score >= 70 else "yellow" if total_score >= 50 else "red"

        # Score display
        print(f"  Overall: {self._color(f'{total_score}/100 ({grade})', 'bold', score_color)}")
        print()

        # Breakdown
        breakdown = collab.get("breakdown", {})
        labels = {
            "author_diversity": ("👥 Author Diversity", 25),
            "bus_factor": ("🚌 Bus Factor", 25),
            "ownership": ("📊 Ownership Balance", 25),
            "freshness": ("🌱 Code Freshness", 25)
        }

        for key, (label, max_val) in labels.items():
            val = breakdown.get(key, 0)
            color = "green" if val >= 20 else "yellow" if val >= 15 else "red"
            filled = int(val / max_val * 20)
            bar = self._color("█" * filled, color) + self._color("░" * (20 - filled), "dim")
            print(f"  {label:<25} {bar} {self._color(f'{val}/{max_val}', color)}")

        print()
        print(f"  {self._color('⚠️  Risk Files (bus factor = 1)', 'bold', 'yellow')}")
        print()

        risk_files = []
        for fr in self.result.file_results:
            fs = fr.stats
            if fs["bus_factor"] == 1 and fs["total_lines"] > 50:
                owner = list(fs["author_lines"].keys())[0] if fs["author_lines"] else "?"
                risk_files.append((fr.filepath, fs["total_lines"], owner))

        risk_files.sort(key=lambda x: x[1], reverse=True)

        if risk_files:
            for filepath, lines, owner in risk_files[:15]:
                print(f"  {self._color(filepath[:55], 'red')}")
                print(f"    {lines:,} lines | owner: {owner}")
        else:
            print(f"  {self._color('✅ No high-risk files detected!', 'green')}")

    def _draw_current_tab(self):
        """Draw the current active tab."""
        drawers = [
            self._draw_overview,
            self._draw_contributors,
            self._draw_files,
            self._draw_languages,
            self._draw_aging,
            self._draw_health
        ]
        if 0 <= self.current_tab < len(drawers):
            drawers[self.current_tab]()

    def _get_max_scroll(self) -> int:
        """Get maximum scroll offset for current tab."""
        if self.current_tab == 1:  # Contributors
            return max(0, self.result.stats["unique_authors"] - 5)
        elif self.current_tab == 2:  # Files
            return max(0, self.result.total_files - 10)
        return 0

    def run(self):
        """Run the interactive TUI dashboard."""
        # Check if terminal supports it
        if not sys.stdout.isatty():
            print("⚠️  Dashboard requires an interactive terminal.")
            print("   Use 'gitblame-pilot analyze' for non-interactive output.")
            return

        # Load data
        print(f"🔍 Loading blame data for: {self.repo_path}")
        print()

        try:
            analyzer = BlameAnalyzer(
                repo_path=self.repo_path,
                exclude_patterns=self.exclude_patterns
            )
            self.result = analyzer.analyze()
            self.reporter = ReportGenerator(self.result)
        except Exception as e:
            print(f"❌ Failed to load data: {e}")
            return

        # Hide cursor
        print("\033[?25l", end="", flush=True)

        try:
            while self.running:
                self._clear_screen()
                self._draw_header()
                self._draw_current_tab()
                self._draw_footer()

                # Read input
                try:
                    import tty
                    import termios
                    fd = sys.stdin.fileno()
                    old_settings = termios.tcgetattr(fd)
                    tty.setraw(fd)
                    ch = sys.stdin.read(1)

                    if ch == "q" or ch == "\x03":  # q or Ctrl+C
                        self.running = False
                    elif ch == "\x1b":  # Arrow key sequence
                        ch2 = sys.stdin.read(1)
                        if ch2 == "[":
                            ch3 = sys.stdin.read(1)
                            if ch3 == "D":  # Left arrow
                                self.current_tab = (self.current_tab - 1) % len(self.tabs)
                                self.scroll_offset = 0
                            elif ch3 == "C":  # Right arrow
                                self.current_tab = (self.current_tab + 1) % len(self.tabs)
                                self.scroll_offset = 0
                            elif ch3 == "A":  # Up arrow
                                self.scroll_offset = max(0, self.scroll_offset - 3)
                            elif ch3 == "B":  # Down arrow
                                max_scroll = self._get_max_scroll()
                                self.scroll_offset = min(max_scroll, self.scroll_offset + 3)
                    elif ch == "r" or ch == "R":
                        # Refresh
                        pass
                    elif ch == "1":
                        self.current_tab = 0
                        self.scroll_offset = 0
                    elif ch == "2":
                        self.current_tab = 1
                        self.scroll_offset = 0
                    elif ch == "3":
                        self.current_tab = 2
                        self.scroll_offset = 0
                    elif ch == "4":
                        self.current_tab = 3
                        self.scroll_offset = 0
                    elif ch == "5":
                        self.current_tab = 4
                        self.scroll_offset = 0
                    elif ch == "6":
                        self.current_tab = 5
                        self.scroll_offset = 0

                    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
                except (ImportError, termios.error):
                    # Fallback for non-Unix systems
                    ch = input("").strip().lower()
                    if ch == "q":
                        self.running = False
                    elif ch == "r":
                        pass

        finally:
            # Show cursor
            print("\033[?25h", end="", flush=True)
            self._clear_screen()
            print(f"\n  {self._color('✅ Dashboard closed.', 'green')}\n")
