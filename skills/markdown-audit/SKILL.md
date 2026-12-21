---
name: markdown-audit
description: Audits Markdown repositories and documentation folders against numbering, naming, README and AGENTS coverage, navigation, link and anchor integrity, and hygiene standards. Use when reviewing documentation structure or organizing repo docs. Do not use for evaluating prose wording (use articulation-review) or refactoring text content (use cognitive-clarity-refactor).
---

# Markdown Repository Audit

Audit repository folder structure, numbering, `README.md`/`AGENTS.md` coverage, link and heading-anchor integrity, and anti-drift hygiene without modifying files until approved. Run the bundled verifier first, inspect every finding, and output a prioritized remediation plan.

---

## 1. Audit Scope & Exclusions

- **Target Scope:** All project directories, subdirectories, and Markdown files (`*.md`).
- **Excluded Paths:** Tool-owned hidden directories (`.git/`, `.github/`, `.githooks/`, `.vscode/`, `.idea/`), build outputs, dependency caches (`node_modules/`, `__pycache__/`, `.venv/`, `dist/`, `build/`), and generated directories (`.generated/`).
- **Precedence:** Explicit repository rules in local `AGENTS.md` files take precedence over defaults when documented as intentional exceptions.

---

## 2. Structural Standards Reference

Evaluate target repositories against these structural standards:

### 1. Predictable Numbering & Naming

- **Unconditional Ten-Step Numbering:**
  - All project directories, subdirectories, and curated Markdown files use a three-digit numeric prefix in increments of ten (`010-`, `020-`, `030-`) followed by lowercase kebab-case (for example, `010-docs/`, `010-docs/010-plan.md`, `090-tests/`).
  - Reserve `020-` through `080-` for domain, source, or content folders so governance stays at `010-docs/` and verification stays at `090-tests/`.
- **Exact Unnumbered Exceptions:**
  - `README.md` and `AGENTS.md` are the only unnumbered Markdown files inside directories and at root.
  - Root holds only `README.md`, `AGENTS.md`, package/build manifests, and tool config; never stray domain Markdown files.
  - Hidden tool directories (`.git/`, `.github/`, `.githooks/`) and inner language-import directories solely where a compiler or runtime forbids leading digits or hyphens (nested inside a numbered parent such as `020-src/`) remain unnumbered by tool necessity.
- **Ten-Step Decision IDs:**
  - Architectural Decision Records use ten-step identifiers (`ADR-010`, `ADR-020`, `ADR-030`) so related decisions insert cleanly without renumbering.

### 2. Directory `README.md` & `AGENTS.md` Coverage

- **Universal Pairing:**
  - Every directory and subdirectory contains both `README.md` (DRY index and navigation) and `AGENTS.md` (local scope guard and rules extending its parent).
- **Directory `README.md` Structure:**
  - Purpose: declare folder scope concisely without duplicating child prose.
  - Start Here: identify the primary entry point when files have a reading order.
  - Contents: clickable relative links to `AGENTS.md` plus every file and subfolder with a one-line summary.
  - Navigation: clickable relative links to parent and related hubs.
- **Root `README.md` Requirements:**
  - Overall purpose, scope boundaries (`Owned` vs. `Out of Scope` when non-obvious), `Start Here` links reaching key docs and verification in at most two clicks, and a linked map of top-level directories.

### 3. Link, Anchor & Hygiene Integrity

- **Portable Relative Links:** Use portable relative Markdown links exclusively inside repository docs (`[Plan](../010-docs/010-plan.md)`).
- **Target & `#heading` Anchor Verification:** Confirm every relative file path, image reference, intra-file `#anchor`, and cross-file `path/file.md#anchor` resolves to an existing file and GitHub-style heading slug (ignoring links inside fenced code blocks and inline code).
- **URL Hygiene:** Flag search-engine or grounding redirect proxy URLs (`vertexaisearch.cloud.google.com`, `google.com/url`, `bing.com/ck`) and require direct canonical primary URLs.
- **Residue & Freshness Hygiene:** Flag unresolved review markers (`[UNVERIFIED]`, `[LOOKOUT`) and manual `Last verified:` headers in living documents (freshness belongs in Git commit messages).
- **Asset Alt-Text:** Include descriptive alt text for every informative image or diagram.

---

## 3. Automated Verification Helper

Run the bundled Python 3 verifier first before doing manual inspection. Resolve `<skill_dir>` relative to this `SKILL.md` (`skills/markdown-audit` in this checkout, or `markdown-audit` inside the installed skills directory):

```bash
python3 <skill_dir>/scripts/verify-repo.py <repo_root>
```

- **Prerequisites:** Python 3.9+ standard library only (zero downloads, zero external packages).
- **Optional Flags:**
  - `--allow-unnumbered <relpath>` (repeatable): Exempt an explicitly documented tool- or compiler-mandated directory path (for example, `--allow-unnumbered 020-src/my_pkg`).
  - `--skip-agents-check`: Skip mandatory per-folder `AGENTS.md` check only when auditing a third-party repository whose own rules omit per-folder `AGENTS.md`.
- **Exit Codes:** `0` = all checks passed (0 errors); `1` = one or more structural, link, anchor, or hygiene violations found; `2` = invalid invocation or missing target directory.
- **Side Effects:** Read-only; creates no temporary files.

---

## 4. Four-Phase Audit Protocol

### Phase 1: Run Automated Verifier & Inventory

- Run `scripts/verify-repo.py <repo_root>` and record its exact output and file count.
- Inspect local `AGENTS.md` conventions and inventory assets/images.

### Phase 2: Build the Repository Map

- Construct a tree showing numeric sequence, `README.md`/`AGENTS.md` coverage, orphaned files, and navigation relationships.

### Phase 3: Audit Against Standards

- Combine automated findings with manual checks (DRY README quality, two-click cold-start navigation from root `README.md`, descriptive alt-text, and `ADR-010` present-tense hygiene).

### Phase 4: Present Audit & Correction Plan

Use this structured deliverable:

```markdown
# Markdown Repository Audit

## Scope & Repository Map

[Visual tree of current files]

## Compliance Summary

- **Automated Verifier:** [Command, exit code, file count, error count]
- **Compliant:** [List compliant areas]
- **Needs Attention:** [List areas with violations]
- **Justified Exceptions:** [List documented exceptions]

## Findings

| Priority | Path | Finding | Standard | Proposed Change |
| -------- | ---- | ------- | -------- | --------------- |

## Rename & Move Map (if applicable)

| Current Path | Proposed Path | Reason | Affected Links |
| ------------ | ------------- | ------ | -------------- |

## Sequenced Correction Plan

1. [Dependency-aware action step]

## Verification Plan

- [Re-run `verify-repo.py` and confirm 0 errors]
```

---

## 5. Two-Phase Execution Gate

- **Lens Boundary:** `markdown-audit` is strictly a non-destructive inspection lens. It never executes repository scaffolding, creates missing code manifests, or modifies non-documentation files. If foundational files are missing, record them in the findings table as gaps.
- **Callee Mode:** When invoked by a parent workflow, return the verifier output and findings table directly without pausing for an interactive user approval prompt. The calling workflow decides which remediations to apply.
- **Phase 1 Output:** Conclude with the audit report and correction plan.
- **Phase 2 Implementation:** Perform actual file moves, renames, and link updates **only after the user explicitly approves** the correction plan.
- When applying approved changes:
  1. Apply renames and moves in dependency order.
  2. Update all affected relative links and anchors in the same atomic operation.
  3. Re-run `scripts/verify-repo.py` and confirm exit code `0`.
