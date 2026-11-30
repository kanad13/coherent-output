---
name: session-retrospective
description: Audits a completed conversation to extract where and why execution diverged from user intent, and proposes concrete updates to skills, personal standing guidelines (stored in a standardized private GitHub Gist), and user prompting. Invoke manually at the end of a session to reduce future multi-turn correction loops. Do not use for compiling session documentation or notes (use conversation-notes) or for mid-task debugging.
---

# Session Retrospective

Conduct a thorough, evidence-grounded retrospective on the conversation so far. Focus on understanding where and why execution diverged from user intent so future sessions become shorter, cleaner, and more reliable—without modifying any files or external resources until the user approves.

---

## Context: The Problem, Intent, and Desired Outcome

- **The Problem:** Sessions with AI agents often stretch into long, multi-turn loops. The user gives an instruction, the agent interprets it in a way not intended—or applies a skill whose output misses the mark—and turns are burned correcting course. Dumping raw notes from these sessions into project-specific files or chronological memory logs does not solve this; they quickly become bloated, outdated, and noisy.
- **Intent:** Extract the exact delta between the agent's initial interpretation/action and the final instruction set that actually produced the desired result. Treat the transcript honestly and critically, identifying every meaningful point of friction—whether the fault lies in a skill, a missing behavioral default, an ignored or conflicting rule, user prompting, or a broader workflow issue.
- **Desired Outcome:** The output will be used directly to refine agent skills, maintain a lean set of personal cross-session standing guidelines, and improve how the user prompts. Because you understand this goal, think beyond rigid checklists: if you spot a recurring pattern, a structural flaw, or a type of improvement not explicitly listed below, surface it.

---

## Pre-Flight: Private Gist Consent & Transcript Coverage

Complete both checks before running Step 1.

### A. Private Standing Guidelines Gist (`agent-standing-guidelines.md`)

Personal standing guidelines live in a standardized private GitHub Gist named `agent-standing-guidelines.md` owned by the logged-in GitHub user. This isolates personal preferences to the user's private workspace and keeps shared repositories lean.

1. **Ask permission first:** Ask the user whether to access (or create, after review) their private GitHub Gist `agent-standing-guidelines.md` via the GitHub CLI (`gh`), or to work without it.
2. **If the user chooses to work without it (or declines):** Do not retrieve, create, or update any Gist. Proceed normally with the rest of the retrospective (Steps 1–4 for skills, user prompting, visible-skill pruning, and emergent patterns).
3. **If the user approves Gist access:**
   - Check that `gh` is installed and authenticated (`gh auth status`).
   - If `gh` is missing or not logged in, tell the user to install `gh` and run `gh auth login`, then ask whether to wait or continue without the Gist.
   - If authenticated, locate an existing private Gist containing `agent-standing-guidelines.md` (`gh api gists --jq '.[] | select(.files["agent-standing-guidelines.md"] != null and .public == false) | .id'`) and read it (`gh gist view <id>`) read-only for Step 4 reconciliation. Do not create or edit any Gist until Step 5.

### B. Transcript Coverage & On-Demand Extraction

1. If the full conversation is visible in context, analyze it directly.
2. If earlier turns were compacted, summarized, or are missing from context:
   - Locate the active harness's local session transcript (for example, Antigravity `transcript.jsonl`, Claude Code `~/.claude/projects/.../*.jsonl`, or Codex session JSONL).
   - Inspect 2–3 sample lines first to confirm the current schema.
   - Run a read-only inline command (such as `python3 -c ...`, writing no persistent scripts or temporary files into the workspace) that extracts `(turn_index, role, text, tool_names)` and truncates large tool payloads so the full session fits cleanly in context.
   - If no local transcript is accessible, proceed with visible context and state the exact coverage gap upfront before Step 1.

---

## Step 1: Build an Atomic Inventory of Friction & Deltas

### 1A. Complete Input Index

List every instruction, correction, preference, and skill/system input received in chronological order. Keep each item to one concise line using the format:

`[#] [Source: User / Skill / System / Other] — [Brief summary]`

### 1B. Friction & Delta List

Filter Step 1A to retain only the occasions where the user had to correct the agent, redirect the approach, reject or modify a skill output, or clarify a preference. Ignore turns that succeeded cleanly on the first try. For each friction point (`F1`, `F2`, ...), output:

- **Ref & Inputs:** The `[#]` reference(s) from 1A, a verbatim quote or turn number from the transcript, the user's exact instruction/preference, and any skill(s) invoked.
- **Initial Interpretation & Action:** How the agent initially understood the inputs and what it actually did.
- **Final Accepted Resolution:** The exact instruction set, adjustment, or behavior that finally achieved the desired outcome.

---

## Step 2: Diagnose Root Causes

For each entry (`F1`, `F2`, ...) in Step 1B, **explain why the divergence happened** and attribute fault strictly to what the evidence shows (`Agent`, `User`, `Skill`, or `Environment`). Use the categories below, or introduce your own if none fit accurately:

- `SKILL_GAP`: An invoked skill had vague, incomplete, or misaligned instructions.
- `MISSING_GUIDELINE`: A recurring personal preference, interpretation default, or working style was unknown upfront.
- `IGNORED_INSTRUCTION`: A rule or guideline already existed in context, but the agent did not follow it.
- `CONFLICTING_INSTRUCTIONS`: Two loaded instructions, guidelines, or skills disagreed with no clear precedence.
- `PROMPT_AMBIGUITY`: The user's initial input omitted a key constraint, context, or goal.
- `WORKFLOW_OR_TOOLING`: A structural issue in how the task was approached, sequenced, gated, or supported.
- `OTHER`: Any other root cause you identify (name and define it).
- `ONE_OFF`: A quirk strictly unique to this specific task (note it briefly here, then exclude it from Step 3).

---

## Step 3: Propose Concrete, Actionable Improvements

Translate all non-`ONE_OFF` findings into concrete, ready-to-use recommendations. If no friction warrants a change, state `No changes needed.` and skip to Step 4.

- **Fix before adding:** If an existing rule or skill already covered the case (`IGNORED_INSTRUCTION`), propose a targeted edit (reword, strengthen, or clarify) to that existing rule—never add a duplicate.
- **Earn a standing rule:** Propose a new Standing Guideline only if the friction recurred across turns or the user explicitly stated the preference as a general rule. Never promote a single-incident `WORKFLOW_OR_TOOLING` mistake to a standing guideline; use a skill update, a user prompting adjustment, or mark it `ONE_OFF`.
- **No vague advice:** Never write generic tips like "be clearer" or "improve the skill."
- **Keep it transferable:** Write every recommendation so it is context-independent. Strip out project-specific names, file paths, endpoints, symbols, or narrow examples that would not apply in unrelated future sessions.
- **Structured & ranked by impact:** Within each group below, rank items by expected turns saved (`High` / `Medium` / `Low`) and specify for each: `Ref` (`F#` from Step 1B), `Target`, `Operation` (`add` / `replace` / `delete`), `Impact`, and `Exact text`.

Group the findings and recommendations as follows:

1. **Skill Updates:** Name the specific skill (`skills/<name>/SKILL.md`) and provide the exact wording to add, replace, or delete.
2. **Standing Guidelines (`agent-standing-guidelines.md`):** For recurring behavioral or interpretation defaults, write crisp, positive imperatives with a boundary (for example, `When [situation/request], default to [desired behavior]. Not when [boundary].`). Focus on what to do rather than narrating past mistakes. _(If working without the Gist, omit Gist updates and note that standing-guideline sync was skipped by user choice.)_
3. **User Prompting Adjustments:** Specific habits, context, or constraints the user should state in future interactions to prevent back-and-forth.
4. **Other / Emergent Recommendations:** Any additional findings, workflow shifts, or meta-improvements that do not fit the buckets above but would meaningfully shorten future sessions or improve output quality. Omit if none.

---

## Step 4: Reconcile & Prune

Compare your proposals against all existing skills visible in context or on disk and (when Gist access was approved) the retrieved `agent-standing-guidelines.md`. Flag any existing items that are now redundant, contradictory, overly specific, or superseded, and propose exact merges or deletions to keep them lean. If no skills or standing guidelines were available, state that explicitly.

---

## Execution Rules & Pre-Output Check

- **Evidence only:** Ground every finding in specific evidence (turn number or verbatim quote) from the transcript; do not invent or rationalize intent.
- **Review before write:** Present all findings and proposed changes for review—do not modify any local files or the private Gist yet.
- **Pre-output check (do not print this checklist):** Before replying, verify every recommendation against four checks and revise or drop any failing item:
  1. Does it cite a Step 1B `F#` and would it actually have prevented that friction?
  2. Is the proposed wording completely free of project-specific names, file paths, endpoints, and symbols?
  3. Does it avoid duplicating any existing skill or standing guideline?
  4. Did it avoid promoting a single-incident `WORKFLOW_OR_TOOLING` error to a standing guideline?

---

## Step 5: Apply Approved Changes (Post-Approval Only)

After the user reviews the proposals and specifies what to apply:

1. Apply only explicitly approved local skill edits.
2. If the user approved standing-guideline changes and Gist access is active:
   - If `agent-standing-guidelines.md` does not yet exist, create a **private** Gist via stdin (`gh gist create -f agent-standing-guidelines.md -d "Personal AI agent standing guidelines" - < <temp-file>` — never pass `--public`) and delete the temp file afterward.
   - If it exists, update it (`gh gist edit <gist-id> -f agent-standing-guidelines.md <temp-file>`) and delete the temp file afterward.
3. Report the exact changes applied and any items intentionally skipped.
