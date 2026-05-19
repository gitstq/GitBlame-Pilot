#!/usr/bin/env python3
"""
GitBlame-Pilot - Core Blame Analyzer
核心Git Blame分析引擎 - 解析git blame输出，构建代码归属数据模型
"""

import os
import subprocess
import re
import fnmatch
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Optional, Tuple, Any


class BlameLine:
    """Represents a single blamed line of code."""

    def __init__(self, commit_hash: str, author: str, author_mail: str,
                 author_time: str, author_tz: str, committer: str,
                 committer_mail: str, committer_time: str, committer_tz: str,
                 summary: str, line_number: int, content: str,
                 original_line_number: int = 0, filename: str = ""):
        self.commit_hash = commit_hash
        self.author = author
        self.author_mail = author_mail
        self.author_time = author_time
        self.author_tz = author_tz
        self.committer = committer
        self.committer_mail = committer_mail
        self.committer_time = committer_time
        self.committer_tz = committer_tz
        self.summary = summary
        self.line_number = line_number
        self.content = content
        self.original_line_number = original_line_number
        self.filename = filename

    @property
    def author_datetime(self) -> datetime:
        """Parse author time to datetime object."""
        try:
            return datetime.fromtimestamp(int(self.author_time))
        except (ValueError, TypeError):
            return datetime.now()

    @property
    def age_days(self) -> int:
        """Calculate age of this line in days."""
        try:
            delta = datetime.now() - self.author_datetime
            return delta.days
        except Exception:
            return 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "commit": self.commit_hash[:12],
            "author": self.author,
            "author_email": self.author_mail,
            "date": self.author_datetime.isoformat(),
            "age_days": self.age_days,
            "summary": self.summary,
            "line": self.line_number,
            "content": self.content.rstrip()
        }


class FileBlameResult:
    """Blame analysis result for a single file."""

    def __init__(self, filepath: str, lines: List[BlameLine]):
        self.filepath = filepath
        self.lines = lines
        self._stats_cache = None

    @property
    def total_lines(self) -> int:
        return len(self.lines)

    @property
    def stats(self) -> Dict[str, Any]:
        """Calculate file-level statistics."""
        if self._stats_cache is not None:
            return self._stats_cache

        author_lines = defaultdict(int)
        author_commits = set()
        date_lines = defaultdict(int)
        total_age = 0
        empty_lines = 0
        comment_lines = 0

        for line in self.lines:
            content = line.content.strip()
            author_lines[line.author] += 1
            author_commits.add((line.author, line.commit_hash))

            # Group by month
            month_key = line.author_datetime.strftime("%Y-%m")
            date_lines[month_key] += 1

            total_age += line.age_days

            if not content:
                empty_lines += 1
            elif content.startswith(("#", "//", "/*", "*", "'''", '"""', "--", ";")):
                comment_lines += 1

        code_lines = self.total_lines - empty_lines - comment_lines

        # Bus factor: minimum number of authors that own >50% of code
        sorted_authors = sorted(author_lines.items(), key=lambda x: x[1], reverse=True)
        cumulative = 0
        bus_factor = 0
        for author, count in sorted_authors:
            cumulative += count
            bus_factor += 1
            if cumulative >= self.total_lines * 0.5:
                break

        self._stats_cache = {
            "filepath": self.filepath,
            "total_lines": self.total_lines,
            "code_lines": code_lines,
            "comment_lines": comment_lines,
            "empty_lines": empty_lines,
            "unique_authors": len(author_lines),
            "unique_commits": len(author_commits),
            "author_lines": dict(author_lines),
            "bus_factor": bus_factor,
            "avg_age_days": round(total_age / max(self.total_lines, 1), 1),
            "oldest_line_age": max((l.age_days for l in self.lines), default=0),
            "newest_line_age": min((l.age_days for l in self.lines), default=0),
            "monthly_activity": dict(date_lines)
        }
        return self._stats_cache

    def to_dict(self) -> Dict[str, Any]:
        return {
            "filepath": self.filepath,
            "stats": self.stats,
            "lines": [l.to_dict() for l in self.lines]
        }


class RepoBlameResult:
    """Blame analysis result for the entire repository/directory."""

    def __init__(self, repo_path: str, file_results: List[FileBlameResult],
                 analysis_time: float = 0):
        self.repo_path = repo_path
        self.file_results = file_results
        self.analysis_time = analysis_time
        self._stats_cache = None

    @property
    def total_files(self) -> int:
        return len(self.file_results)

    @property
    def total_lines(self) -> int:
        return sum(f.total_lines for f in self.file_results)

    @property
    def stats(self) -> Dict[str, Any]:
        """Calculate repository-level statistics."""
        if self._stats_cache is not None:
            return self._stats_cache

        author_lines = defaultdict(int)
        author_files = defaultdict(set)
        author_commits = set()
        language_lines = defaultdict(int)
        total_age = 0
        total_code_lines = 0
        total_comment_lines = 0
        total_empty_lines = 0
        file_ages = []
        bus_factors = []

        for fr in self.file_results:
            fs = fr.stats
            for author, count in fs["author_lines"].items():
                author_lines[author] += count
                author_files[author].add(fr.filepath)

            for line in fr.lines:
                author_commits.add((line.author, line.commit_hash))
                total_age += line.age_days

            total_code_lines += fs["code_lines"]
            total_comment_lines += fs["comment_lines"]
            total_empty_lines += fs["empty_lines"]
            file_ages.append(fs["avg_age_days"])
            bus_factors.append(fs["bus_factor"])

            # Detect language from extension
            ext = os.path.splitext(fr.filepath)[1].lower()
            lang_map = {
                ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
                ".jsx": "JSX", ".tsx": "TSX", ".go": "Go", ".rs": "Rust",
                ".java": "Java", ".kt": "Kotlin", ".swift": "Swift",
                ".c": "C", ".cpp": "C++", ".h": "C/C++ Header",
                ".cs": "C#", ".rb": "Ruby", ".php": "PHP",
                ".html": "HTML", ".css": "CSS", ".scss": "SCSS",
                ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell",
                ".sql": "SQL", ".r": "R", ".lua": "Lua",
                ".dart": "Dart", ".vue": "Vue", ".svelte": "Svelte",
                ".md": "Markdown", ".json": "JSON", ".yaml": "YAML",
                ".yml": "YAML", ".toml": "TOML", ".xml": "XML",
                ".proto": "Protocol Buffers", ".graphql": "GraphQL",
                ".tf": "HCL", ".dockerfile": "Dockerfile"
            }
            lang = lang_map.get(ext, ext.lstrip(".") if ext else "Other")
            language_lines[lang] += fs["total_lines"]

        # Top contributors
        sorted_authors = sorted(author_lines.items(), key=lambda x: x[1], reverse=True)

        # Bus factor for repo
        cumulative = 0
        repo_bus_factor = 0
        for author, count in sorted_authors:
            cumulative += count
            repo_bus_factor += 1
            if cumulative >= self.total_lines * 0.5:
                break

        # Ownership concentration (HHI index)
        total = max(self.total_lines, 1)
        hhi = sum((count / total) ** 2 for _, count in sorted_authors)

        # Team collaboration score
        unique_authors = len(author_lines)
        collaboration_score = _calculate_collaboration_score(
            unique_authors=unique_authors,
            total_files=self.total_files,
            total_lines=self.total_lines,
            bus_factor=repo_bus_factor,
            hhi=hhi,
            avg_bus_factor=sum(bus_factors) / max(len(bus_factors), 1),
            avg_age=sum(file_ages) / max(len(file_ages), 1)
        )

        self._stats_cache = {
            "repo_path": self.repo_path,
            "total_files": self.total_files,
            "total_lines": self.total_lines,
            "total_code_lines": total_code_lines,
            "total_comment_lines": total_comment_lines,
            "total_empty_lines": total_empty_lines,
            "unique_authors": unique_authors,
            "unique_commits": len(author_commits),
            "bus_factor": repo_bus_factor,
            "avg_bus_factor": round(sum(bus_factors) / max(len(bus_factors), 1), 1),
            "ownership_hhi": round(hhi, 4),
            "collaboration_score": collaboration_score,
            "avg_age_days": round(total_age / max(self.total_lines, 1), 1),
            "author_lines": dict(sorted_authors),
            "author_files": {a: len(f) for a, f in author_files.items()},
            "language_distribution": dict(sorted(language_lines.items(),
                                                  key=lambda x: x[1], reverse=True)),
            "analysis_time": round(self.analysis_time, 2)
        }
        return self._stats_cache

    def to_dict(self) -> Dict[str, Any]:
        return {
            "repo_stats": self.stats,
            "files": [f.to_dict() for f in self.file_results]
        }


def _calculate_collaboration_score(unique_authors: int, total_files: int,
                                    total_lines: int, bus_factor: int,
                                    hhi: float, avg_bus_factor: float,
                                    avg_age: float) -> Dict[str, Any]:
    """Calculate team collaboration health score (0-100)."""
    scores = {}

    # Author diversity (0-25): more authors = healthier
    if unique_authors >= 10:
        scores["author_diversity"] = 25
    elif unique_authors >= 5:
        scores["author_diversity"] = 20
    elif unique_authors >= 3:
        scores["author_diversity"] = 15
    elif unique_authors >= 2:
        scores["author_diversity"] = 10
    else:
        scores["author_diversity"] = 5

    # Bus factor (0-25): higher = healthier
    if bus_factor >= 4:
        scores["bus_factor"] = 25
    elif bus_factor >= 3:
        scores["bus_factor"] = 20
    elif bus_factor >= 2:
        scores["bus_factor"] = 15
    else:
        scores["bus_factor"] = 5

    # Ownership distribution (0-25): lower HHI = healthier
    if hhi < 0.25:
        scores["ownership"] = 25
    elif hhi < 0.4:
        scores["ownership"] = 20
    elif hhi < 0.6:
        scores["ownership"] = 15
    elif hhi < 0.8:
        scores["ownership"] = 10
    else:
        scores["ownership"] = 5

    # Code freshness (0-25): newer code = healthier
    if avg_age < 30:
        scores["freshness"] = 25
    elif avg_age < 90:
        scores["freshness"] = 20
    elif avg_age < 180:
        scores["freshness"] = 15
    elif avg_age < 365:
        scores["freshness"] = 10
    else:
        scores["freshness"] = 5

    total_score = sum(scores.values())
    grade = "A+" if total_score >= 90 else "A" if total_score >= 80 else \
            "B+" if total_score >= 70 else "B" if total_score >= 60 else \
            "C+" if total_score >= 50 else "C" if total_score >= 40 else "D"

    return {
        "total": total_score,
        "grade": grade,
        "breakdown": scores
    }


class BlameAnalyzer:
    """Core blame analysis engine."""

    def __init__(self, repo_path: str = ".", exclude_patterns: List[str] = None,
                 include_patterns: List[str] = None, since: Optional[str] = None,
                 branch: Optional[str] = None, ignore_whitespace: bool = False,
                 verbose: bool = False):
        self.repo_path = os.path.abspath(repo_path)
        self.exclude_patterns = exclude_patterns or []
        self.include_patterns = include_patterns or []
        self.since = since
        self.branch = branch
        self.ignore_whitespace = ignore_whitespace
        self.verbose = verbose

        # Validate git repository
        if not self._is_git_repo():
            raise ValueError(f"Not a valid git repository: {self.repo_path}")

    def _is_git_repo(self) -> bool:
        """Check if the path is inside a git repository."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=self.repo_path, capture_output=True, text=True, timeout=10
            )
            return result.returncode == 0 and result.stdout.strip() == "true"
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def _get_git_root(self) -> str:
        """Get the git repository root path."""
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=self.repo_path, capture_output=True, text=True, timeout=10
        )
        return result.stdout.strip()

    def _list_files(self) -> List[str]:
        """List trackable files in the repository."""
        cmd = ["git", "ls-files"]
        if self.since:
            cmd.extend(["--", "."])
            # Filter by modification date using log
            log_result = subprocess.run(
                ["git", "log", "--since", self.since, "--name-only",
                 "--pretty=format:", "--diff-filter=ACM"],
                cwd=self.repo_path, capture_output=True, text=True, timeout=30
            )
            if log_result.returncode == 0:
                modified_files = set(log_result.stdout.strip().split("\n"))
                modified_files.discard("")
                ls_result = subprocess.run(
                    cmd, cwd=self.repo_path, capture_output=True, text=True, timeout=30
                )
                if ls_result.returncode == 0:
                    all_files = ls_result.stdout.strip().split("\n")
                    return [f for f in all_files if f in modified_files]

        result = subprocess.run(
            cmd, cwd=self.repo_path, capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            return []

        files = [f for f in result.stdout.strip().split("\n") if f]

        # Filter by include/exclude patterns
        if self.include_patterns:
            filtered = []
            for f in files:
                if any(fnmatch.fnmatch(f, p) or fnmatch.fnmatch(os.path.basename(f), p)
                       for p in self.include_patterns):
                    filtered.append(f)
            files = filtered

        if self.exclude_patterns:
            files = [
                f for f in files
                if not any(fnmatch.fnmatch(f, p) or fnmatch.fnmatch(os.path.basename(f), p)
                          for p in self.exclude_patterns)
            ]

        # Filter out binary files and very large files
        final_files = []
        for f in files:
            full_path = os.path.join(self.repo_path, f)
            if not os.path.exists(full_path):
                continue
            # Skip binary files
            try:
                with open(full_path, "r", encoding="utf-8", errors="ignore") as fh:
                    first_chunk = fh.read(8192)
                    if "\x00" in first_chunk:
                        continue
            except (IOError, OSError):
                continue
            final_files.append(f)

        return sorted(final_files)

    def _parse_blame_porcelain(self, output: str, filepath: str) -> List[BlameLine]:
        """Parse git blame --porcelain output."""
        raw_lines = output.split("\n")
        blame_lines = []
        i = 0

        while i < len(raw_lines):
            line = raw_lines[i]

            # Header line: hash orig_line result_line [num_lines_in_group]
            header_match = re.match(r"^([0-9a-f]{40}) (\d+) (\d+)", line)
            if not header_match:
                i += 1
                continue

            commit_hash = header_match.group(1)
            original_line = int(header_match.group(2))
            result_line = int(header_match.group(3))

            # Parse header fields until empty line
            author = ""
            author_mail = ""
            author_time = ""
            author_tz = ""
            committer = ""
            committer_mail = ""
            committer_time = ""
            committer_tz = ""
            summary = ""

            i += 1
            while i < len(raw_lines):
                field_line = raw_lines[i]
                if field_line == "":
                    # Empty line marks end of header, next line is content
                    i += 1
                    if i < len(raw_lines):
                        content = raw_lines[i]
                        blame_lines.append(BlameLine(
                            commit_hash=commit_hash,
                            author=author,
                            author_mail=author_mail,
                            author_time=author_time,
                            author_tz=author_tz,
                            committer=committer,
                            committer_mail=committer_mail,
                            committer_time=committer_time,
                            committer_tz=committer_tz,
                            summary=summary,
                            line_number=result_line,
                            content=content,
                            original_line_number=original_line,
                            filename=filepath
                        ))
                    i += 1
                    break
                elif field_line.startswith("\t"):
                    # Content line (tab-prefixed) — some git versions skip empty line
                    content = field_line
                    blame_lines.append(BlameLine(
                        commit_hash=commit_hash,
                        author=author,
                        author_mail=author_mail,
                        author_time=author_time,
                        author_tz=author_tz,
                        committer=committer,
                        committer_mail=committer_mail,
                        committer_time=committer_time,
                        committer_tz=committer_tz,
                        summary=summary,
                        line_number=result_line,
                        content=content,
                        original_line_number=original_line,
                        filename=filepath
                    ))
                    i += 1
                    break
                elif field_line.startswith("author "):
                    author = field_line[7:]
                elif field_line.startswith("author-mail "):
                    author_mail = field_line[12:]
                elif field_line.startswith("author-time "):
                    author_time = field_line[12:]
                elif field_line.startswith("author-tz "):
                    author_tz = field_line[10:]
                elif field_line.startswith("committer "):
                    committer = field_line[11:]
                elif field_line.startswith("committer-mail "):
                    committer_mail = field_line[16:]
                elif field_line.startswith("committer-time "):
                    committer_time = field_line[16:]
                elif field_line.startswith("committer-tz "):
                    committer_tz = field_line[14:]
                elif field_line.startswith("summary "):
                    summary = field_line[8:]
                # Skip unknown fields: boundary, filename, previous, etc.
                i += 1

        return blame_lines

    def _blame_file(self, filepath: str) -> List[BlameLine]:
        """Run git blame on a single file."""
        cmd = ["git", "blame", "--porcelain"]
        if self.ignore_whitespace:
            cmd.append("-w")
        if self.since:
            cmd.extend(["--since", self.since])
        cmd.extend(["--", filepath])

        try:
            result = subprocess.run(
                cmd, cwd=self.repo_path, capture_output=True, text=True, timeout=60
            )
            if result.returncode != 0:
                if self.verbose:
                    print(f"   ⚠️  Skipped {filepath}: {result.stderr.strip()[:80]}")
                return []
            return self._parse_blame_porcelain(result.stdout, filepath)
        except subprocess.TimeoutExpired:
            if self.verbose:
                print(f"   ⏰  Timeout analyzing {filepath}")
            return []
        except Exception as e:
            if self.verbose:
                print(f"   ❌ Error analyzing {filepath}: {e}")
            return []

    def analyze(self) -> RepoBlameResult:
        """Run full blame analysis on the repository."""
        import time
        start_time = time.time()

        files = self._list_files()
        if not files:
            raise ValueError(f"No trackable files found in: {self.repo_path}")

        if self.verbose:
            print(f"   Found {len(files)} files to analyze")

        file_results = []
        for idx, filepath in enumerate(files):
            if self.verbose:
                print(f"   [{idx + 1}/{len(files)}] Analyzing {filepath}...", end="\r")

            blame_lines = self._blame_file(filepath)
            if blame_lines:
                file_results.append(FileBlameResult(filepath, blame_lines))

        if self.verbose:
            print(f"   [{' ' * 20}]", end="\r")  # Clear progress line
            print(f"   ✅ Analyzed {len(file_results)} files successfully")

        elapsed = time.time() - start_time
        return RepoBlameResult(self.repo_path, file_results, elapsed)
