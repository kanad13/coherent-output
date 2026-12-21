---
name: project-scaffolding
description: Brings a repository to the standard project layout, with the files a project keeps, where they live, how they are named and numbered, and what each contains, and fixes the deviations it finds. Use when starting a repository or repairing one mid-way, so that work can continue across sessions. Do not invoke for routine feature work, ordinary handoffs, or unrelated restructuring.
---

# Project Scaffolding

Bring any repository (new or mid-flight) to the standard numbered layout and governance templates below. Audit what exists, preserve working assets, and repair deviations so future agents can operate with zero prior context and verifiable guardrails.

## 1. The Standard Layout

```text
README.md              project purpose, scope boundaries, start-here links, map, setup/run
AGENTS.md              repository-wide operating rules, instruction hierarchy, and writing standard
010-docs/
├── README.md          governance folder index
├── AGENTS.md          rules for 010-plan.md and 020-decisions.md
├── 010-plan.md        active plan (strictly forward-looking)
└── 020-decisions.md   project context and active architectural decisions
020-<domain>/          numbered domain, source, or content folders (020- through 080- reserved)
├── README.md          DRY folder index and navigation
└── AGENTS.md          local scope guard, rules, and audience articulation anchor
090-tests/
├── README.md          verification strategy, workflow map, and executable checks
└── AGENTS.md          verification rules and completion gate
.gitignore             ignored artifacts and secrets
.env.example           environment variables the project reads (only if it reads any)
LICENSE                for a public repository
.github/workflows/     CI that runs the documented verification command
```

### Layout Invariants (Unconditional)

- **Always numbered in steps of ten:** Every project directory, subdirectory, and curated Markdown file uses a three-digit prefix in increments of ten (`010-`, `020-`, `030-`) followed by lowercase kebab-case. Keep governance at `010-docs/`, reserve `020-` through `080-` for domain, code, or content folders, and anchor verification at `090-tests/`.
- **Exact unnumbered exceptions:** Leave unnumbered ONLY `README.md`, `AGENTS.md`, root package/tool manifests (`package.json`, `pyproject.toml`, `.gitignore`, `.env.example`, `LICENSE`), tool-owned dot-directories (`.git/`, `.github/`, `.githooks/`), and inner language-import directories solely where a compiler or runtime forbids leading digits or hyphens (nested inside a numbered parent such as `020-src/`).
- **Root hygiene:** Root holds only `README.md`, `AGENTS.md`, manifests, and tool config. Never place stray domain Markdown files at root.
- **Paired `README.md` + `AGENTS.md` in every folder and subfolder:** Every directory and subdirectory carries both a local `README.md` (DRY index and navigation) and a local `AGENTS.md` (scope guard and local rules extending its parent).
- **Portable relative links:** Write every repository path in Markdown as a portable relative link (`[010-docs/010-plan.md](010-docs/010-plan.md)`).
- **One home per fact:** Store each boundary, policy, rule, or specification in one canonical file and link to it elsewhere.

### Root `README.md`

Provide the purpose, scope boundaries (`Owned` vs. `Out of Scope` table when boundaries are non-obvious), task-oriented `Start Here` links so any core record or check is reachable in at most two clicks, a `Repository Map` table noting the `020-`–`080-` reserved range, setup/run commands, and a pointer to `090-tests/README.md`. Keep working rules and decisions in `AGENTS.md` and `010-docs/020-decisions.md`, not here.

### Subfolder `README.md`

Keep every subfolder `README.md` DRY: never repeat prose owned by child files:

- **Purpose:** One or two sentences declaring folder scope.
- **Start Here:** Primary entry point when files have a reading order.
- **Contents:** Clickable links to `AGENTS.md` plus every file and subfolder with a one-line summary.
- **Navigation:** Relative links to parent (`../README.md`) and related hubs.

### Root `AGENTS.md`

Defines repository-wide operating agreements, the instruction hierarchy, and the writing standard. It never duplicates general workflow mechanics from global agent instructions, and every scaffolded repository starts with this template:

````markdown
# <Project Name>: Repository Instructions

## Where Things Live

| Path                                                   | Role                                                                |
| :----------------------------------------------------- | :------------------------------------------------------------------ |
| [README.md](README.md)                                 | Project overview, scope boundaries, map, and setup/run entrypoints. |
| [010-docs/010-plan.md](010-docs/010-plan.md)           | Active milestone, observable acceptance checks, and next action.    |
| [010-docs/020-decisions.md](010-docs/020-decisions.md) | Project baseline context and active architectural decisions.        |
| [090-tests/README.md](090-tests/README.md)             | Verification suite, workflow map, and completion checks.            |

## Instruction Hierarchy

- This root `AGENTS.md` defines repository-wide agreements only.
- **Every directory and subdirectory** carries its own `README.md` (index) and `AGENTS.md` (local scope guard and rules).
- Before editing inside any directory, read this root file **plus** every `AGENTS.md` along the path to the target file. Local `AGENTS.md` files refine (and never duplicate) parent rules.

## Working Agreements

- **Start of turn:** Read [010-docs/010-plan.md](010-docs/010-plan.md), [010-docs/020-decisions.md](010-docs/020-decisions.md) (checking every `Revisit when` trigger against current state), recent `git log`, and every `AGENTS.md` along the target path. Fix stale state before adding new content.
- **Numbering and layout:** Number all directories, subdirectories, and curated Markdown files in increments of ten (`010-`, `020-`, `030-`) using lowercase kebab-case. Leave only `README.md`, `AGENTS.md`, root config/manifests, and tool-owned dot-directories unnumbered. Keep root free of stray domain Markdown files.
- **Living present-tense prose (zero changelogs):** Write all docs, plans, and decisions in active present tense describing the current state only. Never write past-tense origin stories ("previously X, now Y"), manual `Last verified:` headers, or superseded-decision logs inside living files; Git history holds change rationale and verification dates.
- **One home per fact:** Store each boundary, rule, contract, or specification in one canonical file and link to it with portable relative Markdown links.
- **Consequential choices:** Record or update enduring scope, architectural, or policy decisions in [010-docs/020-decisions.md](010-docs/020-decisions.md) before implementing dependent changes.
- **After an increment:** Keep [010-docs/010-plan.md](010-docs/010-plan.md) strictly forward-looking, update affected `README.md` indexes, and pass every check in [090-tests/README.md](090-tests/README.md).
- **End of turn:** Leave `Next action` in [010-docs/010-plan.md](010-docs/010-plan.md) concrete and runnable with zero prior context, then commit verified changes locally without pushing unless explicitly authorized.

## Writing & Articulation Standard

- Write plain, direct engineering English (~Gunning Fog 10 cadence as an informal diagnostic): put one main idea in each active, present-tense, right-branching sentence (imperative verbs for instructions), keep causal links explicit, vary length for rhythm (most sentences under 25 words), and split multi-clause tangles instead of dropping qualifiers.
- Break noun stacks longer than three consecutive words ("rotation policy for API keys", not "API key rotation configuration policy") and replace nominalizations with active verbs ("verify the key", not "perform verification of the key").
- Choose concrete verbs and measurable claims over corporate or AI filler: write `use` rather than `utilize`, `to` rather than `in order to`, and state the exact guarantee instead of vague praise (`robust`, `seamless`). Keep any word carrying an exact technical meaning in its field.
- State points directly without rhetorical framing: cut setup sentences ("with this we can...", "looks simple on paper"), negation-contrast formulas ("not just X, but Y", "isn't X; it's Y"), ornamental metaphors, and em-dash interrupters. Keep negation for literal factual boundaries.
- Use American English spelling (`organization`, `behavior`, `labeled`, `canceled`, `minimize`) unless quoting a verbatim legal or external source.
- Define unfamiliar acronyms at first use and keep technical terms exact.

## Verification

Run the canonical suite in [090-tests/README.md](090-tests/README.md) before completing any change:

```bash
<canonical verification command>
```
````

### `010-docs/AGENTS.md`

```markdown
# Governance Folder Instructions (`010-docs/`)

Extends [../AGENTS.md](../AGENTS.md) for files inside `010-docs/`.

## Scope Guard

- Keep only cross-repository governance records here (`010-plan.md`, `020-decisions.md`, and cross-repo governance docs). Never place domain content, source code, or test suites in `010-docs/`.

## Rules for `010-plan.md`

- Keep `010-plan.md` strictly forward-looking: record only `Goal`, `Acceptance`, `Next action`, and `Blockers`.
- Delete completed tasks and migration notes once done; Git history holds completed work.
- `Acceptance` lists observable checks, and `Next action` is runnable with zero prior context.

## Rules for `020-decisions.md`

- Separate factual baseline constraints (`Project Context`, with a `Revisit context when` trigger) from active architectural or policy rules (`ADR-010`, `ADR-020`, … in increments of ten).
- Write every entry in **active present tense** as a live rule, never past-tense changelogs ("previously we did X, so we switched to Y").
- Omit `Status: Accepted` flags and superseded tombstones; every record in this file is active. Edit a rule in place when refining it, and replace or remove it in place when retired (Git preserves prior decisions).
- Structure every ADR with exactly three subsections: `Selected approach`, `Rejected approaches`, and `Revisit when`.
- Do not repeat formatting or directory conventions already owned by `AGENTS.md`.
- **Articulation:** Write for maintainers and zero-context agents in short, direct active sentences (~Fog 10; everyday words over jargon) per root [AGENTS.md](../AGENTS.md).
```

### `010-docs/010-plan.md`

Strictly forward-looking steering record for the active milestone. Delete completed items as soon as they land; recent completed work lives in `git log`.

```markdown
# Active Plan

Goal: <one present-tense sentence defining the active milestone>
Acceptance: <observable checks that prove the milestone is done>
Next action: <one concrete, runnable step executable with zero prior context>
Blockers: <none | concrete blocker list>
```

### `010-docs/020-decisions.md`

Active baseline context plus one record per non-obvious enduring choice, numbered in increments of ten (`ADR-010`, `ADR-020`). Every record is a present-tense live rule, never a changelog, never carries a `Status: Accepted` flag, and keeps no retired tombstones.

```markdown
# Context and Architectural Decisions

## Project Context

<!-- Optional: fixed factual constraints that govern the whole repository. Omit if none. -->

- **<Fact or Constraint>:** <Current factual state in present tense.>

**Revisit context when:** <Observable condition that invalidates this baseline.>

---

## ADR-010 - <Chosen approach as a noun phrase>

### Selected approach

<Active present-tense rule, including the scope or constraint it governs, written so a reader can follow it standalone.>

### Rejected approaches

- `<Option>`: <Present-tense factual property that rules it out.>

### Revisit when

- <Observable condition that reopens this decision.>
```

### `090-tests/AGENTS.md`

```markdown
# Verification Instructions (`090-tests/`)

Extends [../AGENTS.md](../AGENTS.md) for verification activities and files inside `090-tests/`.

## Operating Rules

- Run every automated and applicable manual check in [README.md](README.md) before concluding any change.
- Never close an increment while any check fails; fix the root cause and re-run until output shows zero errors.
- When adding a new numbered directory or structural invariant, extend the workflow map and automated checks in [README.md](README.md) in the same change.
- **Articulation:** Write runnable commands and observable pass/fail criteria in short, direct active sentences (~Fog 10) per root [AGENTS.md](../AGENTS.md).
```

### `090-tests/README.md`

Owns the repository's verification entry point: `Purpose`, `Start Here`, `Workflow Verification Map` (`Caller and Start | Action | Expected Result | Evidence & Trigger`), the canonical automated check command (combining any language test suite with structural/link/anchor/hygiene verification from `markdown-audit`), and `Manual Verification Gates` (including a **2-click cold-start navigation check** from root `README.md`). Activate `test-strategist` (optional) when verification strategy needs depth.

### Domain & Subfolder `AGENTS.md` Template (`020-<domain>/` and every nested subfolder)

```markdown
# <Folder Name> Instructions (`<relative-path>/`)

Extends [../AGENTS.md](../AGENTS.md) for files inside `<relative-path>/`.

## Scope Guard

- Keep only <what belongs in this folder> here. Never place <excluded content> here; link to [<canonical sibling>](../<sibling>/README.md) instead.

## Local Rules

- <Folder-specific authoring, schema, code, citation, or update-gate rule not already in parent AGENTS.md.>
- **Articulation:** Write for <target audience> in short, direct active sentences (~Fog 10; everyday words over jargon) per root [AGENTS.md](../AGENTS.md).
```

### Supporting Files

- `.gitignore` covers runtime artifacts, build output, and secrets.
- `.env.example` lists each environment variable the code reads, without values.
- Shared configuration uses project-relative or environment paths.
- CI runs the documented verification command on push.

## 2. Audit and Fix

Inspect the repository first: root files, directory tree, manifests, `git log`, and existing records. Compare against Section 1 and fix every deviation:

| Finding                                                                                                 | Fix                                                                                                                                                                                                      |
| :------------------------------------------------------------------------------------------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Standard file or folder missing                                                                         | Create it from Section 1 templates using repository evidence. Mark inferred facts explicitly.                                                                                                            |
| Unnumbered folders or curated Markdown files (`docs/`, `tests/`, `guide.md`)                            | Rename to `NNN-kebab-case` (`010-docs/`, `090-tests/`, `010-guide.md`) and update every relative link atomically.                                                                                        |
| Folder or subfolder missing `README.md` or `AGENTS.md`                                                  | Add a DRY `README.md` index and a thin `AGENTS.md` (`Extends ../AGENTS.md` + `Scope Guard` + 1-line articulation anchor).                                                                                |
| Record in the wrong place (root `PLAN.md`, `TODO.md`, `architecture.md`)                                | Merge live content into its canonical file under `010-docs/`, then remove the original.                                                                                                                  |
| Equivalent file under another name (`CLAUDE.md`, `docs/1-plan.md`)                                      | Move content to the canonical path. Keep a one-line pointer only when tooling requires it.                                                                                                               |
| Stale plan or completed checkboxes in `010-plan.md`                                                     | Run verification, remove completed items, and leave `Goal`, `Acceptance`, `Next action`, and `Blockers` current.                                                                                         |
| Decision written as past-tense history, carrying `Status: Accepted`, or keeping `Superseded` tombstones | Rewrite active choices in present tense using `ADR-010` ten-step IDs and the three subsections (`Selected approach`, `Rejected approaches`, `Revisit when`); remove retired entries (Git holds history). |
| Same fact duplicated across files or `Last verified:` headers present                                   | Keep the fact in one canonical file with relative links elsewhere; remove manual `Last verified:` banners.                                                                                               |
| Root `AGENTS.md` lacks hierarchy, living-prose, or articulation agreements                              | Add them from the Section 1 template.                                                                                                                                                                    |

Keep practices that already work. Report unresolved choices instead of inventing them.

## 3. Verify

- **Run verification:** Execute the documented setup and verification commands, plus `markdown-audit` (optional; without it, check numbering, `README.md`/`AGENTS.md` coverage, and relative links directly) and read the actual output.
- **Two-click cold start:** Have a fresh agent or subagent read only the working tree starting from root `README.md`, reach context/decisions, main content, and verification in at most two clicks, state the active goal and next action, and run the documented check. Repair any gap and repeat.
- **Report & commit:** Name any failed or blocked check, the exact barrier, and what remains unverified. Hand staging and commits to `commit-scribe` (optional) with the user's exact Git instructions.
