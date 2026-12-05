#!/usr/bin/env python3
"""Verify Markdown repository numbering, paired indexes, links, anchors, and hygiene.

This standalone verifier enforces the structural standards of the ``markdown-audit``
skill without external dependencies or temporary files. It checks ten-step numeric
naming, mandatory ``README.md`` and ``AGENTS.md`` coverage per directory, relative
file and GitHub-style heading-anchor resolution, search-redirect URL bans, and
unresolved review residue or manual freshness headers.

Exit codes:
    0: All checks passed with zero errors.
    1: One or more structural, link, anchor, or hygiene violations found.
    2: Invalid arguments or missing target directory.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    ".github",
    ".githooks",
    ".vscode",
    ".idea",
    ".venv",
    ".generated",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
}

NUMBERED_DIR_RE = re.compile(r"^\d{3}-[a-z0-9-]+$")
NUMBERED_MD_RE = re.compile(r"^\d{3}-[a-z0-9-]+\.md$")
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCED_RE = re.compile(r"(?m)^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
REDIRECT_HOST_RE = re.compile(
    r"(?:^https?://(?:www\.)?(?:vertexaisearch\.cloud\.google\.com/|google\.com/url\b|bing\.com/ck\b))",
    re.I,
)
LAST_VERIFIED_RE = re.compile(r"(?im)^\s*(?:\*\*)?Last verified\s*:")


def strip_code(md_text: str) -> str:
    """Remove fenced and inline code spans so examples do not trigger link or marker checks.

    Args:
        md_text: Raw Markdown document text.

    Returns:
        Markdown text with fenced blocks and inline code spans replaced by empty strings.
    """
    return INLINE_CODE_RE.sub("", FENCED_RE.sub("", md_text))


def heading_slugs(md_text: str) -> set[str]:
    """Compute GitHub-compatible heading anchor slugs for a Markdown document.

    Fenced blocks are stripped first so shell comments starting with ``#`` are not
    misread as Markdown headings. Duplicate headings receive ``-1``, ``-2`` suffixes
    matching GitHub's anchor generator.

    Args:
        md_text: Raw Markdown document text.

    Returns:
        Set of valid anchor slugs (without leading ``#``).
    """
    text = FENCED_RE.sub("", md_text)
    counts: dict[str, int] = {}
    slugs: set[str] = set()
    for match in re.finditer(r"^#{1,6}\s+(.+?)\s*$", text, flags=re.M):
        raw = match.group(1).strip().lower()
        # Unwrap inline Markdown links and emphasis before slugifying.
        raw = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw)
        raw = re.sub(r"[`*_~]", "", raw)
        slug = re.sub(r"[^a-z0-9 -]", "", raw).replace(" ", "-")
        idx = counts.get(slug, 0)
        counts[slug] = idx + 1
        slugs.add(slug if idx == 0 else f"{slug}-{idx}")
    return slugs


def verify_repo(
    root: Path,
    allow_unnumbered: set[str] | None = None,
    skip_agents_check: bool = False,
) -> tuple[int, list[str]]:
    """Audit a repository tree against markdown-audit structural and hygiene rules.

    Args:
        root: Repository root directory to inspect.
        allow_unnumbered: Relative POSIX paths exempted from ``NNN-kebab-case`` folder checks.
        skip_agents_check: When True, omit mandatory per-directory ``AGENTS.md`` checks.

    Returns:
        Tuple of ``(markdown_file_count, error_messages)``.
    """
    exempt = {p.strip("/") for p in (allow_unnumbered or set()) if p.strip("/")}
    errors: list[str] = []
    all_md: list[Path] = []
    required_files = ("README.md",) if skip_agents_check else ("README.md", "AGENTS.md")

    # 1. Root hygiene: only README.md and AGENTS.md allowed as Markdown at root.
    for entry in sorted(root.iterdir()):
        if entry.is_file() and entry.suffix == ".md" and entry.name not in {"README.md", "AGENTS.md"}:
            errors.append(f"Stray root markdown file: {entry.name}")

    # 2. Directory numbering, required index/instruction files, and Markdown file naming.
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS and not d.startswith("."))
        dpath = Path(dirpath)
        rel_dir = "" if dpath == root else dpath.relative_to(root).as_posix()

        if rel_dir and rel_dir not in exempt and not NUMBERED_DIR_RE.match(dpath.name):
            errors.append(f"Directory not numbered NNN-kebab-case: {rel_dir}")

        for req in required_files:
            if req not in filenames:
                location = rel_dir or "."
                errors.append(f"Missing {req} in {location}")

        for fn in sorted(filenames):
            if not fn.endswith(".md"):
                continue
            fp = dpath / fn
            all_md.append(fp)
            if dpath != root and fn not in {"README.md", "AGENTS.md"}:
                if not NUMBERED_MD_RE.match(fn):
                    errors.append(f"Markdown file not numbered NNN-kebab-case.md: {fp.relative_to(root).as_posix()}")

    slug_cache = {fp.resolve(): heading_slugs(fp.read_text(encoding="utf-8")) for fp in all_md}

    # 3. Relative link + anchor integrity, URL hygiene, and residue/freshness guards.
    for fp in all_md:
        rel_fp = fp.relative_to(root).as_posix()
        text = fp.read_text(encoding="utf-8")
        prose = strip_code(text)

        for _, target in LINK_RE.findall(prose):
            if target.startswith(("http://", "https://")):
                if REDIRECT_HOST_RE.match(target):
                    errors.append(f"Search redirect URL found in {rel_fp}: {target}")
                continue
            if target.startswith(("mailto:", "tel:")):
                continue
            if target.startswith("#"):
                anchor = target[1:]
                if anchor not in slug_cache[fp.resolve()]:
                    errors.append(f"Broken intra-file anchor in {rel_fp}: #{anchor}")
                continue
            rel_target, _, anchor = target.partition("#")
            resolved = (fp.parent / rel_target).resolve()
            if not resolved.exists():
                errors.append(f"Broken relative link in {rel_fp}: ({target})")
            elif anchor and resolved in slug_cache and anchor not in slug_cache[resolved]:
                errors.append(f"Broken target anchor in {rel_fp}: ({target})")

        for marker in ("[UNVERIFIED]", "[LOOKOUT"):
            if marker in prose:
                errors.append(f"Unresolved review marker '{marker}' in {rel_fp}")

        if LAST_VERIFIED_RE.search(prose):
            errors.append(f"Deprecated 'Last verified:' header found in {rel_fp} (rely on Git history)")

    return len(all_md), errors


def main(argv: list[str] | None = None) -> int:
    """Parse CLI arguments, run repository verification, and report findings."""
    parser = argparse.ArgumentParser(
        description="Verify Markdown repository numbering, README/AGENTS pairing, links, anchors, and hygiene."
    )
    parser.add_argument("repo_root", nargs="?", default=".", help="Path to repository root (default: current directory)")
    parser.add_argument(
        "--allow-unnumbered",
        action="append",
        default=[],
        help="Relative directory path exempted from NNN-kebab-case numbering (repeatable)",
    )
    parser.add_argument(
        "--skip-agents-check",
        action="store_true",
        help="Skip mandatory per-directory AGENTS.md check for third-party repos",
    )
    args = parser.parse_args(argv)

    root = Path(args.repo_root).resolve()
    if not root.is_dir():
        print(f"ERROR: Target directory does not exist: {args.repo_root}", file=sys.stderr)
        return 2

    count, errors = verify_repo(
        root=root,
        allow_unnumbered=set(args.allow_unnumbered),
        skip_agents_check=args.skip_agents_check,
    )
    if errors:
        print(f"VERIFICATION FAILED ({count} markdown files checked, {len(errors)} errors):")
        for err in errors:
            print(f" - {err}")
        return 1

    print(f"VERIFICATION PASSED ({count} markdown files checked, 0 errors).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
