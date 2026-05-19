#!/usr/bin/env python3
"""
GitBlame-Pilot - Report Generator
多格式报告生成引擎 - 支持终端/HTML/JSON/Markdown输出
"""

import json
import os
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from gitblame_pilot.analyzer import RepoBlameResult, FileBlameResult


class ReportGenerator:
    """Generate reports in multiple formats."""

    def __init__(self, result: RepoBlameResult):
        self.result = result
        self.stats = result.stats

    def generate(self, format_type: str = "terminal") -> str:
        """Generate report in specified format."""
        generators = {
            "terminal": self._generate_terminal,
            "html": self._generate_html,
            "json": self._generate_json,
            "markdown": self._generate_markdown
        }
        generator = generators.get(format_type, self._generate_terminal)
        return generator()

    def generate_stats(self, format_type: str = "terminal") -> str:
        """Generate statistics report."""
        if format_type == "json":
            return json.dumps(self.stats, indent=2, ensure_ascii=False)
        return self._format_terminal_stats()

    def generate_aging_report(self, threshold: str = "180d",
                               format_type: str = "terminal") -> str:
        """Generate code aging report."""
        days = self._parse_threshold(threshold)
        aging_data = self._collect_aging_data(days)

        if format_type == "json":
            return json.dumps(aging_data, indent=2, ensure_ascii=False)
        elif format_type == "html":
            return self._generate_aging_html(aging_data, days)
        return self._format_terminal_aging(aging_data, days)

    def generate_contributors_report(self, top_n: int = 20,
                                     format_type: str = "terminal") -> str:
        """Generate contributor statistics report."""
        contrib_data = self._collect_contributor_data(top_n)

        if format_type == "json":
            return json.dumps(contrib_data, indent=2, ensure_ascii=False)
        return self._format_terminal_contributors(contrib_data)

    def generate_health_report(self, format_type: str = "terminal") -> str:
        """Generate team collaboration health report."""
        health_data = self._collect_health_data()

        if format_type == "json":
            return json.dumps(health_data, indent=2, ensure_ascii=False)
        return self._format_terminal_health(health_data)

    # ── Terminal Reports ──────────────────────────────────────────────

    def _generate_terminal(self) -> str:
        """Generate terminal-formatted report."""
        lines = []
        lines.append(self._terminal_header("GitBlame-Pilot Analysis Report"))
        lines.append("")
        lines.append(self._format_terminal_stats())
        lines.append("")
        lines.append(self._format_terminal_top_files())
        lines.append("")
        lines.append(self._format_terminal_contributors(
            self._collect_contributor_data(10)))
        return "\n".join(lines)

    def _terminal_header(self, title: str) -> str:
        """Generate terminal header."""
        width = 70
        return f"{'═' * width}\n  {title}\n{'═' * width}"

    def _format_terminal_stats(self) -> str:
        """Format stats for terminal output."""
        s = self.stats
        collab = s.get("collaboration_score", {})
        lines = []
        lines.append("📊 Repository Overview")
        lines.append("─" * 50)
        lines.append(f"  📁 Path:            {s['repo_path']}")
        lines.append(f"  📄 Total Files:     {s['total_files']:,}")
        lines.append(f"  📝 Total Lines:     {s['total_lines']:,}")
        lines.append(f"  💻 Code Lines:      {s['total_code_lines']:,}")
        lines.append(f"  💬 Comment Lines:   {s['total_comment_lines']:,}")
        lines.append(f"  📭 Empty Lines:     {s['total_empty_lines']:,}")
        lines.append(f"  👥 Contributors:    {s['unique_authors']}")
        lines.append(f"  📋 Commits:         {s['unique_commits']:,}")
        lines.append(f"  🚌 Bus Factor:      {s['bus_factor']}")
        lines.append(f"  📅 Avg Code Age:    {s['avg_age_days']} days")
        lines.append(f"  ⏱️  Analysis Time:  {s['analysis_time']}s")
        lines.append("")

        # Language distribution
        lines.append("🌐 Language Distribution")
        lines.append("─" * 50)
        total = max(s['total_lines'], 1)
        for lang, count in list(s['language_distribution'].items())[:10]:
            pct = count / total * 100
            bar_len = int(pct / 2)
            bar = "█" * bar_len + "░" * (25 - bar_len)
            lines.append(f"  {lang:<20} {bar} {pct:.1f}%")
        lines.append("")

        # Collaboration score
        if collab:
            lines.append("🏥 Team Collaboration Health")
            lines.append("─" * 50)
            grade = collab.get("grade", "N/A")
            total_score = collab.get("total", 0)
            lines.append(f"  🏆 Overall Score:   {total_score}/100 (Grade: {grade})")
            lines.append("")
            breakdown = collab.get("breakdown", {})
            label_map = {
                "author_diversity": "👥 Author Diversity",
                "bus_factor": "🚌 Bus Factor",
                "ownership": "📊 Ownership Balance",
                "freshness": "🌱 Code Freshness"
            }
            for key, label in label_map.items():
                score = breakdown.get(key, 0)
                bar_len = int(score / 25 * 20)
                bar = "█" * bar_len + "░" * (20 - bar_len)
                lines.append(f"  {label:<25} {bar} {score}/25")
        return "\n".join(lines)

    def _format_terminal_top_files(self) -> str:
        """Format top files by line count for terminal."""
        lines = []
        lines.append("📁 Top Files by Size")
        lines.append("─" * 50)

        file_stats = []
        for fr in self.result.file_results:
            fs = fr.stats
            file_stats.append((fr.filepath, fs["total_lines"], fs["unique_authors"],
                               fs["bus_factor"], fs["avg_age_days"]))

        file_stats.sort(key=lambda x: x[1], reverse=True)

        for filepath, total, authors, bf, age in file_stats[:15]:
            lines.append(f"  📄 {filepath}")
            lines.append(f"     {total:,} lines | {authors} authors | "
                         f"bus factor: {bf} | avg age: {age}d")

        return "\n".join(lines)

    def _format_terminal_contributors(self, data: Dict) -> str:
        """Format contributor report for terminal."""
        lines = []
        lines.append("👥 Top Contributors")
        lines.append("─" * 50)

        contributors = data.get("contributors", [])
        total = max(self.stats["total_lines"], 1)

        for i, c in enumerate(contributors, 1):
            name = c["name"]
            lines_count = c["lines"]
            files_count = c["files"]
            pct = c["percentage"]
            bar_len = int(pct / 2)
            bar = "█" * bar_len + "░" * (25 - bar_len)
            lines.append(f"  #{i} {name}")
            lines.append(f"     {lines_count:,} lines ({pct:.1f}%) | "
                         f"{files_count} files")
            lines.append(f"     {bar}")
            lines.append("")

        return "\n".join(lines)

    def _format_terminal_aging(self, aging_data: Dict, threshold_days: int) -> str:
        """Format aging report for terminal."""
        lines = []
        lines.append(self._terminal_header(
            f"Code Aging Report (threshold: {threshold_days} days)"))
        lines.append("")

        summary = aging_data.get("summary", {})
        lines.append("📊 Summary")
        lines.append("─" * 50)
        lines.append(f"  📄 Total Files:          {summary.get('total_files', 0):,}")
        lines.append(f"  📝 Total Lines:          {summary.get('total_lines', 0):,}")
        lines.append(f"  🏚️  Legacy Files:         {summary.get('legacy_files', 0):,}")
        lines.append(f"  🏚️  Legacy Lines:         {summary.get('legacy_lines', 0):,}")
        pct = summary.get('legacy_percentage', 0)
        lines.append(f"  📈 Legacy Percentage:    {pct:.1f}%")
        lines.append("")

        # Age distribution
        lines.append("📅 Age Distribution")
        lines.append("─" * 50)
        for bucket, info in aging_data.get("age_distribution", {}).items():
            count = info["lines"]
            pct_b = info["percentage"]
            bar_len = int(pct_b / 2)
            bar = "█" * bar_len + "░" * (25 - bar_len)
            lines.append(f"  {bucket:<20} {bar} {pct_b:.1f}% ({count:,} lines)")
        lines.append("")

        # Top legacy files
        legacy_files = aging_data.get("top_legacy_files", [])
        if legacy_files:
            lines.append("🏗️  Top Legacy Files (most aging code)")
            lines.append("─" * 50)
            for f in legacy_files[:15]:
                lines.append(f"  📄 {f['filepath']}")
                lines.append(f"     {f['legacy_lines']:,}/{f['total_lines']:,} lines "
                             f"({f['legacy_percentage']:.1f}%) | "
                             f"avg age: {f['avg_age_days']}d")

        return "\n".join(lines)

    def _format_terminal_health(self, health_data: Dict) -> str:
        """Format health report for terminal."""
        lines = []
        lines.append(self._terminal_header("Team Collaboration Health Report"))
        lines.append("")

        overall = health_data.get("overall", {})
        score = overall.get("total", 0)
        grade = overall.get("grade", "N/A")
        lines.append(f"  🏆 Overall Health Score: {score}/100 (Grade: {grade})")
        lines.append("")

        # Score breakdown
        lines.append("📊 Score Breakdown")
        lines.append("─" * 50)
        breakdown = overall.get("breakdown", {})
        labels = {
            "author_diversity": ("👥 Author Diversity", 25),
            "bus_factor": ("🚌 Bus Factor", 25),
            "ownership": ("📊 Ownership Balance", 25),
            "freshness": ("🌱 Code Freshness", 25)
        }
        for key, (label, max_score) in labels.items():
            val = breakdown.get(key, 0)
            bar_len = int(val / max_score * 20)
            bar = "█" * bar_len + "░" * (20 - bar_len)
            lines.append(f"  {label:<25} {bar} {val}/{max_score}")
        lines.append("")

        # Recommendations
        recommendations = health_data.get("recommendations", [])
        if recommendations:
            lines.append("💡 Recommendations")
            lines.append("─" * 50)
            for rec in recommendations:
                icon = "🟢" if rec["severity"] == "good" else \
                       "🟡" if rec["severity"] == "warning" else "🔴"
                lines.append(f"  {icon} {rec['message']}")

        # Risk files
        risk_files = health_data.get("risk_files", [])
        if risk_files:
            lines.append("")
            lines.append("⚠️  High-Risk Files (low bus factor)")
            lines.append("─" * 50)
            for f in risk_files[:10]:
                lines.append(f"  📄 {f['filepath']} — bus factor: {f['bus_factor']}")

        return "\n".join(lines)

    # ── HTML Reports ──────────────────────────────────────────────────

    def _generate_html(self) -> str:
        """Generate HTML report."""
        s = self.stats
        collab = s.get("collaboration_score", {})
        grade = collab.get("grade", "N/A")
        total_score = collab.get("total", 0)

        # Build contributor rows
        contrib_rows = ""
        total = max(s["total_lines"], 1)
        for i, (name, count) in enumerate(list(s["author_lines"].items())[:20], 1):
            pct = count / total * 100
            files = s["author_files"].get(name, 0)
            contrib_rows += f"""
            <tr>
                <td>{i}</td>
                <td>{self._html_escape(name)}</td>
                <td>{count:,}</td>
                <td>{pct:.1f}%</td>
                <td>{files}</td>
                <td>
                    <div class="bar-container">
                        <div class="bar" style="width: {min(pct, 100)}%"></div>
                    </div>
                </td>
            </tr>"""

        # Build language rows
        lang_rows = ""
        for lang, count in list(s["language_distribution"].items())[:15]:
            pct = count / total * 100
            lang_rows += f"""
            <tr>
                <td>{self._html_escape(lang)}</td>
                <td>{count:,}</td>
                <td>{pct:.1f}%</td>
                <td>
                    <div class="bar-container">
                        <div class="bar" style="width: {min(pct, 100)}%"></div>
                    </div>
                </td>
            </tr>"""

        # Build file rows
        file_rows = ""
        sorted_files = sorted(self.result.file_results,
                              key=lambda f: f.stats["total_lines"], reverse=True)
        for fr in sorted_files[:30]:
            fs = fr.stats
            file_rows += f"""
            <tr>
                <td class="file-path">{self._html_escape(fr.filepath)}</td>
                <td>{fs['total_lines']:,}</td>
                <td>{fs['unique_authors']}</td>
                <td>{fs['bus_factor']}</td>
                <td>{fs['avg_age_days']}d</td>
            </tr>"""

        # Score bars
        score_bars = ""
        labels = {
            "author_diversity": "Author Diversity",
            "bus_factor": "Bus Factor",
            "ownership": "Ownership Balance",
            "freshness": "Code Freshness"
        }
        for key, label in labels.items():
            val = collab.get("breakdown", {}).get(key, 0)
            score_bars += f"""
            <div class="score-item">
                <div class="score-label">{label}</div>
                <div class="bar-container">
                    <div class="bar score-bar" style="width: {val / 25 * 100}%"></div>
                </div>
                <div class="score-value">{val}/25</div>
            </div>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitBlame-Pilot Report - {self._html_escape(os.path.basename(s['repo_path']))}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0d1117; color: #c9d1d9; line-height: 1.6;
            padding: 2rem; max-width: 1200px; margin: 0 auto;
        }}
        .header {{
            text-align: center; padding: 2rem; margin-bottom: 2rem;
            background: linear-gradient(135deg, #161b22, #21262d);
            border-radius: 12px; border: 1px solid #30363d;
        }}
        .header h1 {{ color: #58a6ff; font-size: 1.8rem; margin-bottom: 0.5rem; }}
        .header .subtitle {{ color: #8b949e; }}
        .header .date {{ color: #8b949e; font-size: 0.85rem; margin-top: 0.5rem; }}
        .score-card {{
            display: flex; align-items: center; justify-content: center;
            gap: 2rem; padding: 1.5rem; margin-bottom: 2rem;
            background: #161b22; border-radius: 12px; border: 1px solid #30363d;
        }}
        .score-circle {{
            width: 100px; height: 100px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            font-size: 2rem; font-weight: bold;
            border: 4px solid #58a6ff; color: #58a6ff;
        }}
        .score-grade {{ font-size: 1.5rem; color: #58a6ff; }}
        .section {{
            background: #161b22; border-radius: 12px;
            border: 1px solid #30363d; padding: 1.5rem; margin-bottom: 1.5rem;
        }}
        .section h2 {{
            color: #58a6ff; font-size: 1.2rem; margin-bottom: 1rem;
            padding-bottom: 0.5rem; border-bottom: 1px solid #30363d;
        }}
        .stats-grid {{
            display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
        }}
        .stat-item {{
            background: #0d1117; padding: 1rem; border-radius: 8px;
            border: 1px solid #21262d;
        }}
        .stat-item .label {{ color: #8b949e; font-size: 0.85rem; }}
        .stat-item .value {{ color: #f0f6fc; font-size: 1.5rem; font-weight: bold; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 0.75rem; text-align: left; border-bottom: 1px solid #21262d; }}
        th {{ color: #8b949e; font-weight: 600; font-size: 0.85rem; text-transform: uppercase; }}
        .file-path {{ font-family: monospace; font-size: 0.85rem; color: #79c0ff; }}
        .bar-container {{
            background: #21262d; border-radius: 4px; height: 8px;
            overflow: hidden; min-width: 100px;
        }}
        .bar {{
            height: 100%; background: linear-gradient(90deg, #58a6ff, #388bfd);
            border-radius: 4px; transition: width 0.3s;
        }}
        .score-bar {{ background: linear-gradient(90deg, #3fb950, #2ea043); }}
        .score-item {{
            display: flex; align-items: center; gap: 1rem; margin-bottom: 0.75rem;
        }}
        .score-label {{ width: 160px; color: #c9d1d9; font-size: 0.9rem; }}
        .score-value {{ width: 60px; text-align: right; color: #8b949e; font-size: 0.9rem; }}
        .footer {{ text-align: center; padding: 2rem; color: #484f58; font-size: 0.85rem; }}
        @media (max-width: 768px) {{
            body {{ padding: 1rem; }}
            .stats-grid {{ grid-template-columns: 1fr 1fr; }}
            .score-card {{ flex-direction: column; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 GitBlame-Pilot Report</h1>
        <div class="subtitle">{self._html_escape(s['repo_path'])}</div>
        <div class="date">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Analysis time: {s['analysis_time']}s</div>
    </div>

    <div class="score-card">
        <div class="score-circle">{total_score}</div>
        <div>
            <div class="score-grade">Grade: {grade}</div>
            <div style="color: #8b949e; font-size: 0.9rem;">Team Collaboration Health</div>
        </div>
        <div style="flex: 1; max-width: 400px;">
            {score_bars}
        </div>
    </div>

    <div class="section">
        <h2>📊 Repository Overview</h2>
        <div class="stats-grid">
            <div class="stat-item">
                <div class="label">Total Files</div>
                <div class="value">{s['total_files']:,}</div>
            </div>
            <div class="stat-item">
                <div class="label">Total Lines</div>
                <div class="value">{s['total_lines']:,}</div>
            </div>
            <div class="stat-item">
                <div class="label">Code Lines</div>
                <div class="value">{s['total_code_lines']:,}</div>
            </div>
            <div class="stat-item">
                <div class="label">Contributors</div>
                <div class="value">{s['unique_authors']}</div>
            </div>
            <div class="stat-item">
                <div class="label">Commits</div>
                <div class="value">{s['unique_commits']:,}</div>
            </div>
            <div class="stat-item">
                <div class="label">Bus Factor</div>
                <div class="value">{s['bus_factor']}</div>
            </div>
            <div class="stat-item">
                <div class="label">Avg Code Age</div>
                <div class="value">{s['avg_age_days']}d</div>
            </div>
            <div class="stat-item">
                <div class="label">Ownership HHI</div>
                <div class="value">{s['ownership_hhi']}</div>
            </div>
        </div>
    </div>

    <div class="section">
        <h2>👥 Top Contributors</h2>
        <table>
            <thead><tr><th>#</th><th>Author</th><th>Lines</th><th>%</th><th>Files</th><th></th></tr></thead>
            <tbody>{contrib_rows}</tbody>
        </table>
    </div>

    <div class="section">
        <h2>🌐 Language Distribution</h2>
        <table>
            <thead><tr><th>Language</th><th>Lines</th><th>%</th><th></th></tr></thead>
            <tbody>{lang_rows}</tbody>
        </table>
    </div>

    <div class="section">
        <h2>📁 Top Files</h2>
        <table>
            <thead><tr><th>File</th><th>Lines</th><th>Authors</th><th>Bus Factor</th><th>Avg Age</th></tr></thead>
            <tbody>{file_rows}</tbody>
        </table>
    </div>

    <div class="footer">
        Generated by GitBlame-Pilot v1.0.0 | {datetime.now().strftime('%Y-%m-%d')}
    </div>
</body>
</html>"""
        return html

    def _generate_aging_html(self, aging_data: Dict, threshold_days: int) -> str:
        """Generate HTML aging report."""
        summary = aging_data.get("summary", {})
        dist = aging_data.get("age_distribution", {})

        dist_bars = ""
        for bucket, info in dist.items():
            pct = info["percentage"]
            dist_bars += f"""
            <div class="dist-item">
                <div class="dist-label">{bucket}</div>
                <div class="bar-container"><div class="bar" style="width: {min(pct, 100)}%"></div></div>
                <div class="dist-value">{pct:.1f}% ({info['lines']:,} lines)</div>
            </div>"""

        legacy_rows = ""
        for f in aging_data.get("top_legacy_files", [])[:20]:
            legacy_rows += f"""
            <tr>
                <td class="file-path">{self._html_escape(f['filepath'])}</td>
                <td>{f['total_lines']:,}</td>
                <td>{f['legacy_lines']:,}</td>
                <td>{f['legacy_percentage']:.1f}%</td>
                <td>{f['avg_age_days']}d</td>
            </tr>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Code Aging Report - {self._html_escape(os.path.basename(self.stats['repo_path']))}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: #0d1117; color: #c9d1d9; padding: 2rem; max-width: 1200px; margin: 0 auto; }}
        .header {{ text-align: center; padding: 2rem; margin-bottom: 2rem;
            background: linear-gradient(135deg, #161b22, #21262d); border-radius: 12px; border: 1px solid #30363d; }}
        .header h1 {{ color: #f0883e; font-size: 1.8rem; }}
        .section {{ background: #161b22; border-radius: 12px; border: 1px solid #30363d; padding: 1.5rem; margin-bottom: 1.5rem; }}
        .section h2 {{ color: #f0883e; font-size: 1.2rem; margin-bottom: 1rem; padding-bottom: 0.5rem; border-bottom: 1px solid #30363d; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 1rem; }}
        .stat-item {{ background: #0d1117; padding: 1rem; border-radius: 8px; border: 1px solid #21262d; }}
        .stat-item .label {{ color: #8b949e; font-size: 0.85rem; }}
        .stat-item .value {{ color: #f0f6fc; font-size: 1.5rem; font-weight: bold; }}
        .dist-item {{ display: flex; align-items: center; gap: 1rem; margin-bottom: 0.5rem; }}
        .dist-label {{ width: 160px; color: #c9d1d9; }}
        .dist-value {{ width: 200px; text-align: right; color: #8b949e; font-size: 0.85rem; }}
        .bar-container {{ background: #21262d; border-radius: 4px; height: 8px; overflow: hidden; flex: 1; }}
        .bar {{ height: 100%; background: linear-gradient(90deg, #f0883e, #d29922); border-radius: 4px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 0.75rem; text-align: left; border-bottom: 1px solid #21262d; }}
        th {{ color: #8b949e; font-weight: 600; font-size: 0.85rem; text-transform: uppercase; }}
        .file-path {{ font-family: monospace; font-size: 0.85rem; color: #79c0ff; }}
        .footer {{ text-align: center; padding: 2rem; color: #484f58; font-size: 0.85rem; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📅 Code Aging Report</h1>
        <div style="color: #8b949e;">Threshold: {threshold_days} days | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
    </div>
    <div class="section">
        <h2>📊 Summary</h2>
        <div class="stats-grid">
            <div class="stat-item"><div class="label">Total Files</div><div class="value">{summary.get('total_files', 0):,}</div></div>
            <div class="stat-item"><div class="label">Total Lines</div><div class="value">{summary.get('total_lines', 0):,}</div></div>
            <div class="stat-item"><div class="label">Legacy Files</div><div class="value">{summary.get('legacy_files', 0):,}</div></div>
            <div class="stat-item"><div class="label">Legacy Lines</div><div class="value">{summary.get('legacy_lines', 0):,}</div></div>
            <div class="stat-item"><div class="label">Legacy %</div><div class="value">{summary.get('legacy_percentage', 0):.1f}%</div></div>
        </div>
    </div>
    <div class="section">
        <h2>📅 Age Distribution</h2>
        {dist_bars}
    </div>
    <div class="section">
        <h2>🏗️ Top Legacy Files</h2>
        <table>
            <thead><tr><th>File</th><th>Total Lines</th><th>Legacy Lines</th><th>Legacy %</th><th>Avg Age</th></tr></thead>
            <tbody>{legacy_rows}</tbody>
        </table>
    </div>
    <div class="footer">Generated by GitBlame-Pilot v1.0.0</div>
</body>
</html>"""
        return html

    # ── JSON Report ───────────────────────────────────────────────────

    def _generate_json(self) -> str:
        """Generate JSON report."""
        return json.dumps(self.result.to_dict(), indent=2, ensure_ascii=False)

    # ── Markdown Report ───────────────────────────────────────────────

    def _generate_markdown(self) -> str:
        """Generate Markdown report."""
        s = self.stats
        collab = s.get("collaboration_score", {})
        grade = collab.get("grade", "N/A")
        total_score = collab.get("total", 0)
        total = max(s["total_lines"], 1)

        lines = []
        lines.append("# 🔍 GitBlame-Pilot Analysis Report")
        lines.append("")
        lines.append(f"**Repository:** `{s['repo_path']}`")
        lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Analysis Time:** {s['analysis_time']}s")
        lines.append("")

        # Overview
        lines.append("## 📊 Repository Overview")
        lines.append("")
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| 📄 Total Files | {s['total_files']:,} |")
        lines.append(f"| 📝 Total Lines | {s['total_lines']:,} |")
        lines.append(f"| 💻 Code Lines | {s['total_code_lines']:,} |")
        lines.append(f"| 💬 Comment Lines | {s['total_comment_lines']:,} |")
        lines.append(f"| 👥 Contributors | {s['unique_authors']} |")
        lines.append(f"| 📋 Commits | {s['unique_commits']:,} |")
        lines.append(f"| 🚌 Bus Factor | {s['bus_factor']} |")
        lines.append(f"| 📅 Avg Code Age | {s['avg_age_days']} days |")
        lines.append(f"| 🏆 Health Score | {total_score}/100 ({grade}) |")
        lines.append("")

        # Language distribution
        lines.append("## 🌐 Language Distribution")
        lines.append("")
        lines.append("| Language | Lines | Percentage |")
        lines.append("|----------|-------|------------|")
        for lang, count in list(s["language_distribution"].items())[:15]:
            pct = count / total * 100
            lines.append(f"| {lang} | {count:,} | {pct:.1f}% |")
        lines.append("")

        # Contributors
        lines.append("## 👥 Top Contributors")
        lines.append("")
        lines.append("| # | Author | Lines | % | Files |")
        lines.append("|---|--------|-------|---|-------|")
        for i, (name, count) in enumerate(list(s["author_lines"].items())[:20], 1):
            pct = count / total * 100
            files = s["author_files"].get(name, 0)
            lines.append(f"| {i} | {name} | {count:,} | {pct:.1f}% | {files} |")
        lines.append("")

        # Top files
        lines.append("## 📁 Top Files")
        lines.append("")
        lines.append("| File | Lines | Authors | Bus Factor | Avg Age |")
        lines.append("|------|-------|---------|------------|---------|")
        sorted_files = sorted(self.result.file_results,
                              key=lambda f: f.stats["total_lines"], reverse=True)
        for fr in sorted_files[:20]:
            fs = fr.stats
            lines.append(f"| `{fr.filepath}` | {fs['total_lines']:,} | "
                         f"{fs['unique_authors']} | {fs['bus_factor']} | {fs['avg_age_days']}d |")
        lines.append("")

        lines.append("---")
        lines.append("*Generated by [GitBlame-Pilot](https://github.com/gitstq/GitBlame-Pilot) v1.0.0*")

        return "\n".join(lines)

    # ── Data Collection Helpers ───────────────────────────────────────

    def _collect_contributor_data(self, top_n: int) -> Dict:
        """Collect contributor statistics."""
        s = self.stats
        total = max(s["total_lines"], 1)
        contributors = []

        for name, count in list(s["author_lines"].items())[:top_n]:
            contributors.append({
                "name": name,
                "lines": count,
                "files": s["author_files"].get(name, 0),
                "percentage": round(count / total * 100, 1)
            })

        return {
            "total_contributors": s["unique_authors"],
            "contributors": contributors
        }

    def _collect_aging_data(self, threshold_days: int) -> Dict:
        """Collect code aging data."""
        total_lines = 0
        total_files = 0
        legacy_lines = 0
        legacy_files = 0

        # Age buckets
        buckets = {
            "< 7 days": {"min": 0, "max": 7, "lines": 0},
            "7-30 days": {"min": 7, "max": 30, "lines": 0},
            "30-90 days": {"min": 30, "max": 90, "lines": 0},
            "90-180 days": {"min": 90, "max": 180, "lines": 0},
            "180-365 days": {"min": 180, "max": 365, "lines": 0},
            "1-2 years": {"min": 365, "max": 730, "lines": 0},
            "> 2 years": {"min": 730, "max": 99999, "lines": 0}
        }

        legacy_file_list = []

        for fr in self.result.file_results:
            fs = fr.stats
            total_files += 1
            total_lines += fs["total_lines"]

            file_legacy_lines = 0
            for line in fr.lines:
                age = line.age_days
                for bucket_name, bucket_range in buckets.items():
                    if bucket_range["min"] <= age < bucket_range["max"]:
                        buckets[bucket_name]["lines"] += 1
                        break
                if age >= threshold_days:
                    file_legacy_lines += 1

            if file_legacy_lines > 0:
                legacy_files += 1
                legacy_lines += file_legacy_lines
                legacy_file_list.append({
                    "filepath": fr.filepath,
                    "total_lines": fs["total_lines"],
                    "legacy_lines": file_legacy_lines,
                    "legacy_percentage": round(
                        file_legacy_lines / max(fs["total_lines"], 1) * 100, 1),
                    "avg_age_days": fs["avg_age_days"]
                })

        legacy_file_list.sort(key=lambda x: x["legacy_lines"], reverse=True)

        # Build age distribution with percentages
        age_dist = {}
        for name, data in buckets.items():
            age_dist[name] = {
                "lines": data["lines"],
                "percentage": round(data["lines"] / max(total_lines, 1) * 100, 1)
            }

        return {
            "summary": {
                "total_files": total_files,
                "total_lines": total_lines,
                "legacy_files": legacy_files,
                "legacy_lines": legacy_lines,
                "legacy_percentage": round(
                    legacy_lines / max(total_lines, 1) * 100, 1),
                "threshold_days": threshold_days
            },
            "age_distribution": age_dist,
            "top_legacy_files": legacy_file_list
        }

    def _collect_health_data(self) -> Dict:
        """Collect team collaboration health data."""
        s = self.stats
        collab = s.get("collaboration_score", {})
        breakdown = collab.get("breakdown", {})

        recommendations = []

        # Author diversity
        if s["unique_authors"] <= 1:
            recommendations.append({
                "severity": "critical",
                "message": "Only 1 contributor detected. Consider knowledge sharing and pair programming."
            })
        elif s["unique_authors"] <= 2:
            recommendations.append({
                "severity": "warning",
                "message": f"Only {s['unique_authors']} contributors. Team growth recommended."
            })
        else:
            recommendations.append({
                "severity": "good",
                "message": f"Good contributor diversity with {s['unique_authors']} team members."
            })

        # Bus factor
        if s["bus_factor"] == 1:
            recommendations.append({
                "severity": "critical",
                "message": "Bus factor is 1! A single person departure would critically impact the project."
            })
        elif s["bus_factor"] == 2:
            recommendations.append({
                "severity": "warning",
                "message": "Bus factor is 2. Consider cross-training to reduce single-point-of-failure risk."
            })
        else:
            recommendations.append({
                "severity": "good",
                "message": f"Bus factor of {s['bus_factor']} provides reasonable knowledge redundancy."
            })

        # Ownership
        hhi = s.get("ownership_hhi", 0)
        if hhi > 0.8:
            recommendations.append({
                "severity": "warning",
                "message": "Code ownership is highly concentrated. Consider distributing responsibilities."
            })
        else:
            recommendations.append({
                "severity": "good",
                "message": "Code ownership is well distributed across the team."
            })

        # Freshness
        avg_age = s.get("avg_age_days", 0)
        if avg_age > 365:
            recommendations.append({
                "severity": "warning",
                "message": f"Average code age is {avg_age} days. Consider refactoring old code."
            })
        else:
            recommendations.append({
                "severity": "good",
                "message": f"Code is relatively fresh (avg {avg_age} days)."
            })

        # Risk files (bus factor = 1)
        risk_files = []
        for fr in self.result.file_results:
            fs = fr.stats
            if fs["bus_factor"] == 1 and fs["total_lines"] > 50:
                risk_files.append({
                    "filepath": fr.filepath,
                    "total_lines": fs["total_lines"],
                    "bus_factor": 1,
                    "owner": list(fs["author_lines"].keys())[0] if fs["author_lines"] else "Unknown"
                })

        risk_files.sort(key=lambda x: x["total_lines"], reverse=True)

        return {
            "overall": collab,
            "recommendations": recommendations,
            "risk_files": risk_files
        }

    # ── Utility Methods ──────────────────────────────────────────────

    @staticmethod
    def _parse_threshold(threshold: str) -> int:
        """Parse threshold string to days."""
        match = re.match(r"^(\d+)\s*(d|days?|m|months?|y|years?)$", threshold.lower())
        if not match:
            try:
                return int(threshold)
            except ValueError:
                return 180

        value = int(match.group(1))
        unit = match.group(2)[0]

        if unit == "d":
            return value
        elif unit == "m":
            return value * 30
        elif unit == "y":
            return value * 365
        return value

    @staticmethod
    def _html_escape(text: str) -> str:
        """Escape HTML special characters."""
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(
            ">", "&gt;").replace('"', "&quot;").replace("'", "&#39;")
