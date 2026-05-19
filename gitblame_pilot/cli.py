#!/usr/bin/env python3
"""
GitBlame-Pilot CLI Entry Point
轻量级Git Blame智能分析与代码归属可视化引擎 - 命令行入口
"""

import sys
import argparse
import os

# Add parent directory to path for direct execution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gitblame_pilot.__init__ import __version__
from gitblame_pilot.analyzer import BlameAnalyzer
from gitblame_pilot.report import ReportGenerator
from gitblame_pilot.tui_dashboard import TUIDashboard


def create_parser():
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="gitblame-pilot",
        description="🔍 GitBlame-Pilot - Lightweight Git Blame Intelligent Analysis & Code Attribution Engine\n"
                    "轻量级Git Blame智能分析与代码归属可视化引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s analyze src/                    Analyze blame for src/ directory
  %(prog)s analyze src/main.py             Analyze blame for a single file
  %(prog)s analyze . --format html         Generate HTML report
  %(prog)s analyze . --format json         Generate JSON report
  %(prog)s analyze . --format markdown     Generate Markdown report
  %(prog)s dashboard                       Launch interactive TUI dashboard
  %(prog)s stats                           Show repository blame statistics
  %(prog)s aging . --threshold 180d        Detect legacy code (>180 days)
  %(prog)s contributors --top 10           Show top 10 contributors
  %(prog)s health                          Show team collaboration health score
        """
    )

    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # analyze command
    analyze_parser = subparsers.add_parser(
        "analyze", help="Analyze git blame for files/directories",
        description="Perform git blame analysis on specified path"
    )
    analyze_parser.add_argument("path", nargs="?", default=".", help="File or directory path to analyze")
    analyze_parser.add_argument("-f", "--format", choices=["terminal", "html", "json", "markdown"],
                                default="terminal", help="Output format (default: terminal)")
    analyze_parser.add_argument("-o", "--output", help="Output file path (for html/json/markdown)")
    analyze_parser.add_argument("--exclude", nargs="*", default=[],
                                help="Glob patterns to exclude (e.g., '*.min.js' 'vendor/*')")
    analyze_parser.add_argument("--include", nargs="*", default=[],
                                help="Glob patterns to include")
    analyze_parser.add_argument("--since", help="Only analyze commits since date (e.g., '2024-01-01')")
    analyze_parser.add_argument("--branch", default=None, help="Analyze specific branch")
    analyze_parser.add_argument("--ignore-whitespace", action="store_true",
                                help="Ignore whitespace changes in blame")
    analyze_parser.add_argument("-v", "--verbose", action="store_true", help="Show detailed output")

    # dashboard command
    dash_parser = subparsers.add_parser(
        "dashboard", help="Launch interactive TUI dashboard",
        description="Launch interactive terminal dashboard for blame visualization"
    )
    dash_parser.add_argument("path", nargs="?", default=".", help="Repository path")
    dash_parser.add_argument("--exclude", nargs="*", default=[], help="Glob patterns to exclude")

    # stats command
    stats_parser = subparsers.add_parser(
        "stats", help="Show repository blame statistics",
        description="Display comprehensive blame statistics for the repository"
    )
    stats_parser.add_argument("path", nargs="?", default=".", help="Repository path")
    stats_parser.add_argument("--exclude", nargs="*", default=[], help="Glob patterns to exclude")
    stats_parser.add_argument("-f", "--format", choices=["terminal", "json"], default="terminal")

    # aging command
    aging_parser = subparsers.add_parser(
        "aging", help="Detect legacy/aging code",
        description="Detect code that hasn't been modified for a long time"
    )
    aging_parser.add_argument("path", nargs="?", default=".", help="Repository path")
    aging_parser.add_argument("--threshold", default="180d",
                              help="Age threshold (e.g., '30d', '6m', '1y'). Default: 180d")
    aging_parser.add_argument("--exclude", nargs="*", default=[], help="Glob patterns to exclude")
    aging_parser.add_argument("-f", "--format", choices=["terminal", "json", "html"], default="terminal")
    aging_parser.add_argument("-o", "--output", help="Output file path")

    # contributors command
    contrib_parser = subparsers.add_parser(
        "contributors", help="Show contributor statistics",
        description="Display contributor activity and code ownership statistics"
    )
    contrib_parser.add_argument("path", nargs="?", default=".", help="Repository path")
    contrib_parser.add_argument("--top", type=int, default=20, help="Number of top contributors to show")
    contrib_parser.add_argument("--exclude", nargs="*", default=[], help="Glob patterns to exclude")
    contrib_parser.add_argument("-f", "--format", choices=["terminal", "json"], default="terminal")

    # health command
    health_parser = subparsers.add_parser(
        "health", help="Show team collaboration health score",
        description="Analyze and display team collaboration health metrics"
    )
    health_parser.add_argument("path", nargs="?", default=".", help="Repository path")
    health_parser.add_argument("--exclude", nargs="*", default=[], help="Glob patterns to exclude")
    health_parser.add_argument("-f", "--format", choices=["terminal", "json"], default="terminal")

    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    try:
        if args.command == "analyze":
            _cmd_analyze(args)
        elif args.command == "dashboard":
            _cmd_dashboard(args)
        elif args.command == "stats":
            _cmd_stats(args)
        elif args.command == "aging":
            _cmd_aging(args)
        elif args.command == "contributors":
            _cmd_contributors(args)
        elif args.command == "health":
            _cmd_health(args)
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


def _cmd_analyze(args):
    """Handle analyze command."""
    analyzer = BlameAnalyzer(
        repo_path=args.path,
        exclude_patterns=args.exclude,
        include_patterns=args.include,
        since=args.since,
        branch=args.branch,
        ignore_whitespace=args.ignore_whitespace,
        verbose=args.verbose
    )

    print(f"🔍 Analyzing git blame for: {os.path.abspath(args.path)}")
    print(f"   Format: {args.format}")
    if args.exclude:
        print(f"   Excluding: {', '.join(args.exclude)}")
    print()

    results = analyzer.analyze()

    reporter = ReportGenerator(results)
    output = reporter.generate(format_type=args.format)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"✅ Report saved to: {args.output}")
    else:
        print(output)


def _cmd_dashboard(args):
    """Handle dashboard command."""
    dashboard = TUIDashboard(
        repo_path=args.path,
        exclude_patterns=args.exclude
    )
    dashboard.run()


def _cmd_stats(args):
    """Handle stats command."""
    analyzer = BlameAnalyzer(
        repo_path=args.path,
        exclude_patterns=args.exclude
    )

    print(f"📊 Gathering blame statistics for: {os.path.abspath(args.path)}")
    print()

    results = analyzer.analyze()
    reporter = ReportGenerator(results)
    output = reporter.generate_stats(format_type=args.format)
    print(output)


def _cmd_aging(args):
    """Handle aging command."""
    analyzer = BlameAnalyzer(
        repo_path=args.path,
        exclude_patterns=args.exclude
    )

    print(f"📅 Detecting legacy code in: {os.path.abspath(args.path)}")
    print(f"   Threshold: {args.threshold}")
    print()

    results = analyzer.analyze()
    reporter = ReportGenerator(results)
    output = reporter.generate_aging_report(
        threshold=args.threshold,
        format_type=args.format
    )

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"✅ Aging report saved to: {args.output}")
    else:
        print(output)


def _cmd_contributors(args):
    """Handle contributors command."""
    analyzer = BlameAnalyzer(
        repo_path=args.path,
        exclude_patterns=args.exclude
    )

    print(f"👥 Analyzing contributors for: {os.path.abspath(args.path)}")
    print()

    results = analyzer.analyze()
    reporter = ReportGenerator(results)
    output = reporter.generate_contributors_report(
        top_n=args.top,
        format_type=args.format
    )
    print(output)


def _cmd_health(args):
    """Handle health command."""
    analyzer = BlameAnalyzer(
        repo_path=args.path,
        exclude_patterns=args.exclude
    )

    print(f"🏥 Analyzing team collaboration health for: {os.path.abspath(args.path)}")
    print()

    results = analyzer.analyze()
    reporter = ReportGenerator(results)
    output = reporter.generate_health_report(format_type=args.format)
    print(output)


if __name__ == "__main__":
    main()
