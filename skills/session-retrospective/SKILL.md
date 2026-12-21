---
name: session-retrospective
description: Audits a completed conversation to extract where and why execution diverged from user intent, and proposes concrete updates to skills, personal standing guidelines (stored in a standardized private GitHub Gist), and user prompting. Invoke manually at the end of a session to reduce future multi-turn correction loops. Do not use for compiling session documentation or notes (use conversation-notes) or for mid-task debugging.
---

# Session Retrospective

Audit the conversation to extract where and why execution diverged from user intent, and propose ready-to-apply improvements to skills, personal standing guidelines, and user prompting. Never modify any file or GitHub Gist until the user approves specific edits.

---

## 1. Context: Problem, Intent, and Desired Outcome

- **The Problem:** Sessions stretch into multi-turn correction loops when an instruction is misread, a skill misses an edge case, or a personal default is missing. Raw memory dumps grow stale and noisy instead of fixing root causes.
- **Intent:** Extract the exact gap between the agent's initial action and the accepted resolution. Audit the transcript honestly and trace each friction point to its real cause (skill, missing default, ignored or conflicting rule, user prompt, or tooling).
- **Desired Outcome:** Deliver lean, transferable updates that shorten future sessions. Surface cross-turn patterns and proven techniques alongside individual fixes.

---

## 2. Operating Rules

- **Coverage first:** State any compacted or missing transcript range upfront before auditing. Never invent unseen turns.
- **Evidence only:** Ground every friction item in a turn number or verbatim quote. Never rationalize intent.
- **Inspect before proposing:** Read the actual `SKILL.md` of every invoked or relevant skill on disk before drafting skill edits. Check installed paths (`~/.gemini/config/skills/<name>/SKILL.md`, `~/.claude/skills/<name>/SKILL.md`, `~/.agents/skills/<name>/SKILL.md`) or a local skills checkout rather than assuming `./skills/` exists in an unrelated repo. If a file is unreadable, tag the item `[Target file not inspected; verify exact section before applying]`.
- **Skip clean turns:** Omit routine turns that succeeded on the first try unless a turn demonstrates a reusable technique worth codifying under **Validated Wins to Codify**. Keep friction rows in **chronological order**.
- **Fix before adding:** For `IGNORED_INSTRUCTION`, strengthen or clarify the existing rule (`replace`) instead of adding a duplicate.
- **Earn a standing rule:** Propose a Standing Guideline only when friction recurred across turns or the user stated a general preference. Never promote a single-incident `WORKFLOW_OR_TOOLING` mistake to a standing guideline or disguise it as an emergent rule.
- **Keep it transferable:** Strip all project-specific names, file paths, endpoints, and symbols from proposed wording.
- **Review before write:** Present all findings and exact wording for approval before modifying any file or Gist.

---

## 3. Pre-Flight: Transcript Coverage & Private Gist Policy

### A. Transcript Coverage & On-Demand Extraction

1. If the full conversation is visible in context, audit it directly.
2. If earlier turns were compacted or missing:
   - If shell access outside the workspace is unavailable, proceed with visible context and state the exact gap upfront.
   - Otherwise, locate the active harness's local session log (Antigravity `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`, Claude Code `~/.claude/projects/<encoded-cwd>/<session-id>.jsonl`, or Codex `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`).
   - Sample across distinct record types to confirm user, assistant, and tool fields, then run a read-only inline command (`python3 -c ...`, creating no files in the workspace) extracting `(turn_index, role, text, tool_names)` with truncated tool payloads.
   - If no transcript is accessible, state the exact coverage gap upfront before Section 4.

### B. Private Standing Guidelines Gist (`agent-standing-guidelines.md`)

Personal standing guidelines live in a private GitHub Gist named `agent-standing-guidelines.md` so personal defaults stay separate from public skill repositories (optional prerequisite: `gh` CLI authenticated with the `gist` OAuth scope).

1. **Audit first (do not stall on Turn 1):** Never block the transcript audit waiting for Gist consent.
   - **If the user already approved Gist access in the prompt:** Read the private Gist read-only before Section 4 so you can reconcile against existing guidelines immediately (steps below).
   - **If the user declined Gist access:** Never run `gh` commands. Run Section 4 directly and label any Standing Guideline proposals `(Standing-guideline sync skipped by user choice — copy-only)`.
   - **If the user did not state a Gist preference:** Run the read-only transcript audit and present Section 4 immediately without touching `gh`. Only if Section 4 proposes a Standing Guideline (or needs Gist reconciliation), ask at the end of Section 4 whether to read/reconcile and update `agent-standing-guidelines.md` via `gh`, or keep those rules copy-only.
2. **Reading the Gist (only after explicit user approval):**
   - Check `gh auth status` for login, `gist` scope, and network reachability. If blocked or missing scope, report the exact fix (such as `gh auth login` or `gh auth refresh -s gist`) and continue with copy-only output.
   - Locate private matches across all pages:
     `gh api --paginate gists --jq '.[] | select(.files["agent-standing-guidelines.md"] != null and .public == false) | .id'`
   - If more than one ID matches, stop and list the IDs so the user picks one.
   - If one match exists, read it raw and read-only (`gh gist view <id> -f agent-standing-guidelines.md -r`).

---

## 4. Retrospective Report

Produce these four subsections in order. Before replying, check silently (never print the checklist) that:

- Every friction-based proposal cites an `F#` and would have prevented it.
- Zero project-specific names, file paths, endpoints, or symbols appear in proposed wording.
- No existing inspected rule is duplicated.
- No single-incident `WORKFLOW_OR_TOOLING` error became a standing or disguised rule.
- Friction rows are in chronological order.

### Friction & Root-Cause Table (Chronological)

Retain only turns where the user corrected, redirected, rejected or modified skill output, or clarified a preference (`F1`, `F2`, ... in chronological order).

| ID  | Turn & Evidence | Initial Action -> Final Accepted Resolution | Root Cause & Fault | Mechanism (Why It Happened) |
| :-- | :-------------- | :------------------------------------------ | :----------------- | :-------------------------- |

Assign fault strictly from evidence (`Agent`, `User`, `Skill`, `Environment`) and categories: `SKILL_GAP`, `MISSING_GUIDELINE`, `IGNORED_INSTRUCTION`, `CONFLICTING_INSTRUCTIONS`, `PROMPT_AMBIGUITY`, `WORKFLOW_OR_TOOLING`, `OTHER` (define), `ONE_OFF` (record here; exclude from Concrete, Actionable Improvements).

### Concrete, Actionable Improvements

Inspect relevant `SKILL.md` files first. If no friction or validated win warrants a change, write `No changes needed.` and skip Section 6. Otherwise rank items within each bucket by expected turns saved (`High` / `Medium` / `Low`) with fields: `Ref` (`F#` or `W#`), `Target`, `Operation` (`add` / `replace` / `delete`), `Impact`, and `Exact text` (no vague advice).

1. **Skill & Instruction Updates:** Resolved file path (or skill name + `[Target file not inspected; verify exact section before applying]`) and exact wording. For high-blast-radius proposals affecting global instructions or core skill contracts based on one session (`N = 1`), recommend validating candidate wording with `ab-trial` before committing.
2. **Standing Guidelines (`agent-standing-guidelines.md`):** Crisp, positive bounded imperatives (`When [situation], default to [behavior]. Not when [boundary].`). If Gist access was skipped or not yet approved, provide copy-ready wording and ask whether to read/reconcile and update the private Gist.
3. **User Prompting Adjustments:** Specific upfront constraints or habits for future prompts.

### Emergent Patterns & Validated Wins

- **Emergent Patterns:** Surface cross-cutting structural, behavioral, or workflow patterns visible across multiple turns. Never use this section as a catch-all for single-incident `ONE_OFF` or `WORKFLOW_OR_TOOLING` slips. Omit if none appear.
- **Validated Wins to Codify (optional, max 2 items, labeled `W1`, `W2`):** Record a reusable technique that succeeded on the first try only when concrete session evidence proves its value (never generic praise). Omit if none warrant codifying.

### Reconcile & Prune

Compare proposals against inspected skills and (when approved) the retrieved `agent-standing-guidelines.md`. Flag redundant, contradictory, overly specific, or superseded rules and propose exact merges or deletions. If Gist reconciliation is pending user approval or skipped, state that explicitly.

---

## 5. Edge Cases

| Situation                                        | Action                                                                                                                                      |
| :----------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------ |
| **Zero actionable friction / `ONE_OFF` only**    | Report `No changes needed.` in Concrete, Actionable Improvements, omit Emergent Patterns unless validated wins exist, skip Section 6.       |
| **Single-turn session**                          | Audit only if an explicit correction, redirection, or validated win occurred; otherwise report `No changes needed.`                         |
| **Unrelated repository cwd**                     | Resolve installed skill paths rather than targeting a missing `./skills/` folder; if symlinked to a skills source repo, note deploy/verify. |
| **Network/sandbox blocks `gh` or transcript IO** | State the exact boundary, continue with visible context and copy-only standing guidelines, and never fabricate missing data.                |

---

## 6. Apply Approved Changes (Post-Approval Only)

Execute only after the user reviews Section 4 and explicitly approves specific edits (skip if nothing was proposed):

1. Apply only explicitly approved local skill edits at their verified paths. When editing inside a skills source repository, run its deployment and verification checks (such as `./scripts/deploy.sh` and `./scripts/verify.sh`) and hand Git staging or commits to `commit-scribe` (optional) with the user's exact Git words. Without `commit-scribe`, leave changes uncommitted and report them.
2. If standing-guideline edits are approved and Gist access is authorized, stage the updated text in a temporary file outside the workspace (`TMP=$(mktemp)` with `trap 'rm -f "$TMP"' EXIT`):
   - Create (if absent): `gh gist create -f agent-standing-guidelines.md -d "Personal AI agent standing guidelines" - < "$TMP"` (never pass `--public`).
   - Update (if present): `gh gist edit <gist-id> -f agent-standing-guidelines.md "$TMP"`.
3. Report the exact changes applied and any items intentionally skipped.
