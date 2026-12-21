---
name: repo-evergreen-sync
description: Synchronizes the entire repository after coding changes, resolving systemic drift across code, contracts, documentation, and tests. Analyzes session diff and conversation intent, enforces Google-style module prefacing and "Why, Not What" comment standards, audits ripple impacts, adapts test suites via test-strategist, updates clear documentation, verifies regressions, and hands Git finalization to commit-scribe. Use immediately after implementing, editing, or refactoring code. Do not use for initial exploratory coding or standalone documentation audits without recent codebase modifications.
---

# Evergreen Repository Synchronization Engine

Follow this protocol immediately after a coding session to inspect recent functional changes, audit systemic ripple effects across the entire codebase, adapt tests, update documentation, and hand the reconciled state to commit-scribe for Git finalization. Eliminate drift between code and documentation before closing a development task.

---

## 1. Code Commenting & Documentation Standards

Apply these standards across all code and documentation modified or created during synchronization:

### Google-Style File Prefacing & Docstring Standards

- **Top-Level Module Docstrings:** Every source code file (`*.py`, `*.ts`, `*.go`, `*.rs`, etc.) must begin with a top-level module docstring/header explaining:
  - **Single-Line Summary:** Concise definition of the module's core responsibility.
  - **Architectural Purpose ("Why It Exists"):** Why this file exists, what system role it fulfills, and how it collaborates with sibling components.
  - **Approach & Invariants:** High-level algorithmic approach, key invariants, and domain constraints.
- **Function & Class Docstrings (Google Style):**
  - Imperative summary line describing the operational contract.
  - Detail block describing non-obvious design assumptions, edge cases, or side effects.
  - Structured sections: `Args:` / `@param`, `Returns:` / `@returns`, `Raises:` / `@throws`.
  - **Accurate Docstrings:** Parameter names, types, defaults, and return signatures match the runtime code exactly.

### Strict "Why, Not What" Commenting Standard

- **The Purpose & Approach Invariant:** Code syntax already demonstrates _what_ happens and _how_ it executes. Comments must exclusively capture the _why_ (the underlying intent, business logic, algorithmic approach, performance trade-off, or architectural invariant).
- **Trivial Syntax Echo Purge:** Remove comments that merely narrate visible syntax mechanics (e.g., `# loop over items`, `// return true`, `count += 1  # increment count`).
- **Residue Purge:** Delete commented-out legacy code blocks completely, delete temporary debug statements (`console.log`, `print`, `debugger`), and delete scratchpad notes.

### Living Documentation & Plain-Language Standards

- **Active Present-Tense Invariant:** Living files (`*.md`, source code, configs, schemas) must describe current operational state. Route changelog notes, source verification dates, and version deltas to Git commit messages; never add manual `Last verified:` banners.
- **Plain Language & Anti-Slop Articulation:** Use selected STE100 and Google developer-documentation principles: one main idea per active, present-tense, right-branching sentence (actor and action first, caveats after, explicit causal links, varied length with most sentences under 25 words; split tangles instead of dropping qualifiers), direct verbs over nominalizations, clear references, ≤3-word noun stacks, consistent terms, American English spelling (unless quoting verbatim legal/external sources), and definitions at first use. Choose concrete verbs and measurable claims over corporate or AI filler: write `use` rather than `utilize`, `to` rather than `in order to`, and state the exact guarantee instead of vague praise (`robust`, `seamless`), while keeping any word carrying an exact technical meaning in its field. State points directly without rhetorical framing: cut setup sentences ("with this we can...", "looks simple on paper"), negation-contrast formulas ("not just X, but Y", "isn't X; it's Y"), ornamental metaphors, and em-dash interrupters. Keep negation for literal factual boundaries. Preserve technical vocabulary and uncertainty. Treat a Gunning Fog aim near 10 as an informal diagnostic; do not claim a measured score or full compliance without assessment.
- **Artifact-Specific Structure:** For substantial explanations, introduce the whole subject and main relationships before deepening mechanisms and detail. Use progressive-documentation if available; these local rules also suffice. Choose paragraphs, steps, lists, and tables for the task. Use cognitive-clarity-refactor only when the artifact needs its scannable bullet hierarchy. Keep procedures executable and required templates intact.
- **Single Source of Truth:** Establish canonical documentation in one location and link to it using portable relative Markdown links.

---

## 2. Six-Phase Synchronization Protocol

Execute the following six phases sequentially:

### Phase 1: Ingest Session Context & Git Diff

Anchor the synchronization pass to the active session delta:

- **Extract Session Intent:** Review conversation history to understand _why_ code was added, modified, or removed, what requirements were satisfied, and what design choices were approved.
- **Inspect the Git Diff:** Run `git diff HEAD`, inspect unstaged/staged modifications, and identify all touched files, exported symbols, CLI arguments, and configuration keys.
- **Audit Code Comments & Docstrings (Code Changes Only):** On all source code files touched in the session, enforce Section 1 standards (module headers, Google-style docstrings, "Why, Not What" comments, and dead-code removal). When a session modifies only Markdown or documentation repositories, skip code-docstring checks and audit documentation invariants directly in Phase 2.

### Phase 2: Systemic Ripple & Test Audit

Perform a deep, diligent audit pass across the entire repository to uncover cascading drift:

- **Surface A: Code Consumers & Interface Contracts:**
  - Trace all imports, call sites, exported types, parameter signatures, and return values affected by the change.
  - Identify calling code, helper utilities, or sibling modules that require updates to maintain architectural parity.
- **Surface B: Documentation, Governance, Derived Views & Navigation:**
  - Check root `README.md`, directory-level `README.md` indexes, `AGENTS.md` files along touched paths, `010-docs/010-plan.md`, and `010-docs/020-decisions.md` (including `Revisit when` triggers).
  - Verify that derived views (such as stakeholder briefs, handouts, or explainers) remain synchronized with canonical content and leak zero internal governance IDs (`ADR-`, internal rule IDs) or internal architecture jargon (`canonical`, `derived`, `grounding`) into external-facing prose.
  - Verify that newly added, renamed, or deleted files, tools, rules, or skills are registered in parent manifests and documentation navigation tables, and that no manual `Last verified:` banners remain.
  - Activate markdown-audit on the touched documents, scoped to link, anchor, numbering, and index integrity. It returns a findings table; apply the fixes in Phase 4. Without it, check each relative link and heading anchor by hand.
- **Surface C: Test Portfolio Audit via test-strategist skill:**
  - Activate the test-strategist skill to evaluate existing test suites against modified functionality.
  - Identify broken assertions, obsolete test cases that need pruning, and newly introduced code paths or edge cases that lack coverage.
  - Determine the concrete testing actions required (new test cases, updated fixtures, or harness adaptations).

### Phase 3: Atomic Drift Ledger & Synchronization Plan

Construct a structured **Atomic Drift Ledger** (`D001`, `D002`, ...) detailing all identified discrepancies:

| Drift ID | Surface | Affected Component  | Drift Description                                  | Required Resolution                       |
| :------- | :------ | :------------------ | :------------------------------------------------- | :---------------------------------------- |
| `D001`   | Docs    | `README.md`         | Skill table missing newly added command            | Add entry and update total skill count    |
| `D002`   | Tests   | `tests/test_api.py` | Signature change breaks legacy parameter assertion | Adapt test fixture to new signature       |
| `D003`   | Code    | `src/client.ts`     | Consumer calls removed optional argument           | Align client method call with updated API |

Surface the synchronization plan clearly to the user before proceeding: outline what is currently drifting, which files need updates, and what tests will be adapted.

### Phase 4: Execute Synchronization Updates

Apply all required modifications across the repository:

- **Code & Contract Updates:** Update affected consumers, wrappers, configuration schemas, and environment variable references conforming to Section 1 commenting standards.
- **Test Suite Updates:** Implement, adapt, or prune test cases as strategized in Phase 2.
- **Documentation Refactoring:** Update affected documentation, parent tables, and operational runbooks using the plain-language and artifact-specific rules in Section 1.

### Phase 5: Automated Verification & Regression Testing

Verify that the synchronization pass introduced zero regressions:

- Execute the repository test suite and verification runners (e.g., `<repo_root>/scripts/verify.sh`, `npm test`, or `pytest` from the repository root).
- Audit the change set against the **Pre-Commit Verification Checklist (Section 3)**.
- Confirm:
  - 100% of tests pass with 0 errors or unexpected skips.
  - 0 broken relative Markdown links exist.
  - 0 Prettier formatting errors remain.

### Phase 6: Commit & Upstream Sync via commit-scribe skill

Hand the verified change set to commit-scribe, together with the user's Git instructions in their own words. commit-scribe decides whether to stage, commit, or push, and writes the commit message.

- Activate the commit-scribe skill with the list of reconciled files and a one-line statement of the drift that was resolved.
- Report back to the user with commit-scribe's result (level used, hash, files, pushed or not), plus the test verification results.

---

Required dependencies are test-strategist for the test audit and commit-scribe for Git finalization. If either is unavailable, complete the other steps and report the affected step as not performed. Structural writing skills and markdown-audit are optional; Section 1 and a manual link check are the fallbacks.

## 3. Pre-Commit Verification Checklist

Before completing execution, confirm that all items are satisfied:

### Code & Comments (When Source Code Changed)

- [ ] Top-level Google-style module docstring present on every touched or created source code file.
- [ ] Class and function docstrings follow Google style with accurate parameters and return types.
- [ ] All comments explain why; none restates syntax.
- [ ] No dead code, temporary debug statements, or scratchpad files remain.

### Documentation, Governance & Navigation

- [ ] All updated docs, plans, and decisions describe the current state in active present tense with zero manual `Last verified:` banners.
- [ ] Derived views and standalone briefs match canonical content and leak zero internal IDs (`ADR-`, rule IDs) or internal jargon into external-facing prose.
- [ ] `010-docs/020-decisions.md` `Revisit when` triggers and `010-docs/010-plan.md` remain current.
- [ ] Document structure matches its purpose; explanatory layers add understanding, and procedures remain executable.
- [ ] The first sentence under each heading adds information beyond the heading.
- [ ] Parent `README.md` manifests and root documentation index newly created or modified files.
- [ ] All relative Markdown links and `#heading` anchors resolve to valid targets.

### Contracts & Tests

- [ ] CLI flags, schemas, configurations, and environment variables align across code, docs, and tests.
- [ ] Test suites adapted and passing with 0 errors via project verification runners (e.g., `<repo_root>/scripts/verify.sh` or local test runner).
- [ ] Prettier formatting verified with 0 warnings or syntax errors.
- [ ] Git finalization went through commit-scribe with the user's Git instructions.
