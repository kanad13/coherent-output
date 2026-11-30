---
name: session-retrospective
description: Audits a completed conversation to extract where and why execution diverged from user intent, and proposes concrete updates to skills, personal standing guidelines (stored in a standardized private GitHub Gist), and user prompting. Invoke manually at the end of a session to reduce future multi-turn correction loops. Do not use for compiling session documentation or notes (use conversation-notes) or for mid-task debugging.
---

# Session Retrospective

Audit the conversation so far to extract where and why execution diverged from user intent, and propose ready-to-apply improvements to skills, personal standing guidelines, and user prompting—without modifying any files or external resources until the user approves.

---

## 1. Context: Problem, Intent, and Desired Outcome

- **The Problem:** Sessions with AI agents stretch into long, multi-turn correction loops when an instruction is misinterpreted, a skill misses the mark, or a personal default is unknown. Dumping raw session notes into project files or memory logs does not fix this—those logs grow stale and noisy.
- **Intent:** Extract the exact delta between the agent's initial interpretation/action and the final instruction set that produced the accepted result. Treat the transcript honestly and critically, tracing each meaningful friction point to its real cause (skill, missing default, ignored or conflicting rule, user prompt, or workflow).
- **Desired Outcome:** Produce lean, transferable improvements that shorten future sessions. Look beyond individual incidents: when multiple turns share an underlying behavioral or structural pattern, surface it explicitly.

---

## 2. Operating Rules

- **Coverage first:** State any compacted or missing transcript range upfront before auditing. Never invent unseen turns.
- **Evidence only:** Ground every friction item in a turn number or verbatim quote; do not rationalize intent.
- **Inspect before proposing:** Read the actual `SKILL.md` of every invoked or relevant skill on disk (checking installed paths such as `~/.gemini/config/skills/<name>/SKILL.md`, `~/.claude/skills/<name>/SKILL.md`, `~/.agents/skills/<name>/SKILL.md`, or a local skills checkout—never assume `./skills/<name>/SKILL.md` exists in an unrelated repo) _before_ drafting skill edits. If unreadable, tag the item `[Target file not inspected; verify exact section before applying]`.
- **Skip clean turns:** Omit turns that succeeded on the first try; keep friction items in **chronological order**.
- **Fix before adding:** For `IGNORED_INSTRUCTION`, strengthen or clarify the existing rule (`replace`); never add a duplicate.
- **Earn a standing rule:** Propose a Standing Guideline only when friction recurred across turns or the user stated it as a general rule. Never promote a single-incident `WORKFLOW_OR_TOOLING` mistake to a standing guideline or disguise it as an emergent rule.
- **Keep it transferable:** Strip all project-specific names, file paths, endpoints, and symbols from proposed wording.
- **Review before write:** Present all findings and exact wording for approval before modifying any file or Gist.

---

## 3. Pre-Flight: Private Gist Consent & Transcript Coverage

Complete both checks before running Section 4.

### A. Private Standing Guidelines Gist (`agent-standing-guidelines.md`)

Personal standing guidelines live in a standardized private GitHub Gist named `agent-standing-guidelines.md` (optional prerequisite: `gh` CLI authenticated via `gh auth login` with the `gist` OAuth scope).

1. **Ask permission and stop:** Unless the user already stated their Gist preference in the prompt, ask whether to access (or create, after review) `agent-standing-guidelines.md` via `gh`, or to work without it. **End your turn and wait for the reply before auditing.**
2. **If declined or opt-out:** Do not read, create, or update any Gist. Proceed with Section 4; still print any recurring `MISSING_GUIDELINE` wording labeled `(Standing-guideline sync skipped by user choice — copy-only)`.
3. **If approved:**
   - Verify `gh auth status` confirms login, `gist` scope, and network reachability. If missing, unauthenticated, lacking `gist` scope, or blocked by a sandbox, report the exact blocker (for example, `gh auth login` or `gh auth refresh -s gist`), ask whether to wait or continue without the Gist, and stop.
   - Locate private matches across all pages:
     `gh api --paginate gists --jq '.[] | select(.files["agent-standing-guidelines.md"] != null and .public == false) | .id'`
   - If more than one ID matches, stop and list the IDs so the user chooses one.
   - If one match exists, read it raw and read-only (`gh gist view <id> -f agent-standing-guidelines.md -r`).

### B. Transcript Coverage & On-Demand Extraction

1. If the full conversation is visible in context, audit it directly.
2. If earlier turns were compacted or missing:
   - If shell access outside the workspace is unavailable (no-shell or workspace-jailed sandbox), proceed with visible context and state the exact gap upfront.
   - Otherwise, locate the active harness's local session log (Antigravity `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`, Claude Code `~/.claude/projects/<encoded-cwd>/<session-id>.jsonl`, or Codex `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`).
   - Sample across distinct record types (not only lines 1–3, which may be metadata or operation records) to confirm user, assistant, and tool fields, then run a read-only inline command (`python3 -c ...`, creating no files in the workspace) extracting `(turn_index, role, text, tool_names)` with truncated tool payloads.
   - If no transcript is accessible, state the exact coverage gap upfront before Section 4.

---

## 4. Retrospective Report

Produce these four subsections in order. Before replying, silently check (never print the checklist) that: (a) every concrete proposal cites a friction `F#` and would have prevented it, (b) zero project-specific names/paths/endpoints/symbols appear in proposed text, (c) no existing inspected rule is duplicated, (d) no single-incident `WORKFLOW_OR_TOOLING` error became a standing or disguised rule, and (e) friction rows are in chronological order.

### Friction & Root-Cause Table (Chronological)

Retain only turns where the user corrected, redirected, rejected/modified skill output, or clarified a preference (`F1`, `F2`, ... in chronological order).

| ID  | Turn & Evidence | Initial Action -> Final Accepted Resolution | Root Cause & Fault | Mechanism (Why It Happened) |
| :-- | :-------------- | :------------------------------------------ | :----------------- | :-------------------------- |

Use fault strictly from evidence (`Agent`, `User`, `Skill`, `Environment`) and categories: `SKILL_GAP`, `MISSING_GUIDELINE`, `IGNORED_INSTRUCTION`, `CONFLICTING_INSTRUCTIONS`, `PROMPT_AMBIGUITY`, `WORKFLOW_OR_TOOLING`, `OTHER` (define), `ONE_OFF` (note here, exclude from Concrete, Actionable Improvements).

### Concrete, Actionable Improvements

Inspect relevant `SKILL.md` files first. If no friction warrants a change, write `No changes needed.` and skip Section 6. Otherwise rank items within each bucket by expected turns saved (`High` / `Medium` / `Low`) with fields: `Ref` (`F#`), `Target`, `Operation` (`add` / `replace` / `delete`), `Impact`, and `Exact text` (no vague advice).

1. **Skill & Instruction Updates:** Resolved skill or instruction path (or name + `[Target file not inspected; verify exact section before applying]`) and exact wording.
2. **Standing Guidelines (`agent-standing-guidelines.md`):** Crisp, positive bounded imperatives (`When [situation], default to [behavior]. Not when [boundary].`). If Gist sync was skipped, provide copy-ready wording labeled `(Standing-guideline sync skipped by user choice — copy-only)` and propose no Gist write.
3. **User Prompting Adjustments:** Specific upfront constraints or habits for future prompts.

### Emergent Patterns

Surface cross-cutting structural, behavioral, or workflow patterns visible across multiple turns (free-form synthesis—not forced into per-item edit fields, and never a catch-all for single-incident `ONE_OFF` or `WORKFLOW_OR_TOOLING` slips). Omit if none genuinely appear.

### Reconcile & Prune

Compare proposals against inspected skills and (when approved) the retrieved `agent-standing-guidelines.md`. Flag redundant, contradictory, overly specific, or superseded rules and propose exact merges or deletions. If no skills or standing guidelines were available, state that explicitly.

---

## 5. Edge Cases

| Situation                                        | Action                                                                                                                                             |
| :----------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Zero actionable friction / `ONE_OFF` only**    | Report `No changes needed.` in Concrete, Actionable Improvements, omit Emergent Patterns if none, reconcile only if visible rules conflict, skip 6 |
| **Single-turn session**                          | Audit only if an explicit correction/redirection occurred; otherwise report `No changes needed.`                                                   |
| **Unrelated repository cwd**                     | Resolve installed skill paths rather than targeting a non-existent `./skills/` folder; if symlinked to a skills source repo, note redeploy/verify  |
| **Network/sandbox blocks `gh` or transcript IO** | State the exact boundary, continue with visible context and opt-out path, and never fabricate missing data                                         |

---

## 6. Apply Approved Changes (Post-Approval Only)

Execute only after the user reviews Section 4 and explicitly approves specific edits (skip if nothing was proposed):

1. Apply only explicitly approved local skill edits at their verified path. When editing inside a skills source repository, note that `./scripts/deploy.sh` and `./scripts/verify.sh` should be run afterward; do not stage, commit, or push Git changes automatically.
2. If standing-guideline edits are approved and Gist access is active, stage the updated text in a temporary file outside the workspace (`TMP=$(mktemp)` with `trap 'rm -f "$TMP"' EXIT`):
   - Create (if absent): `gh gist create -f agent-standing-guidelines.md -d "Personal AI agent standing guidelines" - < "$TMP"` (never pass `--public`).
   - Update (if present): `gh gist edit <gist-id> -f agent-standing-guidelines.md "$TMP"`.
3. Report the exact changes applied and any items intentionally skipped.
