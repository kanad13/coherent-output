"""Unit tests for the markdown-audit repository verifier helper.

Verifies that ``skills/markdown-audit/scripts/verify-repo.py`` passes compliant
numbered repositories and catches each defect class (root stray Markdown,
unnumbered directories/files, missing README/AGENTS, broken links and heading
anchors, search-redirect URLs, review markers, and manual freshness stamps).
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VERIFIER = REPO_ROOT / "skills" / "markdown-audit" / "scripts" / "verify-repo.py"


def build_valid_repo(root: Path) -> None:
    """Populate a minimal compliant numbered repository inside ``root``."""
    (root / "010-docs").mkdir()
    (root / "020-content").mkdir()
    (root / "090-tests").mkdir()

    (root / "README.md").write_text(
        "# Sample Repo\n\n"
        "- [Governance](010-docs/README.md)\n"
        "- [Content](020-content/README.md)\n"
        "- [Tests](090-tests/README.md)\n",
        encoding="utf-8",
    )
    (root / "AGENTS.md").write_text("# Root Instructions\n", encoding="utf-8")

    (root / "010-docs/README.md").write_text(
        "# Docs\n\n- [Plan](010-plan.md)\n- [Decisions](020-decisions.md#adr-010---sample-choice)\n",
        encoding="utf-8",
    )
    (root / "010-docs/AGENTS.md").write_text("# Docs Instructions\n", encoding="utf-8")
    (root / "010-docs/010-plan.md").write_text("# Active Plan\n\nGoal: Ship.\n", encoding="utf-8")
    (root / "010-docs/020-decisions.md").write_text(
        "# Decisions\n\n## ADR-010 - Sample Choice\n\nUse [Primary Doc](https://example.com/spec).\n",
        encoding="utf-8",
    )

    (root / "020-content/README.md").write_text(
        "# Content\n\n- [Guide](010-guide.md#overview)\n",
        encoding="utf-8",
    )
    (root / "020-content/AGENTS.md").write_text("# Content Instructions\n", encoding="utf-8")
    (root / "020-content/010-guide.md").write_text(
        "# Guide\n\n## Overview\n\nSee [Overview](#overview).\n\n"
        "```markdown\n[Broken Example](does-not-exist.md) [LOOKOUT: example]\n```\n\n"
        "Inline code `[Fake](missing.md)` and `Last verified: 2026-01-01` are ignored.\n",
        encoding="utf-8",
    )

    (root / "090-tests/README.md").write_text("# Verification\n", encoding="utf-8")
    (root / "090-tests/AGENTS.md").write_text("# Test Instructions\n", encoding="utf-8")


def run_verifier(*args: str) -> subprocess.CompletedProcess[str]:
    """Invoke ``verify-repo.py`` in a fresh Python subprocess."""
    return subprocess.run(
        [sys.executable, str(VERIFIER), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class VerifyRepoTests(unittest.TestCase):
    """Behavior and sabotage tests for ``verify-repo.py``."""

    def test_valid_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            result = run_verifier(str(root))
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
            self.assertIn("VERIFICATION PASSED", result.stdout)

    def test_missing_directory_exits_2(self) -> None:
        result = run_verifier("/nonexistent/path/for/markdown-audit-test")
        self.assertEqual(result.returncode, 2)

    def test_catches_stray_root_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            (root / "NOTES.md").write_text("# Stray\n", encoding="utf-8")
            result = run_verifier(str(root))
            self.assertEqual(result.returncode, 1)
            self.assertIn("Stray root markdown file: NOTES.md", result.stdout)

    def test_catches_unnumbered_dir_and_allows_explicit_exemption(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            pkg = root / "020-content" / "my_pkg"
            pkg.mkdir()
            (pkg / "README.md").write_text("# Pkg\n", encoding="utf-8")
            (pkg / "AGENTS.md").write_text("# Pkg rules\n", encoding="utf-8")

            failed = run_verifier(str(root))
            self.assertEqual(failed.returncode, 1)
            self.assertIn("Directory not numbered NNN-kebab-case: 020-content/my_pkg", failed.stdout)

            passed = run_verifier("--allow-unnumbered", "020-content/my_pkg", str(root))
            self.assertEqual(passed.returncode, 0, msg=passed.stdout)

    def test_catches_missing_agents_and_unnumbered_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            (root / "020-content/AGENTS.md").unlink()
            (root / "020-content/notes.md").write_text("# Unnumbered\n", encoding="utf-8")
            result = run_verifier(str(root))
            self.assertEqual(result.returncode, 1)
            self.assertIn("Missing AGENTS.md in 020-content", result.stdout)
            self.assertIn("Markdown file not numbered NNN-kebab-case.md: 020-content/notes.md", result.stdout)

    def test_catches_broken_links_and_heading_anchors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            (root / "020-content/010-guide.md").write_text(
                "# Guide\n\n"
                "[Missing File](../010-docs/999-missing.md)\n"
                "[Bad Intra](#does-not-exist)\n"
                "[Bad Target Anchor](../010-docs/020-decisions.md#wrong-slug)\n",
                encoding="utf-8",
            )
            result = run_verifier(str(root))
            self.assertEqual(result.returncode, 1)
            self.assertIn("Broken relative link", result.stdout)
            self.assertIn("Broken intra-file anchor", result.stdout)
            self.assertIn("Broken target anchor", result.stdout)

    def test_catches_redirect_urls_review_markers_and_last_verified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid_repo(root)
            (root / "020-content/010-guide.md").write_text(
                "# Guide\n\n"
                "Last verified: 2026-12-01\n\n"
                "[Proxy](https://vertexaisearch.cloud.google.com/grounding-api-redirect/abc)\n"
                "Needs check [UNVERIFIED] and [LOOKOUT: tighten wording].\n",
                encoding="utf-8",
            )
            result = run_verifier(str(root))
            self.assertEqual(result.returncode, 1)
            self.assertIn("Search redirect URL found", result.stdout)
            self.assertIn("Unresolved review marker '[UNVERIFIED]'", result.stdout)
            self.assertIn("Unresolved review marker '[LOOKOUT'", result.stdout)
            self.assertIn("Deprecated 'Last verified:' header found", result.stdout)


if __name__ == "__main__":
    unittest.main()
