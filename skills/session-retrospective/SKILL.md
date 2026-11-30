---
name: session-retrospective
description: Audits a completed conversation to extract where and why execution diverged from user intent, and proposes concrete updates to skills, personal standing guidelines (stored in a standardized private GitHub Gist), and user prompting. Invoke manually at the end of a session to reduce future multi-turn correction loops. Do not use for compiling session documentation or notes (use conversation-notes) or for mid-task debugging.
---

# Session Retrospective

Run a structured, evidence-grounded retrospective on the conversation so far. Extract the exact delta between initial agent actions and the final accepted resolutions, diagnose root causes neutrally, and propose ready-to-use updates to skills, personal standing guidelines, and user prompting—without modifying any files or external resources until the user approves.

---

## 1. Pre-Flight: Private Gist Consent & Transcript Coverage

Complete both checks before analyzing the session.

### A. Private Standing Guidelines Gist (`agent-standing-guidelines.md`)

Personal standing guidelines live in a standardized private GitHub Gist named `agent-standing-guidelines.md` owned by the logged-in GitHub user, keeping personal learnings private and out of shared repositories.

1. **Ask permission first:** Ask the user whether to access (or create, after review) their private GitHub Gist `agent-standing-guidelines.md` via the GitHub CLI (`gh`), or to work without it.
2. **If the user chooses to work without it (or declines):** Do not retrieve, create, or update any Gist. Proceed normally with the rest of the retrospective (friction table, skill updates, user prompting adjustments, skill pruning, and emergent patterns).
3. **If the user approves Gist access:**
   - Verify `gh` is installed and authenticated (`gh auth status`).
   - If `gh` is missing or not logged in, tell the user to install `gh` and run `gh auth login`, then ask whether to wait or continue without the Gist.
   - If authenticated, locate an existing private Gist containing `agent-standing-guidelines.md` (`gh gist list`) and read its contents (`gh gist view <id>`) read-only for Section 3 reconciliation. Do not create or edit any Gist until Section 5.

### B. Transcript Coverage & On-Demand Extraction

1. If the entire conversation is visible in context, analyze it directly.
2. If earlier turns were compacted, summarized, or are missing from context:
   - Locate the active harness's local session transcript (for example, Antigravity `transcript.jsonl`, Claude Code `~/.claude/projects/.../*.jsonl`, or Codex session JSONL).
   - Inspect 2–3 sample lines first to confirm the current schema.
   - Run a read-only inline command (such as `python3 -c ...`, writing no persistent scripts or temporary files into the workspace) that extracts only `(turn_index, role, text, tool_names)` and truncates large tool outputs so the history fits cleanly in context.
   - If no local transcript is accessible, proceed with visible context and state the exact coverage gap at the top of the report.

---

## 2. Operating Rules

- **Coverage first:** If any portion of the conversation could not be inspected, state that gap before Section 1 of the output.
- **Evidence & neutrality:** Cite a turn number or verbatim quote for every finding. Attribute fault strictly to what the evidence shows (`Agent`, `User`, `Skill`, or `Environment`). Never invent or rationalize intent.
- **Skip clean turns:** Ignore turns that succeeded on the first try.
- **Fix before adding:** If an existing rule or skill already covered the case (`IGNORED_INSTRUCTION`), propose a targeted edit (reword, strengthen, or clarify) to that existing rule—never add a duplicate.
- **Earn a standing rule:** Propose a new standing guideline only if the friction recurred across turns or the user explicitly stated the preference as a general rule. Never promote a single-incident `WORKFLOW_OR_TOOLING` mistake to a standing guideline; use a skill update, a prompting adjustment, or mark it `ONE_OFF`.
- **Transferable wording:** Strip all project-specific names, file paths, endpoints, and symbols from proposed recommendations so they apply cleanly in unrelated future sessions.
- **No vague advice:** Provide exact, ready-to-use wording—never generic tips like "be clearer" or "improve the skill."
- **Review before write:** Present all findings and proposals for review. Do not edit local files or the private Gist until the user explicitly approves.

---

## 3. Deliverable Format

Produce the retrospective in four sections:

### 1. Friction Table

One row per friction point in chronological order:

`| # | Turn / Quote | Initial Action | Desired Resolution | Root Cause | Fault |`

Root cause categories:

- `SKILL_GAP`: An invoked skill had vague, incomplete, or misaligned instructions.
- `MISSING_GUIDELINE`: A recurring personal preference or working default was unknown upfront.
- `IGNORED_INSTRUCTION`: A rule or guideline already existed in context, but the agent did not follow it.
- `CONFLICTING_INSTRUCTIONS`: Two loaded instructions, guidelines, or skills disagreed with no clear precedence.
- `PROMPT_AMBIGUITY`: The user's initial prompt omitted a key constraint, target, or goal.
- `WORKFLOW_OR_TOOLING`: A structural issue in sequencing, approval gates, or tooling.
- `ONE_OFF`: A quirk strictly unique to this session (record briefly here, then exclude from Section 2).
- Define a custom category only if none of the above fit accurately.

### 2. Ranked Recommendations

Order all non-`ONE_OFF` recommendations by expected turns saved (`High` / `Medium` / `Low`). If nothing warrants a change, write `No changes needed.`

For each recommendation, specify:

- **Ref:** Friction Table `#`
- **Target:** `skills/<name>/SKILL.md`, `Personal standing guidelines (agent-standing-guidelines.md)`, or `User prompting`
- **Operation:** `add` / `replace` / `delete`
- **Impact:** `High` / `Medium` / `Low`
- **Exact text:** Ready-to-use wording. Write standing guidelines as positive imperatives with a boundary: `When [situation], [do this]. Not when [boundary].`

_(If working without the Gist, omit `Personal standing guidelines (agent-standing-guidelines.md)` updates or note that Gist sync was skipped by user choice.)_

### 3. Prune & Reconcile

Compare proposals against all loaded/visible skills and (when Gist access was approved) the retrieved `agent-standing-guidelines.md`. Flag any existing items that are redundant, contradictory, overly narrow, or superseded, and propose exact merges or deletions. If no skills or standing guidelines were available, state that explicitly.

### 4. Emergent Patterns

Surface structural flaws, recurring meta-patterns, or workflow shifts not captured above. Omit this section if none exist.

---

## 4. Pre-Output Check (Do Not Print)

Before replying, verify every recommendation against four checks and revise or drop any item that fails:

1. Does it cite a Friction Table `#` and would it actually have prevented that friction?
2. Is the proposed wording completely free of project-specific names, file paths, endpoints, and symbols?
3. Does it avoid duplicating any existing skill or standing guideline?
4. Did it avoid promoting a single-incident `WORKFLOW_OR_TOOLING` error to a standing guideline?

---

## 5. Apply Approved Changes (Post-Approval Only)

After the user reviews the proposals and specifies what to apply:

1. Apply only approved local skill edits.
2. If the user approved standing-guideline changes and Gist access is active:
   - If `agent-standing-guidelines.md` does not yet exist, create a **private** Gist (`gh gist create <temp-file> -f agent-standing-guidelines.md -d "Personal AI agent standing guidelines"` — never pass `--public`) and remove the temp file afterward.
   - If it exists, update it (`gh gist edit <gist-id> -f agent-standing-guidelines.md <temp-file>`) and remove the temp file afterward.
3. Report the exact changes applied and any items intentionally skipped.
