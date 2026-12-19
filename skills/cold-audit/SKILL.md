---
name: cold-audit
description: Audits completed work by proposing a full slate of narrow checks, running user-selected cheaper auditors in isolated sandboxes without author context, and harmonizing findings. Use after finishing changes when self-review could miss drift, weak tests, or stale references. Do not use to compare competing options (ab-trial), audit conversation friction (session-retrospective), or commit changes (commit-scribe).
---

# Cold Audit

Verify every finished change with narrow, independent evidence before trusting it. Propose a numbered slate of falsifiable checks derived from the actual changes, run user-selected smaller auditors in isolated sandboxes without author rationale, and harmonize conflicting evidence before fixing confirmed defects.

## 1. Gate Before Auditing

Run `git status --porcelain` before creating sandboxes or launching auditors.

- If uncommitted changes exist, stop. Ask the user to commit them first (via `commit-scribe` or manually) or explicitly drop or ignore dirty files to audit `HEAD` only. Never run `git reset --hard`, `git checkout -- .`, or `git clean` automatically.
- If no `.git` folder exists, copy the workspace to `mktemp -d`, derive scope from the visible session record, and disclose compacted or missing history upfront.

## 2. Formulate Falsification Checks

Determine the change scope from committed edits since the session's starting Git ref. Use an explicit ref from the user when given; otherwise use the merge-base with the default branch or the commits made in this session (or the visible session record when Git is absent).

Frame every check as a concrete hypothesis that an auditor tries to **break or disprove**. Assign numbered IDs (`1.1`, `1.2`, `2.1`, ...) covering every distinct failure mode warranted by the diff.

Order categories in two tiers:

1. **Session-derived categories first:** Custom hypotheses targeting the riskiest behaviors, contracts, and migrations changed in this session.
2. **Baseline categories next:** Standard falsification suites (read installed skill criteria when available; otherwise use the inline criteria listed here):
   - Code and test integrity (`test-strategist`): run fault injection (temporarily breaking one behavior inside the sandbox to confirm tests fail) and check untested error or boundary paths.
   - Documentation, contracts, and drift (`repo-evergreen-sync`, `articulation-review`, `progressive-documentation`, `cognitive-clarity-refactor`): run documented commands to catch output or flag drift, verify comments explain _why_ rather than obvious mechanics, and flag filler or rhetorical framing (for example, vague claims or contrast-formula clichés).
   - Structure, links, and diagrams (`markdown-audit`, `mermaid-architect`, `d2-architect`): hunt for stale references after renames or moves, broken relative links or anchors, missing parent-index entries, and diagrams that fail syntax compilation.
   - Claims and external assumptions (`claim-validator`): seek counter-examples to empirical claims, API behavior, or benchmarks.

Pause and ask the user which checks to spawn (`all`, `all High`, `1.1, 1.2`, `all except 2.1`, or custom additions). Skip the pause only when explicitly instructed to proceed without asking.

## 3. Dispatch Isolated Falsifiers

Spawn one independent subagent per selected check on the host's cheapest, smallest fast model tier. If model selection is unavailable, use isolated default-model subagents. If subagents are unavailable, execute each check sequentially as a mechanical checklist and report that fallback.

- **Ephemeral sandboxes:** Give every executable or mutating check its own isolated workspace outside the repo (`git worktree add --detach <tmp> HEAD`, or a `mktemp -d` copy without Git). You may symlink unmodified dependency folders (`node_modules`, `.venv`) when commands need them, since symlinks stay writable on POSIX; forbid installing, upgrading, or modifying linked dependencies (or copy them when a check mutates dependencies). Pure text searches may run read-only.
- **Outside-sandbox ban:** Mutate freely inside the sandbox. Never write to the real home directory, remote Git origins, live databases, or external services.
- **Zero-rationale briefs:** State only the exact absolute sandbox path, target paths or commands, the single hypothesis to break, sliced rubric criteria, and required proof format. Require every auditor to `cd` into its sandbox before running commands, and strip all author excuses, history, and reassurance.
- **Sliced rubrics only:** When a named rubric skill is installed, read its `SKILL.md` and copy only the narrow check criteria or helper command needed. Never paste full workflow playbooks, editing protocols, or commit rules (such as `commit-scribe`). When a named rubric skill is absent, use the inline criteria from Section 2 and note that fallback in the brief.
- **Required evidence:** Require every auditor to return four fields:
  - `Status`: `PASS`, `FAIL`, or `BLOCKED`.
  - `Location`: exact `file:line` or command.
  - `Evidence`: exact command, exit code, raw output, or verbatim quote.
  - `Attempted Disproof`: the exact probe run to try to break the check (mandatory on `PASS` so vacuous reviews stand out).
- **Mandatory teardown:** Remove each temporary worktree with a standalone `git worktree remove --force <tmp>` command after collecting reports; do not bundle `rm -rf` or other commands into the same shell call. Use a separate `rm -rf <tmp>` only for non-Git `mktemp -d` copies, then confirm `git worktree list` shows only the main checkout and live `git status` did not change.

## 4. Harmonize, Break Ties, and Repair

1. **Evidence gate:** Drop any finding lacking reproducible proof (`UNSUPPORTED`), and treat a `PASS` with no recorded probe as unverified. Independently reproduce every `FAIL` and classify it as `CONFIRMED`, `FALSE_POSITIVE`, or `BLOCKED` (never passing).
2. **Cluster root causes:** Merge related findings into Consolidated Issues (`C1`, `C2`, ...) keeping all source auditor IDs.
3. **Authority precedence:** Resolve cross-tier conflicts in strict descending order. Style never overrides accuracy, working commands, or load-bearing qualifiers:
   1. Explicit user intent and session decisions.
   2. Repository governance and binding contracts (`AGENTS.md`, active architecture decision records, public schemas, CI gates).
   3. Observable runtime truth (exit codes, outputs, fault-injection-verified tests).
   4. Structural and cross-reference integrity (links, anchors, manifests, dependency tables, stale references).
   5. Style, clarity, and polish rules.
4. **Tie-breaker falsification:** State one falsifiable disambiguating question whenever conflicting findings share the same tier or factual ambiguity persists. Launch 2–3 targeted tie-breaker auditors in fresh ephemeral sandboxes (maximum 1 round per ambiguity), having one probe Hypothesis A to break callers or contracts and another probe Hypothesis B. Adopt the empirically surviving option, or escalate genuine design forks to the user instead of guessing.
5. **Sequenced repair and re-verification:** Fix confirmed, unambiguous defects in dependency order (contracts, code, and renames -> tests -> docs and prose -> formatting). Re-run affected falsification checks (maximum 1 re-audit pass) and any test or verification commands documented for the repository. Leave changes uncommitted (`commit-scribe` or the user owns Git). Report Scope & Coverage, Slate & Probes Run, Harmonized Ledger, Tie-Breakers / Escalations, and Rejected / Blocked Items.

## 5. Edge Cases

| Situation                                 | Action                                                                                 |
| :---------------------------------------- | :------------------------------------------------------------------------------------- |
| Dirty working tree                        | Stop and ask user to commit or discard or ignore; never auto-clean.                    |
| No `.git` directory                       | Copy to `mktemp -d`, scope from session record, state coverage gaps upfront.           |
| Every falsifier returns `PASS`            | Verify probes were non-vacuous, report the matrix, and make no cosmetic edits.         |
| Fault injection hits external side effect | Mark `BLOCKED` with the exact boundary; never claim defect sensitivity passed.         |
| Conflicting probes both stay plausible    | Escalate both options and their disproof evidence to the user; do not guess.           |
| Trivial edit with one deterministic test  | Run or propose that single check directly rather than fanning out redundant subagents. |
