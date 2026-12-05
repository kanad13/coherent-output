---
name: mermaid-architect
description: Gives every heading of a technical document a verified native Mermaid diagram that delivers one insight, and inserts the diagrams without altering existing text. Use when creating architecture diagrams, visualizing workflows, or enhancing docs with Mermaid. Do not use for rendering external UI widgets or modifying surrounding prose.
---

# Mermaid Diagram Architect

Add compilable Mermaid diagrams to a document by insertion only. Every pre-existing byte of the source stays unchanged. Every heading (H1-H6) receives at least one diagram, and every diagram delivers one insight.

---

## 1. Output Contract

- **Insertion only:** Leave existing headings, paragraphs, tables, and code fences unmodified, unreordered, and unreformatted.
- **Insertion block:** Each insertion is exactly two parts:
  1. A caption line, `**Diagram: <Insight>**`, written as a statement of the diagram's single message.
  2. One fenced `mermaid` block.
- **Caption format:** Write the caption in bold text. Headings stay out of captions so the document's table of contents stays intact. Prose summaries and transitions stay out of the document.
- **Placement:** Insert at a block boundary right after the passage that introduces the concept. When a heading has no text before its first subheading, insert directly under the heading.
- **Response:** Return three sections: **A** the coverage plan table, **B** the updated document (or the verified candidate when a formatting conflict blocks saving), **C** compilation and preservation results, including any conflict.

---

## 2. Diagram Principles

- **One message:** A diagram carries one insight, and that insight is its caption. A passage with several insights gets several diagrams.
- **Caption test:** The caption has one subject and one relation. A caption that needs "while", "whereas", or "but" holds two insights: split it into two diagrams, or state the one relation that joins both halves ("A customer's plan decides the support channel").
- **Connected:** A flowchart is one connected structure. Groups that the text compares, pairs, or contrasts connect through a hub node, a labelled edge, or one named outer box.
- **Faithful structure:** Edges and layout carry only relations the text states. Draw a tree only for a stated hierarchy; 1-2 peers may share one box with one edge, while 3 or more peers connect directly to the shared target (or use `block-beta`); a pool that serves several groups is one node with an edge to each.
- **Simplicity:** Every node advances the message. Cut any node that does not. Use at most 10 nodes.
- **Independence:** A reader who sees only the diagram understands it. Name actors, states, and systems in full inside the labels, because the contract allows no explanatory prose.
- **Consistency:** Use one term per concept, one class meaning per color, and the direction convention of Section 3 across every diagram in the document.
- **Peer symmetry:** Give sibling boxes in the same tier the same label structure (matching line count and uniform use of `━━━` dividers) when the source text supports it, without padding ungrounded detail, so peer nodes render at equal visual weight instead of one box towering over its siblings.
- **Coverage:** Every heading (H1-H6) has at least one diagram, and no content is skipped.
  - A thin section gets a small diagram (2-4 nodes) of what its text states.
  - A section with no text of its own diagrams the relationship between its title and its subsections.
- **Grounding:** Every node and edge traces to the source text. Mark a necessary bridging assumption with `[Inferred]` in its label.
- **Structural invariants over volatile specifics:** Diagram durable relationships, roles, and flows rather than volatile tool lists, headcounts, or rule counts so diagrams stay accurate as details evolve.
- **Text-first lifecycle:** Finalize prose with the user before adding or regenerating diagrams. When an existing diagrammed file or section undergoes substantial text rewrites, do not patch diagrams half-way mid-edit—with user approval, remove affected diagrams first, finalize the prose, and regenerate clean diagrams afterward.

---

## 3. Default Shapes

Pick the shape from the content type. Each is one connected structure.

| Content                  | Shape                                                                                                  |
| :----------------------- | :----------------------------------------------------------------------------------------------------- |
| Comparison, alternatives | Hub: a root naming the thing compared, one edge per option labelled with the condition.                |
| Lookup of pairs          | Two named column boxes (one per kind), one labelled edge per pair.                                     |
| Flat team, peers         | Peers point at the shared target (1-2 peers may sit in one box with one edge). Use `LR`, never a tree. |
| Flow                     | One `LR` chain from source to consumer, with verbs on the edges.                                       |
| Before and after         | Hub with `old` and `new` edges, or two named boxes joined by a labelled "replaced by" edge.            |

Reuse the passage's own verbs and figures in labels.

## 4. Syntax Rules

- **Labels:** Put every flowchart node label and edge label in double quotes. Sequence message text stays unquoted, because quotes print literally there. Write plain text: no emojis or decorative symbols, and a hyphen in place of parentheses (`"Request - data"`).
- **Line breaks:** Use `<br/>` for multi-line labels and keep each line brief (2-6 words). To separate a title from detail, use `━━━`, the only permitted symbol: `"Title<br/>━━━<br/>Detail"`.
- **Edge labels:** Put the label after the arrow operator in pipe form: `A -->|"calls"| B`.
- **Subgraphs:** Use at most 3 per diagram. Declare an identifier plus a quoted title, and begin the body with a direction: `subgraph SvcId ["Service Tier"]` then `direction TB`. Never leave 3 or more unconnected nodes floating inside a subgraph (connect them directly or use `block-beta`), because browser renderers pack edge-less subgraph members into ragged grids.
- **Direction:** Arrows point from provider, cause, or earlier step to consumer, effect, or later step, with sources on the left (`LR`) or on top (`TD`). `RL` and `BT` are not used.
  - `LR`: pipelines, comparisons, before-to-after, flat peers.
  - `TD`: stated multi-level hierarchies, decision trees, lifecycles.
- **Titles:** Keep the `**Diagram: <Insight>**` caption above every fence, and include an in-diagram title wherever `mmdc@12.0.0` renders one:
  - For `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, `erDiagram`, `classDiagram`, `gantt`, `pie`, `xychart-beta`, `gitGraph`, `journey`, `quadrantChart`, and `packet-beta`, start the fence with YAML frontmatter carrying a double-quoted title so colons and YAML punctuation never fail compilation:
    ```text
    ---
    title: "Concise Diagram Title"
    ---
    ```
  - For `C4Context` and `timeline`, use their native `title <Title>` statement instead of YAML frontmatter (because `mmdc@12.0.0` ignores frontmatter titles on those two grammars).
  - For `architecture-beta`, `block-beta`, `sankey-beta`, and `mindmap`, omit frontmatter titles (not rendered in `mmdc@12.0.0`); the bold caption carries the title.

---

## 5. Styling

- **Classes:** In flowcharts and `stateDiagram-v2`, assign every node one class from the theme block (Appendix B) by logical tier:
  - `c1`: Ingress, client, entrypoint, primary flow
  - `c2`: Compute, internal services, transforms, core engine
  - `c3`: Persistence, data stores, state, caches
  - `c4`: Messaging, queues, streaming, decision gates
  - `c5`: External systems, third parties, egress, boundaries
  - `default`: Uncategorized or utility nodes
- **Theme:** Paste the Theme A block (the default) at the top of each flowchart, or the theme the user names. In `stateDiagram-v2`, declare only the `c1`-`c5` classes in use and omit `classDef default`, which fails to compile.
- **Other grammars:** Sequence diagrams and the remaining grammars use native styling without classes.
- **Host colors:** Leave text and connector colors to the host theme. `classDef` and `style` carry fill and stroke only, with no `color:` and no `linkStyle`, so contrast holds in light and dark editors.
- **Subgraph boundary:** `style <id> fill:<hex>,stroke:<hex>,stroke-width:1px,stroke-dasharray:4 4`, with the values from the active theme.

---

## 6. Procedure

1. **Map:** List every heading outside fenced code, with the text under it. Note which sections already contain Mermaid diagrams; those stay untouched, and a heading without one still gets one.
2. **Plan:** Write the coverage table, one row per diagram. Every heading appears in at least one row. Pick each grammar from Appendix A.

   | Heading | Insight (becomes the caption) | Grammar | Placement |
   | :------ | :---------------------------- | :------ | :-------- |

3. **Build:** Write each diagram to Sections 2-5. Reread it against its insight and delete nodes that do not carry it.
4. **Verify and visually inspect:** Copy the document to a temporary location, add all blocks to the copy, and compile once with `--strict --render-png <tmp_dir>`. The helper names any failing diagram by its position; fix errors and warnings until exit code is `0`. Inspect every rendered PNG directly (using your image reader tool) to verify there are no crossing lines, colliding edge labels, ragged grids, or uneven peer box heights; redraw any visually cluttered diagram before saving, and remove `<tmp_dir>` afterward. If a grammar still fails to compile, redraw the same insight as a flowchart.
5. **Apply:** Keep the original bytes and the insertion boundaries. Write the verified candidate to the source through a path that preserves bytes, then read the saved file after hooks and formatters finish.
6. **Check the saved result:** Remove only the inserted blocks from a comparison copy and compare the remaining bytes with the original. Confirm every heading has a diagram in the saved file. A successful tool call or compilation does not establish text preservation.
7. **Formatting conflict:** When post-processing changed existing text, restore the original bytes through a byte-preserving write and verify the restoration. Deliver the candidate through that path or as a separate artifact. Hooks, formatter settings, and ignore comments stay as they are, because changing them exceeds this contract. When preservation cannot be verified, report the conflict and the actual saved state.

### Verification helpers

The scripts live in `scripts/` beside this `SKILL.md`. Resolve `<skill_dir>` to this skill's folder (`skills/mermaid-architect` in this checkout, or `mermaid-architect` inside the installed skills directory).

- Document batch: `python3 <skill_dir>/scripts/verify-markdown.py [--strict] [--render-png <dir>] <document.md>`
- Single diagram: `<skill_dir>/scripts/verify-mmdc.sh <diagram.mmd>`
- Provisioning: the helper needs `@mermaid-js/mermaid-cli@12.0.0` and never downloads during verification. In this checkout, run `npm ci` at the repository root. For a separate install, place that exact version in the skill folder or on `PATH`. `COHERENT_MMDC_BIN` selects an explicit executable, and `COHERENT_PUPPETEER_CONFIG` passes a Puppeteer configuration file (for example `--no-sandbox` on a CI runner).
- Structure checks run before rendering: a flowchart is one connected structure, stays within 10 nodes and 3 subgraphs, and does not use `RL` or `BT`. Warnings cover missing diagram titles on supported grammars, compound captions, quoted sequence messages, and subgraphs containing 3 or more unconnected nodes.
- Exit codes: `0` compiled (or the document has no Mermaid fences), `1` invalid syntax or structure, `2` verification could not run (missing tooling or browser dependencies). Report exit `2` as an unverified result. Each renderer call has a 60-second timeout; internal `.mmd` and `.svg` temporary files are removed automatically, while `--render-png <dir>` clears prior `diagram-*.png` files in `<dir>` and leaves the new renders for the caller to remove after inspection.

---

## Appendix A: Grammar Selector

Choose the grammar that matches the visual question. When the first choice fails to compile, redraw as a flowchart.

| Visual Question                       | Grammar          | Declaration                       | Use                                                      |
| :------------------------------------ | :--------------- | :-------------------------------- | :------------------------------------------------------- |
| Process, decision, pipeline           | Flowchart        | `flowchart TD` / `flowchart LR`   | Algorithms, branching logic, CI/CD, execution pipelines  |
| Actor protocol, time sequence         | Sequence         | `sequenceDiagram`                 | API interactions, RPC handshakes, auth flows, messaging  |
| Object lifecycle, state transitions   | State            | `stateDiagram-v2`                 | State machines, connection states, order status, retries |
| Database schema, entity relationships | ER               | `erDiagram`                       | SQL/NoSQL schemas, foreign keys, cardinality             |
| Class hierarchy, domain types         | Class            | `classDiagram`                    | Interfaces, typing models, design patterns               |
| Project phases, durations             | Gantt            | `gantt`                           | Schedules, concurrent tasks, milestones                  |
| Category proportions                  | Pie              | `pie`                             | A few non-negative parts of one whole                    |
| System architecture, boundaries       | C4, Architecture | `C4Context` / `architecture-beta` | Microservice topology, cloud infrastructure, trust zones |
| Controlled spatial grid               | Block            | `block-beta`                      | Deliberate spatial component layouts                     |
| Magnitude and flow transfers          | Sankey           | `sankey-beta`                     | Energy, cost allocation, conversion funnels              |
| Quantitative trends, comparisons      | XY Chart         | `xychart-beta`                    | Time series metrics, bar charts, benchmarks              |
| Branching, version control            | Git Graph        | `gitGraph`                        | Branch and merge strategies, trunk-based development     |
| Chronology, milestones, releases      | Timeline         | `timeline`                        | Release history, incident timelines, migration phases    |
| Taxonomy, concept breakdown           | Mindmap          | `mindmap`                         | Only on request; it ignores the theme and implies a tree |
| User experience, journey              | User Journey     | `journey`                         | Onboarding and step-by-step flows with satisfaction      |
| Tradeoffs, 2x2 matrix                 | Quadrant         | `quadrantChart`                   | Risk versus value, priority matrices                     |
| Binary protocol, header layout        | Packet           | `packet-beta`                     | Network headers (IP/TCP), binary file structures         |

---

## Appendix B: Theme Blocks

Theme A is the default.

### Theme A (Cool Slate)

```text
classDef default fill:#64748B1F,stroke:#64748B,stroke-width:1.5px;
classDef c1 fill:#2563EB24,stroke:#3B82F6,stroke-width:2px;
classDef c2 fill:#7C3AED24,stroke:#8B5CF6,stroke-width:1.5px;
classDef c3 fill:#05966924,stroke:#10B981,stroke-width:1.5px;
classDef c4 fill:#D9770624,stroke:#F59E0B,stroke-width:1.5px;
classDef c5 fill:#DC262624,stroke:#EF4444,stroke-width:2px;
```

Subgraph style: `style <id> fill:#64748B12,stroke:#64748B,stroke-width:1px,stroke-dasharray:4 4`

### Theme B (Warm Earth)

```text
classDef default fill:#78716C1F,stroke:#78716C,stroke-width:1.5px;
classDef c1 fill:#36694E24,stroke:#4C8565,stroke-width:2px;
classDef c2 fill:#556B2F24,stroke:#7B9E4B,stroke-width:1.5px;
classDef c3 fill:#2D7A5824,stroke:#3E9970,stroke-width:1.5px;
classDef c4 fill:#B8860B24,stroke:#D49B35,stroke-width:1.5px;
classDef c5 fill:#C25E3E24,stroke:#D97757,stroke-width:2px;
```

Subgraph style: `style <id> fill:#78716C12,stroke:#78716C,stroke-width:1px,stroke-dasharray:4 4`

### Theme C (Vibrant Modern)

```text
classDef default fill:#6B72801F,stroke:#6B7280,stroke-width:1.5px;
classDef c1 fill:#7E22CE24,stroke:#9333EA,stroke-width:2px;
classDef c2 fill:#0284C724,stroke:#0EA5E9,stroke-width:1.5px;
classDef c3 fill:#05966924,stroke:#10B981,stroke-width:1.5px;
classDef c4 fill:#D9770624,stroke:#F59E0B,stroke-width:1.5px;
classDef c5 fill:#E11D4824,stroke:#F43F5E,stroke-width:2px;
```

Subgraph style: `style <id> fill:#6D28D910,stroke:#7C3AED,stroke-width:1px,stroke-dasharray:4 4`
