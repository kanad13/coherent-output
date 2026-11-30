# Session Retrospective (`session-retrospective`)

`session-retrospective` is a manually invoked end-of-session skill. It audits a completed conversation to extract where and why agent execution diverged from user intent, and proposes ready-to-use updates to skills, personal standing guidelines, and user prompting.

## Folder Contents

| Path                 | Role                                                                                   |
| :------------------- | :------------------------------------------------------------------------------------- |
| [SKILL.md](SKILL.md) | Executable retrospective protocol, output structure, and post-approval apply workflow. |
| README.md            | Skill overview, prerequisites, and active architectural decisions.                     |

## Prerequisites and Invocation

- **Invocation:** Trigger manually at the end of a session.
- **Optional CLI:** GitHub CLI (`gh`) installed and authenticated (`gh auth login`) to read or update the personal standing-guidelines Gist.
- **Standardized Gist:** Private GitHub Gist named `agent-standing-guidelines.md` under the authenticated GitHub account.
- **Opt-out path:** Pre-Flight asks permission before accessing `agent-standing-guidelines.md`. When the user declines or `gh` is unavailable, standing guidelines are neither retrieved nor updated, and all other retrospective steps run normally.

---

## Active Decisions

### Decision 001 - Full context framing and multi-stage retrospective structure

Status: Accepted

#### Decision context

Governs the structure and articulation of [SKILL.md](SKILL.md). Agents need clear intent framing and sufficient output space to capture multi-turn deltas, diagnose mechanisms, and tailor recommendations to distinct target types.

#### Selected approach

Keep five distinct structural components in [SKILL.md](SKILL.md):

1. **Context (`Problem`, `Intent`, `Desired Outcome`):** State why raw session logs fail, define delta extraction as the core task, and license the agent to surface structural flaws beyond checklists.
2. **Step 1A (`Complete Input Index`):** Require one concise chronological line per user, skill, and system input before filtering.
3. **Step 1B (`Friction & Delta List`):** Use multi-line blocks (`Ref & Inputs`, `Initial Interpretation & Action`, `Final Accepted Resolution`) per friction point (`F1`, `F2`, ...).
4. **Step 2 (`Diagnose Root Causes`):** Require a narrative explanation of _why_ each divergence occurred, paired with neutral fault attribution (`Agent`, `User`, `Skill`, `Environment`) and explicit categories including `IGNORED_INSTRUCTION` and `CONFLICTING_INSTRUCTIONS`.
5. **Step 3 (`Propose Concrete, Actionable Improvements`):** Organize recommendations into four buckets—`Skill Updates`, `Standing Guidelines`, `User Prompting Adjustments`, and `Other / Emergent Recommendations`—with `Ref`, `Target`, `Operation`, `Impact`, and `Exact text` on every item.

#### Rejected approaches

- `Compressed friction table with one-word root-cause tags`: Truncates multi-turn deltas, hides the mechanism behind divergences, and omits the chronological input audit.
- `Flattened single recommendation list`: Loses bucket-specific formatting rules (positive bounded imperatives for standing guidelines versus upfront habits for user prompting).
- `Parenthetical "(Compact)" in the Step 1A heading`: Collides with context-compaction terminology in agent harnesses; the one-concise-line rule already specifies brevity.

#### Revisit decision when

- Future agents consistently hit context-window or output-token limits during retrospectives on long sessions even after on-demand transcript filtering.

---

### Decision 002 - Standardized private GitHub Gist for personal standing guidelines

Status: Accepted

#### Decision context

Governs where personal cross-session standing guidelines are stored and how the skill accesses them across harnesses and machines.

#### Selected approach

Store personal standing guidelines in a user-owned **private** GitHub Gist with the standardized filename `agent-standing-guidelines.md`. Ask the user for permission before reading or creating the Gist, and support running without it when the user declines or `gh` is unavailable.

#### Rejected approaches

- `Appending standing guidelines to instructions/global.md`: Mixes personal preferences into a shared repository and causes global prompt bloat.
- `Local cache injected by scripts/deploy.py`: Couples personal state to repository deployment scripts and adds local sync complexity.
- `Per-user custom Gist names`: Breaks portability and requires per-machine configuration.

#### Revisit decision when

- Target harnesses introduce native, private, cross-device user-memory APIs that load automatically without polluting shared repositories.

---

### Decision 003 - On-demand schema inspection for compacted transcripts

Status: Accepted

#### Decision context

Governs how the skill recovers earlier turns when a harness compacts or summarizes conversation history.

#### Selected approach

When the full conversation is visible in context, analyze it directly. When earlier turns are compacted or missing, locate the active harness's local session log, inspect 2–3 sample lines to determine the live schema, and run a read-only inline command (`python3 -c ...`, creating no persistent files in the workspace) that extracts `(turn_index, role, text, tool_names)` with truncated tool payloads. If no transcript is accessible, disclose the coverage gap before Step 1.

#### Rejected approaches

- `Bundled static JSONL parser script`: Breaks across harnesses (Antigravity, Claude Code, Codex use different paths and schemas) and breaks whenever a harness evolves its log format.
- `Post-tool or lifecycle hooks`: Hooks fire on tool events rather than manual end-of-session retrospectives and behave inconsistently across hosts.

#### Revisit decision when

- All supported harnesses standardize on a single stable transcript schema and location.

---

### Decision 004 - Fix-before-add and strict standing-rule promotion thresholds

Status: Accepted

#### Decision context

Governs Step 3 (`Propose Concrete, Actionable Improvements`) and Step 4 (`Reconcile & Prune`) to prevent personal standing guidelines from bloating over time.

#### Selected approach

- Edit, strengthen, or clarify an existing rule or skill whenever it already covered the failure (`IGNORED_INSTRUCTION`); never add a duplicate.
- Propose a new standing guideline only when the friction recurred across turns or the user explicitly stated the preference as a general rule.
- Route single-incident `WORKFLOW_OR_TOOLING` mistakes to a skill update, a user prompting adjustment, or `ONE_OFF` rather than a standing guideline.
- Strip all project-specific names, file paths, endpoints, and symbols from proposed recommendations.

#### Rejected approaches

- `Unrestricted standing-guideline additions`: Turns every one-off mistake into permanent cross-session noise and creates contradictory rules.

#### Revisit decision when

- Repeated sessions show legitimate one-time preferences failing to persist because the promotion threshold is too strict.

---

### Decision 005 - Review-before-write gate and silent pre-output verification

Status: Accepted

#### Decision context

Governs write safety and output verification before presenting proposals to the user.

#### Selected approach

Present all findings and exact proposed edits for user review without modifying local files or the private Gist. Before replying, run a silent four-point pre-output check (never printed) confirming that every recommendation cites a Step 1B `F#`, prevents the cited friction, contains zero project-specific leakage, and avoids duplicate or premature standing rules. Execute Step 5 (`Apply Approved Changes`) only after explicit user approval.

#### Rejected approaches

- `Auto-applying skill or Gist edits`: Risks corrupting skills or adding unwanted standing rules without human review.
- `Printing the self-check checklist in the reply`: Adds noise to the user-facing deliverable without improving decision quality.

#### Revisit decision when

- The user explicitly configures a trusted unattended retrospective workflow with automated rollback.

---

## Maintenance Rules

When updating this skill:

1. Keep frontmatter in [SKILL.md](SKILL.md) flat (`name` and `description` only).
2. Keep sibling-skill references synchronized with the call graph in [docs/skills.md](../../docs/skills.md#4-routing-and-call-graph).
3. Run `./scripts/deploy.sh` and `./scripts/verify.sh` from the repository root after every change.
