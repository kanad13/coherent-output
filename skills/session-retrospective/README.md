# Session Retrospective (`session-retrospective`)

A manually invoked end-of-session skill that audits where and why an AI agent's execution diverged from user intent, and proposes concrete, transferable improvements to skills, personal standing guidelines, and user prompting.

## What It Contains

- [`SKILL.md`](SKILL.md): The end-to-end retrospective protocol (pre-flight Gist consent, on-demand transcript extraction, friction table, ranked recommendations, pruning, silent pre-output check, and post-approval apply step).
- `README.md`: This overview and the design decisions behind the skill.

## Prerequisites & Gist Convention

- **Standardized private Gist filename:** `agent-standing-guidelines.md` (private Gist owned by the logged-in GitHub user).
- **CLI prerequisite (optional):** GitHub CLI (`gh`) installed and authenticated (`gh auth login`).
- **Opt-out behavior:** At the start of a run, the skill asks permission to access or create `agent-standing-guidelines.md`. If the user chooses to work without it (or `gh` is unavailable), standing guidelines are neither retrieved nor updated, while all other retrospective outputs (friction table, skill updates, user prompting adjustments, skill pruning, and emergent patterns) run normally.

## Design Decisions

1. **On-demand transcript inspection instead of a bundled static parser:** Local session log paths and JSONL schemas differ across harnesses (Antigravity, Claude Code, Codex) and change over time within the same harness. Rather than maintaining a brittle parser script, the skill instructs the agent to inspect 2–3 sample lines of the active harness's transcript only when earlier turns were compacted, then run a read-only inline `python3 -c` extraction with truncated tool outputs and no workspace residue.
2. **Private GitHub Gist (`agent-standing-guidelines.md`) instead of `instructions/global.md`:** Storing personal standing guidelines in a user-owned private Gist isolates personal preferences from shared skill repositories, keeps `instructions/global.md` lean, and standardizes the filename across users. _Trade-off:_ Because harnesses do not natively fetch remote Gists at session start, Gist-only guidelines are not automatically injected into `CLAUDE.md` or `AGENTS.md` unless retrieved explicitly.
3. **Friction-only table instead of a full chronological input index:** A/B/n testing across synthetic software-engineering transcripts showed that replacing a full turn-by-turn index with a friction-only table plus a pre-output check cut output length by ~50% while improving accuracy and run-to-run repeatability.
4. **Review-before-write gate:** The skill never edits local skill files or creates/modifies the private Gist until the user explicitly approves the proposed changes.
