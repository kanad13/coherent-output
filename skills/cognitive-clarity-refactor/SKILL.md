---
name: cognitive-clarity-refactor
description: Refactors dense, complex, or disorganized text into scannable, hierarchical Markdown with zero loss of meaning. Use when reorganizing unstructured notes, walls of text, dense documentation, or complex technical runbooks. Do not use for code blocks, tables, or text requiring pure narrative voice.
---

# Cognitive Clarity Refactoring Engine

Execute this protocol to convert high-friction prose into structured, scannable documentation. You will split dense paragraphs into focused bullet clusters, enforce plain-language syntax, and retain all technical specifications, code fences, and architectural decisions verbatim.

---

## 1. Core Invariants

- **Semantic Fidelity Guarantee:** Retain every fact, technical constraint, dependency, and warning from the source text. Reorganize and clarify articulation.
- **Verbatim Asset Protection:** Treat code blocks, terminal sessions, mathematical equations, tables, and Mermaid definitions as protected assets. Do not rewrite code or table contents during prose refactoring.
- **Single-Thought Structure:** Restrict every child bullet to a single assertion or instruction.

---

## 2. Formatting Architecture

Structure all text using a strict two-tier hierarchical layout:

- **Section Framing Leads:** Begin major sections with an optional 1–2 sentence contextual overview before listing items.
- **Category Anchors:** Use standalone bold category anchors with zero trailing text on the anchor line:
  `- **Category Anchor:**`
- **Declarative Child Bullets:** Place each discrete assertion or action on an un-bolded child bullet indented directly beneath its category anchor:
  `  - Child declarative assertion or instruction.`
- **Single-Thought Invariant:** Limit each child bullet to exactly one complete assertion or action.
- **Branching Matrices:** If a concept involves two or more conditional states (`if... then... else`), convert it into a Markdown table instead of nested bullets.

---

## 3. The Tri-Standard Articulation Engine

Use selected STE100 and Google developer-documentation principles with a Gunning Fog aim near 10 as plain-language guidance. This workflow does not establish full ASD-STE100 conformance. A readability formula alone does not establish comprehension; report a score only if measured with a stated method.

Draft every declarative child bullet by applying the following principles:

### A. Syntactic Discipline (ASD-STE100 Structural Mechanics)

- **Explicit Referents:** Replace ambiguous pronouns with the actor, service, table, or variable. Use a pronoun when its antecedent is clear; avoid repeating an entity name when repetition makes the sentence harder to read.
- **Noun-Stack Limit:** Restrict noun clusters modifying a subject to a maximum of three consecutive words (e.g., convert "cloud storage bucket access policy token" to "access token for the cloud storage bucket").
- **Domain Vocabulary:** Retain natural software engineering, distributed systems, and domain terminology.

### B. Tone and Directness (Google Developer Documentation Style)

- **Voice and Tense:** Use active voice and present tense throughout.
- **Direct Address:** Address the reader as "you" where appropriate, and use imperative verbs for operational instructions (e.g., "Configure the worker pool", not "The worker pool should be configured").
- **De-nominalization:** Replace abstract nominalizations with active verbs (e.g., use "verify the payload" instead of "perform verification of the payload").
- **Eliminate Bureaucratic Filler & LLM Slop:** Strip conversational padding and choose concrete verbs and measurable claims over corporate or AI filler: write `use` rather than `utilize`, `to` rather than `in order to`, and state the exact guarantee (for example, "survives a node crash") instead of vague praise (`robust`, `seamless`). Keep any word carrying an exact technical meaning in its field.
- **Direct Rhetorical Framing:** State points directly without rhetorical framing: cut setup sentences ("with this we can...", "looks simple on paper"), negation-contrast formulas ("not just X, but Y", "isn't X; it's Y"), ornamental metaphors, and em-dash interrupters. Keep negation for literal factual boundaries.
- **American English Spelling:** Use American English (`organization`, `behavior`, `labeled`, `canceled`, `minimize`) unless quoting verbatim external or legal text or asked for another locale.

### C. Complexity Throttle (Gunning Fog Index \~10 Cadence)

- **Layperson Accessibility:** Calibrate readability for a general technical reader. Use direct, intuitive explanations before introducing technical abstractions.
- **Neutral Tone:** Eliminate hyperbolic adjectives, speculative buzzwords, and promotional tone. Present engineering facts plainly.
- **Linear Syntax (Right-Branching):** State the subject and primary action first, placing constraints, caveats, and causal links after the main clause. Aim under 25 words for most bullets (under 20 words for procedural steps); split nested multi-clause tangles instead of dropping conditions or splitting one atomic check into duplicate bullets.

---

## 4. Scalable Document Execution Pipeline

Execute refactoring using this three-phase operational pipeline. For files exceeding 1,500 words or containing multiple H2 (`##`) sections, execute Phases 2 and 3 iteratively per section.

### Phase 1: Pre-Flight Ingestion & Asset Isolation

1. **Whole-Document Review:** Read the full source before chunking. For explanatory documents, establish the major aspects and their relationships before a detailed section. Plan increasing depth across the subject while retaining this skill's two-tier Markdown layout. The progressive-documentation skill can help with that planning if available; it is optional. **Callee mode:** when another skill invoked this one, make no further skill calls; the local rules suffice. Preserve executable order in procedures and required lookup structures.
2. **Boundary Segmentation:** Split the planned document into discrete execution chunks along primary Markdown headings (`##` / `###`).
3. **Lexicon Extraction:** Build an internal Global Entity Lexicon containing system names, environment variables, roles, and acronyms to guarantee consistent terminology across all chunks.

### Phase 2: Chunk-by-Chunk Synthesis

Process each segmented section independently:

1. Ingest the section along with the Global Entity Lexicon.
2. Group unstructured statements into thematic clusters.
3. Generate the section applying:

- Standalone bold Category Anchors (`- **Anchor:**`).
- Declarative Child Bullets complying with the Tri-Standard Articulation Engine.

### Phase 3: Asset Re-hydration & Assembly

1. Concatenate all processed sections into the master document hierarchy.
2. Validate Markdown heading depth and continuity (`#` $\rightarrow$ `##` $\rightarrow$ `###`).
3. Re-attach protected assets (code fences, schema definitions, and tables) adjacent to their related declarative bullets.

Compare the assembled document with the full source. Check preserved facts, conditions, uncertainty, warnings, protected assets, and cross-section dependencies. Check that each anchor contains only un-bolded, single-thought child bullets. Emit the final, fully assembled Markdown document.

Compare protected assets byte-for-byte with the source after saving, including whitespace, fence labels, and table separators. Inspect the saved file after hooks or other post-processing; checking the submitted edit alone is insufficient. If Prettier changes a protected Markdown block, an allowed `<!-- prettier-ignore -->` comment before the block can protect it without changing its contents. If extra comments are forbidden, use a non-mutating delivery path or report the formatting conflict. Never claim exact preservation without comparing the final artifact.
