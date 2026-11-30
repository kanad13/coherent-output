# Session Retrospective (`session-retrospective`)

A manually invoked end-of-session skill that audits where and why an AI agent's execution diverged from user intent, extracts the exact delta between initial actions and accepted resolutions, and proposes concrete, transferable updates to skills, personal standing guidelines, and user prompting.

## What This Folder Contains

- [`SKILL.md`](SKILL.md): The full retrospective protocol (intent framing, pre-flight Gist consent, on-demand transcript extraction, atomic input index + friction/delta list, narrative root-cause diagnosis, 4-bucket improvement proposals, pruning, silent pre-output check, and post-approval apply step).
- `README.md`: This design record—explaining what was included, why each section exists, how it is organized and articulated, and what future maintainers must preserve when editing `SKILL.md`.

## Prerequisites & Standardized Private Gist

- **Standardized private Gist filename:** `agent-standing-guidelines.md` (private Gist owned by the logged-in GitHub user). Using one fixed filename standardizes the skill across users and machines.
- **CLI prerequisite (optional):** GitHub CLI (`gh`) installed and authenticated (`gh auth login`).
- **Opt-out behavior:** Pre-Flight asks permission before accessing or creating `agent-standing-guidelines.md`. If the user chooses to work without it (or `gh` is missing/unauthenticated), standing guidelines are neither retrieved nor updated, while the rest of the retrospective runs normally.

## Design Decisions & Rationale (For Future Agents and Maintainers)

### 1. Why `Context: The Problem, Intent, and Desired Outcome` Is Preserved in Full

Earlier compression experiments stripped this section down to two sentences. That removed three high-leverage anchors:

- **Why raw session logs fail** (they bloat, go stale, and add noise), which steers the agent toward surgical skill/rule deltas instead of dumping summaries.
- **Delta extraction as the core mental model** (initial interpretation/action vs. final accepted instruction set).
- **Explicit license to think beyond rigid checklists**, which surfaces structural and workflow meta-patterns that fixed schemas miss.

Do not compress this section into a generic one-line goal statement.

### 2. Why Step 1 Keeps Both `1A` (Complete Input Index) and `1B` (Multi-Line Friction Blocks)

- **Step 1A (`Complete Input Index`)** forces a chronological pass over every user, skill, and system input before filtering, reducing missed early-session friction and giving unambiguous `[#]` anchors.
- **Wording note on `1A`:** The original draft titled this `1A. Complete Input Index (Compact)`. The parenthetical `(Compact)` was intentionally removed because it collides with context compaction in agent harnesses; the one-concise-line rule already expresses brevity clearly.
- **Step 1B (`Friction & Delta List`)** uses multi-line fields (`Ref & Inputs`, `Initial Interpretation & Action`, `Final Accepted Resolution`) instead of a narrow Markdown table. Tables force truncation of the exact delta and make multi-turn resolutions hard to read.

### 3. Why Step 2 Requires Narrative Root-Cause Explanations (Not Just Tags)

Collapsing root causes into a 1-word tag column hides _why_ the divergence happened (for example, whether a skill contradicted a guideline, or whether an agent failed to generalize an earlier correction). Step 2 preserves a dedicated explanation per `F#` and adds two categories discovered in empirical trials:

- `IGNORED_INSTRUCTION`: Stops agents from misclassifying ignored rules as missing rules and proposing duplicates.
- `CONFLICTING_INSTRUCTIONS`: Surfaces precedence collisions between personal defaults, project files, and skills.
- Explicit neutral fault attribution (`Agent`, `User`, `Skill`, `Environment`) counters self-evaluation sycophancy when a user wrongly blames the agent.

### 4. Why Step 3 Preserves Four Distinct Improvement Buckets Plus Structured Fields

Grouping proposals into **(1) Skill Updates**, **(2) Standing Guidelines**, **(3) User Prompting Adjustments**, and **(4) Other / Emergent Recommendations** preserves bucket-specific articulation rules (such as positive imperatives with boundaries for standing guidelines, and concrete upfront habits for user prompting). Adding `Ref`, `Target`, `Operation`, `Impact`, and `Exact text` inside each bucket keeps every item copy-pasteable without flattening the four categories into one mixed list.

Two guardrails in Step 3 came directly from observed trial failure modes:

- **Fix before adding:** Prevents duplicate guidelines when an existing rule was ignored.
- **Earn a standing rule (no single-incident `WORKFLOW_OR_TOOLING` promotions):** Prevents one-off workflow slips from bloating personal standing guidelines.

### 5. Why Transcript Extraction Is On-Demand Instead of a Bundled Static Script

Local transcript paths and JSONL schemas differ across harnesses (Antigravity, Claude Code, Codex) and evolve within the same harness. Maintaining a static parser creates ongoing breakage. Instead, Pre-Flight Step B activates only when earlier turns were compacted: the agent inspects 2–3 sample lines to learn the live schema and runs a read-only inline `python3 -c` command with truncated tool payloads and zero workspace residue.

### 6. Why Standing Guidelines Live in a Private GitHub Gist (Not `instructions/global.md`)

Putting personal standing guidelines in `instructions/global.md` mixes personal preferences into a shared repository and encourages global prompt bloat. A user-owned private Gist (`agent-standing-guidelines.md`) keeps learnings private and isolated.

- **Known trade-off:** Harnesses do not natively fetch remote Gists at session start, so Gist-only guidelines are not automatically injected into `CLAUDE.md` or `AGENTS.md`. They are retrieved when the user or a skill explicitly reads the Gist.

### 7. Review-Before-Write Gate & Silent Pre-Output Check

- The skill never modifies local skill files or creates/edits the private Gist before explicit user approval (Step 5).
- The four-item Pre-Output Check runs silently (not printed) to catch missing `F#` references, leaked project-specific names/files/symbols, duplicate rules, and premature standing-guideline promotions before presenting proposals.

## Guardrails for Future Edits

When updating `SKILL.md`:

- Do not remove the `Context` framing, Step 1A/1B separation, Step 2 narrative explanations, or Step 3's four buckets in pursuit of token savings alone.
- Keep frontmatter flat (`name` and `description` only) and keep sibling-skill references aligned with `docs/skills.md`.
- Run `./scripts/deploy.sh` and `./scripts/verify.sh` after any edit.
