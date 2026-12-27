# Context and Architectural Decisions

## Project Context

- **Repository role:** This repository is the single source for global instructions, portable skills, and post-edit hooks for Claude Code, Codex, and Antigravity. It is not a standalone application.
- **Distribution channels:** Local clones deploy through `./scripts/deploy.sh`. External projects install individual skills from `skills/<name>/SKILL.md` through the Vercel Skills CLI.
- **Verification contract:** `./scripts/verify.sh` checks installed-state drift, isolated-home behavior tests, Prettier formatting, and Mermaid compilation. Behavioral changes to instructions or skills also require isolated trials per [scripts/README.md](../scripts/README.md#3-verification-strategy).

**Revisit context when:** A supported host requires a different packaging layout, or the repository drops either local multi-host deployment or standalone Skills CLI distribution.

---

## ADR-010 - Unnumbered top-level paths and lean skill bundles

### Selected approach

Keep top-level directories unnumbered (`instructions/`, `skills/`, `adapters/`, `scripts/`, `docs/`, `rules/`). Keep `skills/<name>/` free of repository-only `README.md` and `AGENTS.md` files, and store repository decisions in this file (`docs/decisions.md`).

### Rejected approaches

- `Ten-step numbered top-level layout (010-docs/, 030-skills/)`: Renaming `skills/` breaks Skills CLI discovery (`skills/<name>/SKILL.md`) and breaks existing host symlinks across installed machines.
- `Paired README.md and AGENTS.md inside each skill folder`: External Skills CLI installs copy those repository-only governance files into target projects.

### Revisit when

- The Agent Skills specification or Skills CLI supports custom skill root paths without breaking external installs, and a versioned installer migrates existing symlinks.

---

## ADR-020 - Structural writing policy with soft ceiling and compact anti-slop

### Selected approach

Define plain-language prose in [instructions/global.md](../instructions/global.md) and [docs/skills.md](skills.md#shared-writing-policy), with synchronized local summaries in portable writing skills. Enforce active right-branching sentences, a soft `<25`-word ceiling (`<20` words for procedural steps in [cognitive-clarity-refactor](../skills/cognitive-clarity-refactor/SKILL.md)), compact lexical swaps, and a compact rhetorical-framing rule. Preserve exact technical terms and literal factual negations.

### Rejected approaches

- `Hard 12-20 word sentence cap`: Forces staccato cadence, detaches causal links, and splits atomic checks into duplicate bullets.
- `Drafting guidance with zero word-count anchors`: Sentences drift past 25 words and readability complexity rises across long prose.
- `Unconditional banned-word list`: Conflicts with domain-vocabulary preservation, drops valid technical terms (`CPU utilization`, `robust regression`, `ecosystem`), and raises negative-constraint errors on lighter models.
- `Positive-only anti-slop with zero examples`: Relies on model intuition alone and produces looser prose on lighter models.
- `Omitting rhetorical-framing rules from instructions/global.md`: Fast models retain foil setups, negation-contrast formulas, melodramatic wrap-ups, and em-dash interrupters when only lexical filler rules load globally.
- `Verbose rhetorical-framing rules with multi-sentence rewrite pairs`: Adds global prompt tokens without outperforming the compact rule on fast models.

### Revisit when

- Controlled trials across flagship and lightweight models show zero-example framing matching compact swaps.
- Controlled trials show sentence-length drift under the `<25`-word ceiling or rhetorical-framing regressions on fast models.

---

## ADR-030 - Unified cognitive-clarity-refactor skill

### Selected approach

Keep [cognitive-clarity-refactor](../skills/cognitive-clarity-refactor/SKILL.md) as one skill owning its two-tier bullet layout, plain-language articulation, and chunked long-document assembly. Keep whole-document breadth-first structuring in [progressive-documentation](../skills/progressive-documentation/SKILL.md) so the two skills cooperate without merging contracts.

### Rejected approaches

- `Splitting formatting and articulation into two skills`: Breaks chunked long-document assembly and adds skill-routing friction with no measured quality gain.
- `Folding cognitive-clarity-refactor into instructions/global.md`: Bloats the global prompt loaded on every session and imposes bullets on prose, tables, and procedures.

### Revisit when

- A recurring task needs the two-tier bullet layout with an incompatible articulation standard.
- A controlled trial shows splitting the skill lowers defect rates on long documents.

---

## ADR-040 - Flat two-field skill frontmatter and enforced call graph

### Selected approach

Restrict every `SKILL.md` frontmatter block to flat, single-line `name` and `description` fields validated by [deploy.py](../scripts/deploy.py). Record every inter-skill reference in [docs/skills.md](skills.md#4-routing-and-call-graph) across `Required calls`, `Optional calls`, `Redirects`, and non-invoking `Rubric sources`. Enforce one-edge lens depth (`Callee mode`), forbid call cycles and called workflows, and fail deployment on prose-vs-table drift.

### Rejected approaches

- `Nested or multi-field YAML frontmatter (version, metadata, allowed-tools)`: Expands parser surface area and host-compatibility drift without improving skill discovery.
- `Unchecked prose references between skills`: Allows hidden cycles, workflow-calling-workflow recursion, and broken fallbacks in standalone installs.

### Revisit when

- A supported host requires an optional frontmatter field for discovery or permissions, and the installer parser and test suite extend together.

---

## ADR-050 - Per-host symlink, generate, and merge installation split

### Selected approach

Connect repository sources to each host using the narrowest mechanism that respects host ownership ([adapters/README.md](../adapters/README.md#1-installed-mappings)). Symlink shared skills and direct instruction files, generate composed instructions and hooks into ignored `.generated/`, and merge only installer-owned entries into host JSON settings with conflict backups. Test every adapter and installer path against isolated temporary homes.

### Rejected approaches

- `Copying files into home directories without links or drift checks`: Allows silent divergence between repository edits and active agent sessions.
- `Overwriting host settings files wholesale`: Destroys unrelated user hooks and settings in `~/.claude/settings.json` and `~/.codex/hooks.json`.
- `Testing installer behavior against the real user home`: Risks corrupting live configurations and masks missing-directory edge cases.

### Revisit when

- A supported host stops following POSIX symlinks or changes its settings schema so JSON entry merging becomes unsafe.

---

## ADR-060 - Private GitHub Gist boundary for personal standing guidelines

### Selected approach

Keep `coherent-output` public and free of individual taste or machine-specific preferences. Store personal standing guidelines from [session-retrospective](../skills/session-retrospective/SKILL.md) in a private GitHub Gist (`agent-standing-guidelines.md`), updated only after explicit user confirmation.

### Rejected approaches

- `Committing personal preferences into instructions/global.md`: Pollutes the portable public baseline with individual workflow habits and private context.
- `Auto-updating the private Gist without confirmation`: Writes external state without approval and hardens one-session noise into standing rules.

### Revisit when

- Personal standing guidelines move to a private overlay repository supported directly by `deploy.py`.

---

## ADR-070 - demo-video copies its scripts into the target repository

### Selected approach

[demo-video](../skills/demo-video/SKILL.md) copies its recorder and publisher into the repository that shows the videos, so anyone can record again without this library. The publisher uploads only with `--yes`, after a person sees the preview. [scripts/fixtures/demo-video-app](../scripts/fixtures/demo-video-app) holds the sample app for the end-to-end test and fresh-agent trials.

All video-making instructions live in the skill. A repository keeps only its clip data (`demo-video.config.mjs`), the copied scripts, and a short note with the commands. Clips are data: each step names a control and one sentence to show. The shared recorder owns the look, the pointer, the timing, and the file size, so every video reads the same and an agent writes no recording code. A clip that fails a check gets no stamp, and the publisher refuses it.

### Rejected approaches

- `Running the scripts from the installed skill`: A contributor or a CI job without the skill cannot record or check the videos.
- `Free-form recording code per clip`: Each repository drifts to its own look, and small agents produce pointer jumps and unexplained clicks.
- `Video design rules in each repository`: The rules drift apart from the recorder that applies them.
- `Uploading without a separate flag`: An upload is permanent, and in a public repository anyone can watch it.

### Revisit when

- A script fix must reach many copies, or the scripts ship as a versioned package.
