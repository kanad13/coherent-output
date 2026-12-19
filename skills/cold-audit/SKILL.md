---
name: cold-audit
description: Audits completed work by proposing an uncapped slate of narrow checks, running user-selected cheaper auditors in isolated sandboxes without author context, and harmonizing findings. Use after finishing changes when self-review could miss drift, weak tests, or stale references. Do not use to compare competing options (ab-trial), audit conversation friction (session-retrospective), or commit changes (commit-scribe).
---

# Cold Audit

Treat every finished change as guilty until narrow, independent evidence clears it. Propose an uncapped slate of falsifiable checks, run user-selected smaller auditors in isolated sandboxes without author rationale, and harmonize conflicting evidence before fixing confirmed defects.

## 1. Gate Before Auditing

Run `git status --porcelain` before creating sandboxes or launching auditors.

- If uncommitted changes exist, stop. Ask the user to commit them first (via `commit-scribe` or manually) or explicitly drop/ignore dirty files (auditing `HEAD` only). Never run `git reset --hard`, `git checkout -- .`, or `git clean` automatically.
- If no `.git` folder exists, copy the workspace to `mktemp -d`, derive scope from the visible session record, and disclose compacted or missing history upfront.

## 2. Formulate Falsification Checks (Uncapped Slate)

Read the session diff (committed changes since the starting ref, or the session record without Git). Frame every check as a concrete hypothesis an auditor tries to **break or disprove**. Assign numbered IDs (`1.1`, `1.2`, `2.1`, ...) with no agent cap.

Order categories in two tiers:

1. **Session-derived categories first:** Bespoke hypotheses targeting the riskiest behaviors, contracts, and migrations changed in this session.
2. **Baseline skill-backed categories next:** Preset falsification suites backed by existing skills:
   - Code and test integrity (`test-strategist`: try to make tests stay green when behavior breaks; check untested error and boundary paths).
   - Documentation, contracts, and drift (`repo-evergreen-sync`, `articulation-review`, `progressive-documentation`, `cognitive-clarity-refactor`: try to make documented commands fail or diverge from prose; check commenting rules and rhetorical slop).
   - Structure, links, and diagrams (`markdown-audit`, `mermaid-architect`, `d2-architect`: hunt for stale references after renames or moves, broken links/anchors, index gaps, and invalid diagrams).
   - Claims and external assumptions (`claim-validator`: seek counter-examples to empirical claims, API behavior, or benchmarks).

Pause and ask the user which checks to spawn (`all`, `all High`, `1.1, 1.2`, `all except 2.1`, or custom additions). Skip the pause only when explicitly instructed to proceed without asking.

## 3. Dispatch Isolated Falsifiers

Spawn one independent subagent per selected check on the host's cheapest, smallest fast model tier. If model selection is unavailable, use isolated default-model subagents. If subagents are unavailable, execute each check sequentially as a mechanical checklist and report that fallback.

- **Ephemeral sandboxes:** Give every executable or mutating check its own isolated workspace outside the repo (`git worktree add --detach <tmp> HEAD`, or a `mktemp -d` copy without Git). Symlink unmodified dependency folders (`node_modules`, `.venv`) read-only when commands require them. Pure text searches may run read-only.
- **Outside-sandbox ban:** Mutate freely inside the sandbox. Never write to the real home directory, remote Git origins, live databases, or external services.
- **Zero-rationale briefs:** State only the target paths/commands, the single hypothesis to try to break, the sliced rubric criteria, and the required proof format. Strip all author excuses, history, and reassurance.
- **Sliced rubrics only:** Read the installed `SKILL.md` for any rubric skill and copy only the narrow check criteria or helper command needed. Never paste full workflow playbooks, editing protocols, or commit rules (such as `commit-scribe`).
- **Required evidence and negative logging:** Require every auditor to return `Status` (`PASS`, `FAIL`, or `BLOCKED`), `Location`, `Evidence` (exact command, exit code, raw output, or verbatim quote), and `Attempted Disproof` (the exact probe run when returning `PASS`, so vacuous checks stand out).
- **Mandatory teardown:** Remove every temporary worktree and directory (`git worktree remove --force <tmp>` and `rm -rf <tmp>`) after collecting reports. Confirm live `git status` did not change.

## 4. Harmonize, Break Ties, and Repair

1. **Evidence gate:** Drop any finding lacking reproducible proof (`UNSUPPORTED`), and treat a `PASS` with no recorded probe as unverified. Independently reproduce every `FAIL` and classify it as `CONFIRMED`, `FALSE_POSITIVE`, or `BLOCKED` (never passing).
2. **Cluster root causes:** Merge related findings into Consolidated Issues (`C1`, `C2`, ...) keeping all source auditor IDs.
3. **Authority precedence:** Resolve cross-tier conflicts in strict descending order: (1) explicit user intent and session decisions; (2) repository governance and binding contracts (`AGENTS.md`, active ADRs, public schemas, CI gates); (3) observable runtime truth (exit codes, outputs, sabotage-verified tests); (4) structural and cross-reference integrity (links, anchors, manifests, call graph, stale refs); (5) style, clarity, and polish rules. Style never overrides accuracy, working commands, or load-bearing qualifiers.
4. **Tie-breaker falsification:** When conflicting findings share the same tier or factual ambiguity persists, state one falsifiable disambiguating question and launch 2–3 targeted tie-breaker auditors in fresh ephemeral sandboxes (maximum 1 round per ambiguity). One probes Hypothesis A to break callers/contracts; one probes Hypothesis B. Adopt the empirically surviving option, or escalate genuine design forks to the user instead of guessing.
5. **Sequenced repair and re-verification:** Fix confirmed, unambiguous defects in dependency order (contracts, code, and renames -> tests -> docs and prose -> formatting). Re-run affected falsification checks (maximum 1 re-audit pass) and the repository's canonical verification command. Leave changes uncommitted (`commit-scribe` or the user owns Git). Report Scope & Coverage, Slate & Probes Run, Harmonized Ledger, Tie-Breakers / Escalations, and Rejected / Blocked Items.

## 5. Edge Cases

| Situation                                | Action                                                                                 |
| :--------------------------------------- | :------------------------------------------------------------------------------------- |
| Dirty working tree                       | Stop and ask user to commit or discard/ignore; never auto-clean.                       |
| No `.git` directory                      | Copy to `mktemp -d`, scope from session record, state coverage gaps upfront.           |
| Every falsifier returns `PASS`           | Verify probes were non-vacuous, report the matrix, and make no cosmetic edits.         |
| Sabotage hits external side effects      | Mark `BLOCKED` with the exact boundary; never claim defect sensitivity passed.         |
| Conflicting probes both stay plausible   | Escalate both options and their disproof evidence to the user; do not guess.           |
| Trivial edit with one deterministic test | Run or propose that single check directly rather than fanning out redundant subagents. |
