#!/usr/bin/env python3
"""
GitBlame-Pilot - Unit Tests
"""

import unittest
import os
import sys
import tempfile
import subprocess

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gitblame_pilot.analyzer import (
    BlameLine, FileBlameResult, RepoBlameResult,
    BlameAnalyzer, _calculate_collaboration_score
)
from gitblame_pilot.report import ReportGenerator


class TestBlameLine(unittest.TestCase):
    """Test BlameLine model."""

    def test_creation(self):
        line = BlameLine(
            commit_hash="a" * 40, author="Test Author",
            author_mail="test@example.com", author_time="1700000000",
            author_tz="+0800", committer="Test Author",
            committer_mail="test@example.com", committer_time="1700000000",
            committer_tz="+0800", summary="Test commit",
            line_number=1, content="print('hello')"
        )
        self.assertEqual(line.author, "Test Author")
        self.assertEqual(line.line_number, 1)
        self.assertEqual(len(line.commit_hash), 40)

    def test_to_dict(self):
        line = BlameLine(
            commit_hash="a" * 40, author="Test",
            author_mail="t@t.com", author_time="1700000000",
            author_tz="+0800", committer="Test",
            committer_mail="t@t.com", committer_time="1700000000",
            committer_tz="+0800", summary="Test",
            line_number=1, content="code"
        )
        d = line.to_dict()
        self.assertIn("commit", d)
        self.assertIn("author", d)
        self.assertIn("age_days", d)
        self.assertEqual(d["line"], 1)


class TestFileBlameResult(unittest.TestCase):
    """Test FileBlameResult model."""

    def _make_lines(self, count=10, author="Author1"):
        lines = []
        for i in range(count):
            lines.append(BlameLine(
                commit_hash="a" * 40, author=author,
                author_mail="a@a.com", author_time=str(1700000000 + i * 86400),
                author_tz="+0800", committer=author,
                committer_mail="a@a.com", committer_time=str(1700000000 + i * 86400),
                committer_tz="+0800", summary=f"Commit {i}",
                line_number=i + 1, content=f"line {i}"
            ))
        return lines

    def test_total_lines(self):
        lines = self._make_lines(20)
        result = FileBlameResult("test.py", lines)
        self.assertEqual(result.total_lines, 20)

    def test_stats(self):
        lines = self._make_lines(10, "Author1")
        result = FileBlameResult("test.py", lines)
        stats = result.stats
        self.assertEqual(stats["total_lines"], 10)
        self.assertEqual(stats["unique_authors"], 1)
        self.assertIn("Author1", stats["author_lines"])

    def test_multiple_authors(self):
        lines = []
        for i in range(5):
            lines.append(BlameLine(
                commit_hash="a" * 40, author="Alice",
                author_mail="a@a.com", author_time=str(1700000000),
                author_tz="+0800", committer="Alice",
                committer_mail="a@a.com", committer_time=str(1700000000),
                committer_tz="+0800", summary="A",
                line_number=i + 1, content=f"line {i}"
            ))
        for i in range(5):
            lines.append(BlameLine(
                commit_hash="b" * 40, author="Bob",
                author_mail="b@b.com", author_time=str(1700000000),
                author_tz="+0800", committer="Bob",
                committer_mail="b@b.com", committer_time=str(1700000000),
                committer_tz="+0800", summary="B",
                line_number=i + 6, content=f"line {i + 5}"
            ))
        result = FileBlameResult("test.py", lines)
        stats = result.stats
        self.assertEqual(stats["unique_authors"], 2)
        self.assertEqual(stats["bus_factor"], 1)  # Alice has 50% = 5/10

    def test_to_dict(self):
        lines = self._make_lines(5)
        result = FileBlameResult("test.py", lines)
        d = result.to_dict()
        self.assertEqual(d["filepath"], "test.py")
        self.assertIn("stats", d)
        self.assertIn("lines", d)


class TestRepoBlameResult(unittest.TestCase):
    """Test RepoBlameResult model."""

    def test_empty_result(self):
        result = RepoBlameResult("/tmp/test", [], 0.1)
        self.assertEqual(result.total_files, 0)
        self.assertEqual(result.total_lines, 0)

    def test_with_files(self):
        lines_a = [BlameLine(
            commit_hash="a" * 40, author="Alice",
            author_mail="a@a.com", author_time=str(1700000000),
            author_tz="+0800", committer="Alice",
            committer_mail="a@a.com", committer_time=str(1700000000),
            committer_tz="+0800", summary="A",
            line_number=1, content="code"
        )]
        fr = FileBlameResult("a.py", lines_a)
        result = RepoBlameResult("/tmp/test", [fr], 0.5)
        self.assertEqual(result.total_files, 1)
        self.assertEqual(result.total_lines, 1)
        stats = result.stats
        self.assertEqual(stats["unique_authors"], 1)


class TestCollaborationScore(unittest.TestCase):
    """Test collaboration score calculation."""

    def test_single_author(self):
        score = _calculate_collaboration_score(
            unique_authors=1, total_files=10, total_lines=1000,
            bus_factor=1, hhi=1.0, avg_bus_factor=1.0, avg_age=30
        )
        self.assertIn("total", score)
        self.assertIn("grade", score)
        self.assertIn("breakdown", score)
        self.assertLessEqual(score["total"], 100)

    def test_healthy_team(self):
        score = _calculate_collaboration_score(
            unique_authors=10, total_files=50, total_lines=10000,
            bus_factor=4, hhi=0.15, avg_bus_factor=3.5, avg_age=20
        )
        self.assertGreaterEqual(score["total"], 80)

    def test_grade_assignment(self):
        score_low = _calculate_collaboration_score(1, 1, 100, 1, 1.0, 1, 500)
        self.assertIn(score_low["grade"], ["C", "D"])

        score_high = _calculate_collaboration_score(15, 100, 50000, 5, 0.1, 4, 10)
        self.assertIn(score_high["grade"], ["A", "A+"])


class TestReportGenerator(unittest.TestCase):
    """Test ReportGenerator."""

    def setUp(self):
        lines = [
            BlameLine(
                commit_hash="a" * 40, author="Alice",
                author_mail="a@a.com", author_time=str(1700000000),
                author_tz="+0800", committer="Alice",
                committer_mail="a@a.com", committer_time=str(1700000000),
                committer_tz="+0800", summary="Initial",
                line_number=1, content="# Header"
            ),
            BlameLine(
                commit_hash="b" * 40, author="Bob",
                author_mail="b@b.com", author_time=str(1700001000),
                author_tz="+0800", committer="Bob",
                committer_mail="b@b.com", committer_time=str(1700001000),
                committer_tz="+0800", summary="Add feature",
                line_number=2, content="print('hello')"
            )
        ]
        fr = FileBlameResult("test.py", lines)
        self.result = RepoBlameResult("/tmp/test", [fr], 0.1)
        self.reporter = ReportGenerator(self.result)

    def test_generate_terminal(self):
        output = self.reporter.generate("terminal")
        self.assertIn("GitBlame-Pilot", output)
        self.assertIn("Alice", output)
        self.assertIn("Bob", output)

    def test_generate_html(self):
        output = self.reporter.generate("html")
        self.assertIn("<!DOCTYPE html>", output)
        self.assertIn("GitBlame-Pilot", output)
        self.assertIn("</html>", output)

    def test_generate_json(self):
        output = self.reporter.generate("json")
        import json
        data = json.loads(output)
        self.assertIn("repo_stats", data)
        self.assertIn("files", data)

    def test_generate_markdown(self):
        output = self.reporter.generate("markdown")
        self.assertIn("# 🔍 GitBlame-Pilot", output)
        self.assertIn("Alice", output)

    def test_generate_stats(self):
        output = self.reporter.generate_stats("terminal")
        self.assertIn("Repository Overview", output)

    def test_generate_stats_json(self):
        output = self.reporter.generate_stats("json")
        import json
        data = json.loads(output)
        self.assertIn("total_files", data)

    def test_generate_aging_report(self):
        output = self.reporter.generate_aging_report("180d", "terminal")
        self.assertIn("Code Aging", output)

    def test_generate_contributors_report(self):
        output = self.reporter.generate_contributors_report(10, "terminal")
        self.assertIn("Contributors", output)

    def test_generate_health_report(self):
        output = self.reporter.generate_health_report("terminal")
        self.assertIn("Health", output)

    def test_parse_threshold(self):
        self.assertEqual(ReportGenerator._parse_threshold("30d"), 30)
        self.assertEqual(ReportGenerator._parse_threshold("6m"), 180)
        self.assertEqual(ReportGenerator._parse_threshold("1y"), 365)
        self.assertEqual(ReportGenerator._parse_threshold("90"), 90)

    def test_html_escape(self):
        self.assertEqual(ReportGenerator._html_escape("<script>"), "&lt;script&gt;")


class TestBlameAnalyzerIntegration(unittest.TestCase):
    """Integration tests for BlameAnalyzer (requires git repo)."""

    @classmethod
    def setUpClass(cls):
        """Create a temporary git repo for testing."""
        cls.tmpdir = tempfile.mkdtemp()
        subprocess.run(["git", "init"], cwd=cls.tmpdir, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@test.com"],
                       cwd=cls.tmpdir, capture_output=True)
        subprocess.run(["git", "config", "user.name", "Test"],
                       cwd=cls.tmpdir, capture_output=True)

        # Create test files
        test_file = os.path.join(cls.tmpdir, "test.py")
        with open(test_file, "w") as f:
            f.write("# First commit\nprint('hello')\n")

        subprocess.run(["git", "add", "."], cwd=cls.tmpdir, capture_output=True)
        subprocess.run(["git", "commit", "-m", "Initial"],
                       cwd=cls.tmpdir, capture_output=True)

        # Second commit
        with open(test_file, "a") as f:
            f.write("# Second commit\nprint('world')\n")

        subprocess.run(["git", "add", "."], cwd=cls.tmpdir, capture_output=True)
        subprocess.run(["git", "commit", "-m", "Second", "--date", "2025-01-01"],
                       cwd=cls.tmpdir, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        import shutil
        shutil.rmtree(cls.tmpdir, ignore_errors=True)

    def test_is_git_repo(self):
        analyzer = BlameAnalyzer(repo_path=self.tmpdir)
        self.assertTrue(analyzer._is_git_repo())

    def test_list_files(self):
        analyzer = BlameAnalyzer(repo_path=self.tmpdir)
        files = analyzer._list_files()
        self.assertIn("test.py", files)

    def test_analyze(self):
        analyzer = BlameAnalyzer(repo_path=self.tmpdir)
        result = analyzer.analyze()
        self.assertEqual(result.total_files, 1)
        self.assertGreater(result.total_lines, 0)
        stats = result.stats
        self.assertGreater(stats["unique_commits"], 0)

    def test_analyze_with_exclude(self):
        analyzer = BlameAnalyzer(repo_path=self.tmpdir, exclude_patterns=["*.py"])
        files = analyzer._list_files()
        self.assertNotIn("test.py", files)


if __name__ == "__main__":
    unittest.main()
