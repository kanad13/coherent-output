# Context and Architectural Decisions

## Project Context

- **Repository role:** This repository is the single source for global instructions, portable skills, and post-edit hooks installed into Claude Code, Codex, and Antigravity. It is not a standalone application.
- **Distribution channels:** Machines with a local clone install via `./scripts/deploy.sh`, and external projects copy individual skills from `skills/<name>/SKILL.md` via the Vercel Skills CLI.
- **Verification contract:** Automated checks run through `./scripts/verify.sh` (installed-state drift, isolated-home behavior tests, Prettier formatting, and Mermaid compilation). Behavioral changes to instructions or skills also require controlled trials as described in [scripts/README.md](../scripts/README.md#3-verification-strategy).

**Revisit context when:** A newly supported agent host requires a different packaging layout, or the repository drops support for either local multi-host deployment or portable Skills CLI distribution.

---

## ADR-010 - Standard unnumbered top-level paths

### Selected approach

Keep top-level directories unnumbered (`instructions/`, `skills/`, `adapters/`, `scripts/`, `docs/`, `rules/`) and keep portable skill bundles free of repository governance files (`README.md`, `AGENTS.md`). Store cross-repository architectural decisions in this file (`docs/decisions.md`) rather than renaming directories to the ten-step numbered layout in [project-scaffolding](../skills/project-scaffolding/SKILL.md).

### Rejected approaches

- `Full ten-step numbered layout (010-docs/, 020-instructions/, 030-skills/, 090-tests/)`: Renaming `skills/` breaks Skills CLI discovery conventions (`skills/<name>/SKILL.md`) and breaks existing host symlinks across installed machines (`~/.claude/skills`, `~/.agents/skills`, `~/.gemini/config/skills`). Updating `deploy.py`, host adapters, CI, and tests adds migration churn with zero runtime gain.
- `Paired README.md and AGENTS.md inside each skill directory`: Extra governance files travel into external projects whenever someone installs a single skill through the Skills CLI, bloating portable skill folders with repository-only rules.

### Revisit when

- The Agent Skills specification or Skills CLI supports custom skill root paths without breaking external installs, and host symlinks are migrated through a versioned installer transition.

---

## ADR-020 - Structural writing policy with soft ceiling and domain-scoped anti-slop

### Selected approach

Define plain-language writing in [instructions/global.md](../instructions/global.md) and [docs/skills.md](skills.md#shared-writing-policy) through structural right-branching rules (one main idea per active, present-tense sentence; actor and action first; caveats and explicit causal links after) paired with a soft `<25`-word ceiling (`<20` words for procedural steps in [cognitive-clarity-refactor](../skills/cognitive-clarity-refactor/SKILL.md)). Replace long banned-word lists with positive-first guidance, compact contrast swaps (`use` over `utilize`, `to` over `in order to`, concrete guarantees instead of `robust` or `seamless`), and an explicit carve-out preserving exact technical terms.

### Rejected approaches

- `Hard 12-20 word sentence cap`: Forces monotone staccato cadence, detaches causal links, and splits single atomic checks into duplicate bullets. Neither ASD-STE100 (20 words procedural, 25 descriptive) nor the Google Developer Documentation Style Guide (`<26` words) applies a blanket 20-word cap to explanatory prose.
- `Drafting guidance with zero word-count anchors`: Controlled A/B/n testing shows removing all numeric bounds lets sentences drift past 25-36 words and raises readability complexity immediately.
- `Unconditional 15-word "never use" list`: Contradicts the domain-vocabulary rule, causes valid technical terms (`ecosystem`, `robust regression`, `CPU utilization`, `financial leverage`) to be dropped or rewritten awkwardly, and raises negative-constraint risk on lighter models.
- `Positive-only anti-slop with zero concrete examples`: Relies entirely on model intuition for what counts as filler, producing looser prose on long proposals and higher drift risk on smaller models.

### Revisit when

- Controlled A/B/n trials on newer model families show zero-example positive framing matching or beating compact swaps across both flagship and lightweight models, or show sentence-length drift under the `<25`-word soft ceiling.

---

## ADR-030 - Unified cognitive-clarity-refactor skill

### Selected approach

Keep [cognitive-clarity-refactor](../skills/cognitive-clarity-refactor/SKILL.md) as one unified skill combining its strict two-tier bullet hierarchy, plain-language articulation, and chunked long-document assembly. Keep whole-document breadth-first structuring in [progressive-documentation](../skills/progressive-documentation/SKILL.md) so the two skills cooperate without collapsing into one contract.

### Rejected approaches

- `Splitting formatting and articulation into two separate skills`: Controlled A/B/n testing shows no quality gain from splitting while breaking chunked assembly and increasing skill-routing friction.
- `Folding cognitive-clarity-refactor into instructions/global.md`: Bloats the global prompt loaded on every session and imposes a two-tier bullet layout on artifacts that require connected paragraphs, tables, or procedures.

### Revisit when

- A repeatable task needs the two-tier bullet architecture with an incompatible articulation standard, or a controlled A/B/n trial shows a split reduces defect rates on long documents.

---

## ADR-040 - Flat two-field skill frontmatter and enforced call graph

### Selected approach

Restrict every `SKILL.md` frontmatter block to flat, single-line `name` and `description` fields validated by [deploy.py](../scripts/deploy.py). Record every inter-skill reference in the call-graph table in [docs/skills.md](skills.md#4-routing-and-call-graph), enforce a one-edge lens call depth with `Callee mode` lines, and fail deployment whenever skill prose disagrees with the table.

Keep a non-invoking `Rubric sources` column alongside `Required calls`, `Optional calls`, and `Redirects`. Entries in `Rubric sources` name skills (lenses or workflows) whose narrow verification criteria a workflow reads to brief isolated auditors without invoking those skills as callees; [deploy.py](../scripts/deploy.py) validates their existence, absence of self-reference, and bidirectional text-vs-table symmetry while leaving call cycles and the no-called-workflows invariant intact.

### Rejected approaches

- `Nested or multi-field YAML frontmatter (version, metadata, allowed-tools)`: Adds parser surface area and host-compatibility drift without improving skill discovery across Claude Code, Codex, and Antigravity.
- `Unchecked prose references between skills`: Allows hidden cycles, workflow-calling-workflow recursion, and broken optional fallbacks when a single skill is installed standalone.

### Revisit when

- Target hosts require an optional frontmatter field for runtime discovery or permissions, and the installer parser and test suite are extended together to validate it.

---

## ADR-050 - Per-host symlink, generate, and merge installation split

### Selected approach

Connect repository sources to each agent host using the narrowest mechanism that respects host ownership (see [adapters/README.md](../adapters/README.md#1-installed-mappings)): symlink shared skills and direct instruction files, generate composed instruction and hook files into ignored `.generated/`, and merge only installer-owned entries into host-managed JSON settings with conflict backups. Test every adapter and installer path against isolated temporary homes.

### Rejected approaches

- `Copying files directly into home directories without links or drift checks`: Silent divergence between repository edits and active agent sessions across machines.
- `Overwriting host settings files wholesale`: Destroys unrelated user hooks and settings in `~/.claude/settings.json` and `~/.codex/hooks.json`.
- `Testing installer behavior against the real user home`: Risks corrupting live agent configurations or masking missing-directory edge cases.

### Revisit when

- A host stops following POSIX symlinks for skills or instructions, or changes its hook settings schema so JSON entry merging is no longer safe.

---

## ADR-060 - Private GitHub Gist boundary for personal standing guidelines

### Selected approach

Keep `coherent-output` public and free of individual taste or machine-specific preferences. Store personal standing guidelines generated by [session-retrospective](../skills/session-retrospective/SKILL.md) in a private GitHub Gist (`agent-standing-guidelines.md`) updated only with explicit user confirmation.

### Rejected approaches

- `Committing personal preferences into instructions/global.md`: Pollutes the portable public baseline with individual workflow habits and private context.
- `Auto-updating the private Gist without confirmation`: Performs an external state write without explicit approval and risks encoding one-session noise as standing rules.

### Revisit when

- Personal standing guidelines move to a dedicated private overlay repository supported directly by `deploy.py`.
