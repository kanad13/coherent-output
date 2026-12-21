---
name: articulation-review
description: Reviews document articulation, formatting, and structural organization from user comments or autonomous scans. Proposes three inline alternatives for high-friction passages using worth-the-squeeze thresholding, and finalizes selections. Use when documents have sound content but poor clarity, structure, or layperson readability. Do not use for creating new documents from scratch.
---

# Articulation Review

Help the user improve document clarity, logical sequence, and structure without altering substantive meaning. Review documents either from explicit feedback (such as `[LOOKOUT: ...]` annotations) or through an autonomous diagnostic scan when widespread articulation defects obstruct layperson comprehension. Apply cognitive-clarity-refactor principles to reorganize content, and gate every proposed edit through the worth-the-squeeze skill to ensure changes resolve critical friction rather than introducing cosmetic churn.

## 1. Read the Document and Establish the Stage

- Read the full document before proposing local changes. Identify its purpose, audience, governing instructions, and relevant repository context.
- Identify the requested stage: initial review, another round of options, or finalization of selections. A request for options keeps the original text; a request to apply preferences produces final content.
- Inspect uncommitted changes before editing. When commits are part of the agreed workflow, preserve the annotated draft first (see Commit Points). Keep drafts in Git or designated scratchpad paths.
- For a finalization request, read the earlier concerns and the new selections, then continue at Step 6. Generate another set of options only when requested.

## 2. Understand Feedback and Audit Related Text

- Treat annotations that start with "[LOOKOUT" as user feedback, including "[LOOKOUT: ...]".
- Steelman each comment: explain what the user wants the reader to understand, what currently obstructs that understanding, and what a successful revision must achieve.
- If there are no annotations, use the user's stated concerns and accepted feedback from the conversation to review each bullet and section. Identify additional issues through judgment, with evidence from the text.
- Turn compound concerns into atomic, positive writing instructions. Give each issue a stable identifier and record its affected passage and acceptance criteria (the checks that show the revision meets the user's concern) in a working inventory outside the final document.
- Audit the full document for the same underlying problem before drafting. Extend a clarity principle where it applies; keep a scenario-specific preference local to that scenario.
- Read later feedback as a refinement of the earlier choice. For example, if the user selects an option and requests a shorter second sentence, apply that option with the requested sentence change.

Useful inventory instructions include:

- Explain a technical concept's practical meaning and why it matters to the reader before implementation detail. Add a short, familiar analogy or example when it makes the concept easier to understand. Keep the explanation simple using only familiar terms.
- At first use in the file, place a short, plain-language explanation beside an unfamiliar term or acronym. Explain only what the reader needs for the passage. Use familiar words and leave secondary details for later. Explain the term once per file unless the user requests repetition.
- Explain why a decision matters and state the conditions under which a mechanism or action applies.
- Flag rhetorical LLM slop and melodramatic framing for direct rewrites: foil or hidden-truth setups ("Three costs get skipped", "hides/masks the real", "sounds simple on paper"), negation-contrast formulas ("not X, but Y", "isn't X; it's Y", "less X, more Y"), teaser colons ("The main takeaway is simple:"), hypothetical stage-setting ("Ask X, and Y"), dramatic pivots or clichés ("flips X from A to B", "heavy lifting"), and em-dash interrupters. Keep negation for literal factual boundaries and preserve exact domain terms.
- Match structure to the artifact. For a substantial explanation, establish the whole subject and main relationships before adding mechanisms and detail; each revisit must add understanding. The progressive-documentation skill can help if available. Use cognitive-clarity-refactor for dense Markdown that needs its bullet hierarchy, with single-thought child bullets and useful decision tables. Preserve paragraphs, procedures, and required templates where appropriate.

## 3. Decide Which Changes Add Value

- Use the worth-the-squeeze skill to assess candidate changes. For each issue, record the current defect, reader benefit, editing effort, and risk of changing meaning.
- Propose changes that resolve confusion, inconsistency, unsupported certainty, missing explanation, or obstructive structure. Retain useful text when the improvement is marginal.
- Include both pursued changes and significant decisions to leave text alone in the inventory. Keep this assessment proportionate to the document.
- If a correction depends on unfamiliar external facts, use the web-research skill to verify them with primary sources. A wording review alone does not establish legal, technical, or numerical facts.

## 4. Write and Insert Three Alternatives

- For each worthwhile issue, write three alternatives that differ meaningfully in structure, emphasis, or detail. Explain removal or relocation when that resolves a structural problem better than rewording.
- Preserve facts, commitments, conditions, dependencies, and the source's degree of certainty. Keep unresolved questions visible. Flag any alternative that changes substance or requires a decision beyond wording.
- Use the cognitive-clarity-refactor skill when restructuring dense Markdown into clear bullets. Apply the user's approved changes while retaining the skill's preservation checks for unaffected information.
- Use selected STE100 and Google developer-documentation principles: one main idea per active, present-tense, right-branching sentence (actor and action first, caveats after, explicit causal links, varied length with most sentences under 25 words; split tangles instead of dropping qualifiers), direct verbs over nominalizations, ≤3-word noun stacks, explicit referents, defined terms, American English spelling (unless quoting verbatim external/legal text or asked for another locale), and preserved uncertainty. Choose concrete verbs and measurable claims over corporate or AI filler: write `use` rather than `utilize`, `to` rather than `in order to`, and state the exact guarantee instead of vague praise (`robust`, `seamless`), while keeping any word carrying an exact technical meaning in its field. State points directly without rhetorical framing: cut setup sentences ("with this we can...", "looks simple on paper"), negation-contrast formulas ("not just X, but Y", "isn't X; it's Y"), ornamental metaphors, and em-dash interrupters. Keep negation for literal factual boundaries. Treat a Gunning Fog aim near 10 as an informal diagnostic; do not claim a measured score or full compliance. Check every alternative against these writing principles and its passage-specific acceptance criteria. Confirm clear actors and references, consistent terms, sufficient explanation, appropriate certainty, and preserved conditions.
- Insert the alternatives beside the original passage. Retain the user's comment and label each option with its issue identifier:

```markdown
- Original passage [LOOKOUT: user concern]
  - [R01 · Option 01 - First alternative.]
  - [R01 · Option 02 - Second alternative.]
  - [R01 · Option 03 - Third alternative.]
```

- When there is no comment, add a brief "[LOOKOUT: ...]" concern before the options. Identify the exact span for a multi-bullet replacement. Follow the document's stated nesting limit; otherwise use at most three list levels. Put longer replacements in labeled blocks beside the affected span.
- Preserve tables, code blocks, diagrams, and equations in their native format. Place proposals for those elements beside them.

## 5. Save the Review and Return It to the User

- Check that every pursued issue has three options, the source and comments remain intact, and each option satisfies the inventory.
- When commits are part of the agreed workflow, commit the review before presenting it (see Commit Points).
- Link the review documents and summarize the substantive concerns. Return the options for deliberation; leave them in place until the user selects wording or delegates the choice.

## 6. Apply Selections and Further Feedback

- Match each selection and follow-up comment to its issue identifier. Apply the selected text with any requested refinement.
- If the user requests another round of alternatives, return to Steps 2–5 for those issues and retain wording already settled elsewhere.
- Reconcile linked choices, such as repeated terminology or section labels, while preserving the selected meaning. Explain a material reconciliation in the completion report.
- If the user delegates a choice, select the strongest wording against the inventory and value assessment. Ask only when conflicting instructions leave a material decision unresolved.
- Replace the affected passages with the selected wording. Remove resolved review comments, unused alternatives, issue labels, and temporary review instructions. Preserve literal examples and instructions that belong to the document.
- Capture useful new context in a separate scratch file. Mark inference separately from confirmed facts, surface deferred insights when requested, and incorporate them within the user's authorized scope.

## 7. Verify, Synchronize, and Commit Final Content

- Compare the result with the baseline and selections. Confirm that every comment is resolved, unchanged facts and constraints remain, and the final wording satisfies the inventory.
- After accepted multi-file changes, check related files for drift and apply the same value test to related edits. Retain unaffected material. Tell the user that a repository-wide drift check is available; start one only when asked.
- Check formatting, links, protected elements, and remaining review residue. Use markdown-audit when navigation or link changes warrant it; run other available checks in proportion to the change.
- Report the changed files, key decisions, verification results, and commit status.

## Commit Points & Scope Discipline

- **Commit points:** the draft before editing, the review before presenting, and the final content. At each one, activate commit-scribe with the user's Git instructions in their own words; it decides whether to commit or push. Without it, report that nothing was committed.
- **Supporting skills:** read a named skill from the available catalog when its step applies. A missing optional skill falls back to the local rules above. A missing worth-the-squeeze is named in the completion report as not performed.
- **Authority:** a review request does not authorize publication, external messages, or edits across unrelated repositories.
