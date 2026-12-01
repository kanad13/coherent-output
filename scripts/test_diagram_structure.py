"""Check structure rules, title warnings, and CLI exit codes of the mermaid-architect verifier.

Fast in-process tests pin structure and warning rules (islands, accessibility blocks,
comments/init directives, keyword-prefixed node IDs, grammar-scoped titles, floating
subgraph nodes) without a browser; CLI subtests also verify exit codes and ``--render-png``
output/cleanup against the provisioned Mermaid renderer.
"""

import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("verifier", SOURCE / "skills/mermaid-architect/scripts/verify-markdown.py")
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)

ISLANDS = 'flowchart LR\nA["Sales reports"] --> B["Sales Operations"]\nC["Finance reports"] --> D["Controlling"]'
HUB = 'flowchart LR\nC["Customer"] -->|"Gold plan"| P["Phone line"]\nC -->|"Basic plan"| E["Email form"]'
TITLED_HUB = '---\ntitle: "Support channels by plan"\n---\n' + HUB
OUTER_BOX = 'flowchart TB\nsubgraph S ["Support by plan"]\nsubgraph G ["Gold plan"]\nP["Phone line"]\nend\nsubgraph B ["Basic plan"]\nE["Email form"]\nend\nend'
REVERSED = 'flowchart RL\nS["Suppliers"] --> P["Plant"] --> R["Retailers"]'
TOO_BIG = "flowchart LR\n" + "\n".join(f'N{i}["Node {i}"] --> N{i + 1}["Node {i + 1}"]' for i in range(0, 12, 2)) + "\nN1 --> N2\nN3 --> N4\nN5 --> N6\nN7 --> N8\nN9 --> N10"
QUOTED_SEQUENCE = 'sequenceDiagram\nA->>B: "Deliver parts"'
ACCESSIBLE = 'flowchart TD\naccTitle: The update cycle\naccDescr: A new advisory leads to an upgrade and a release.\nA["New advisory"] --> B["Upgrade"] --> C["Release"]'
ACCESSIBLE_BLOCK = 'flowchart TD\naccDescr {\nA new advisory leads to an upgrade\nand then to a release.\n}\nA["New advisory"] --> B["Upgrade"] --> C["Release"]'
ACCESSIBLE_INLINE_CLOSE = 'flowchart TD\naccDescr {\nFirst line\nSecond line }\nA["One"] --> B["Two"]\nC["Three"] --> D["Four"]'
COMMENTED_ISLANDS = '%% leading comment\n%%{init: {"theme": "base"}}%%\n' + ISLANDS
MULTILINE_INIT_ISLANDS = '%%{init:\n  {"theme": "base"}\n}%%\n' + ISLANDS
KEYWORD_PREFIX_IDS = '---\ntitle: "Keyword-prefixed node IDs"\n---\nflowchart LR\ngraphQL["GraphQL"] --> directionSvc["Router"] --> accTitleBox["Formatter"]'
TITLED_ISLANDS = '---\ntitle: "Two report flows"\n---\n' + ISLANDS
EMPTY_TITLE_HUB = '---\ntitle: "   "\n---\n' + HUB
EMPTY_FRONTMATTER = '---\n---\n' + HUB
C4_UNTITLED = 'C4Context\nPerson(u, "User")\nSystem(s, "App")\nRel(u, s, "Uses")'
C4_NATIVE_TITLED = 'C4Context\ntitle System Context\nPerson(u, "User")\nSystem(s, "App")\nRel(u, s, "Uses")'
TIMELINE_FRONTMATTER_ONLY = '---\ntitle: "Ignored by timeline"\n---\ntimeline\n2025 : Launch'
PIE_UNTITLED = 'pie\n  "A" : 60\n  "B" : 40'
PIE_NATIVE_TITLED = 'pie title Share\n  "A" : 60\n  "B" : 40'
MINDMAP = 'mindmap\n  root((Topics))\n    Alpha\n    Beta'
SANKEY = 'sankey-beta\nA,B,10'
BAD_YAML = '---\ntitle: Auth: token refresh\n---\nflowchart LR\nA["Client"] --> B["Server"]'
FLOATING_SUBGRAPH = '---\ntitle: "Floating subgraph nodes"\n---\nflowchart LR\nP["Passport"] --> Stamps\nsubgraph Stamps ["Pick Stamps"]\nS1["Office"]\nS2["Coding"]\nS3["Domain"]\nend'
TWO_FLOATING_SUBGRAPH = '---\ntitle: "Two floating subgraph nodes"\n---\nflowchart LR\nP["Passport"] --> Stamps\nsubgraph Stamps ["Pick Stamps"]\nS1["Office"]\nS2["Coding"]\nend'
WIRED_SUBGRAPH = '---\ntitle: "Wired subgraph nodes"\n---\nflowchart LR\nP["Passport"] --> S1\nP --> S2\nP --> S3\nsubgraph Stamps ["Pick Stamps"]\nS1["Office"]\nS2["Coding"]\nS3["Domain"]\nend'


def check(code, caption=None):
    """Run check_structure with an optional caption for concise test assertions.

    Args:
        code: Mermaid diagram source.
        caption: Optional caption line immediately above the fence.

    Returns:
        Tuple of ``(errors, warnings)`` from ``verify-markdown.py``.
    """
    return verifier.check_structure(caption, code)


class StructureChecks(unittest.TestCase):
    """Pin each rule to a reviewed example."""

    def test_islands_fail(self):
        self.assertTrue(any("disconnected" in e for e in check(ISLANDS)[0]))

    def test_hub_and_outer_box_pass(self):
        self.assertEqual(check(HUB)[0], [])
        self.assertEqual(check(OUTER_BOX)[0], [])

    def test_reversed_direction_fails(self):
        self.assertTrue(any("RL" in e for e in check(REVERSED)[0]))

    def test_node_limit_fails(self):
        self.assertTrue(any("nodes exceed" in e for e in check(TOO_BIG)[0]))

    def test_compound_caption_warns_without_failing(self):
        errors, warnings = check(HUB, "Gold customers get a phone line, while Basic customers use email.")
        self.assertEqual(errors, [])
        self.assertTrue(any("compound" in w for w in warnings))

    def test_single_relation_caption_is_clean(self):
        self.assertEqual(check(TITLED_HUB, "A customer's plan decides which support channel applies.")[1], [])

    def test_quoted_sequence_message_warns(self):
        self.assertTrue(any("quotes" in w for w in check(QUOTED_SEQUENCE)[1]))

    def test_cli_exits_one_on_structure_error_without_a_renderer(self):
        """The hook and verify.sh depend on the exit code, not on the helper functions."""
        with tempfile.TemporaryDirectory() as folder:
            document = Path(folder) / "doc.md"
            document.write_text(f"# Title\n\n**Diagram: Two pairs.**\n\n```mermaid\n{ISLANDS}\n```\n", encoding="utf-8")
            result = subprocess.run([sys.executable, str(spec.origin), str(document)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("disconnected", result.stderr)

    def test_accessibility_lines_are_not_nodes(self):
        self.assertEqual(check(ACCESSIBLE)[0], [])
        self.assertEqual(check(ACCESSIBLE_BLOCK)[0], [])

    def test_accdescr_closing_brace_on_text_line_resumes_parsing(self):
        self.assertTrue(any("disconnected" in e for e in check(ACCESSIBLE_INLINE_CLOSE)[0]))

    def test_leading_comments_and_init_directive_are_still_checked(self):
        self.assertTrue(any("disconnected" in e for e in check(COMMENTED_ISLANDS)[0]))
        self.assertTrue(any("disconnected" in e for e in check(MULTILINE_INIT_ISLANDS)[0]))

    def test_keyword_prefixed_node_ids_are_not_dropped(self):
        info = verifier.parse_flowchart(verifier.FRONTMATTER.sub("", KEYWORD_PREFIX_IDS, count=1))
        self.assertEqual(info["nodes"], {"graphQL", "directionSvc", "accTitleBox"})
        self.assertEqual(check(KEYWORD_PREFIX_IDS), ([], []))

    def test_titled_diagram_is_still_checked(self):
        self.assertTrue(any("disconnected" in e for e in check(TITLED_ISLANDS)[0]))

    def test_missing_title_warns_only_for_supported_grammars(self):
        self.assertTrue(any("missing diagram title" in w for w in check(HUB)[1]))
        self.assertTrue(any("missing diagram title" in w for w in check(EMPTY_TITLE_HUB)[1]))
        self.assertEqual(check(TITLED_HUB)[1], [])
        self.assertTrue(any("missing diagram title" in w for w in check(PIE_UNTITLED)[1]))
        self.assertEqual(check(PIE_NATIVE_TITLED)[1], [])
        self.assertTrue(any("native title" in w for w in check(C4_UNTITLED)[1]))
        self.assertEqual(check(C4_NATIVE_TITLED)[1], [])
        self.assertTrue(any("native title" in w for w in check(TIMELINE_FRONTMATTER_ONLY)[1]))
        self.assertEqual(check(MINDMAP)[1], [])
        self.assertEqual(check(SANKEY)[1], [])

    def test_missing_title_is_non_blocking_unless_strict(self):
        with tempfile.TemporaryDirectory() as folder:
            document = Path(folder) / "doc.md"
            document.write_text(f"# Title\n\n**Diagram: Support channels.**\n\n```mermaid\n{HUB}\n```\n", encoding="utf-8")
            normal = subprocess.run([sys.executable, str(spec.origin), str(document)], capture_output=True, text=True)
            strict = subprocess.run([sys.executable, str(spec.origin), "--strict", str(document)], capture_output=True, text=True)
        self.assertEqual(normal.returncode, 0, normal.stderr)
        self.assertIn("missing diagram title", normal.stderr)
        self.assertEqual(strict.returncode, 1, strict.stderr)

    def test_diagram_mode_runs_structure_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            diagram = Path(folder) / "bad.mmd"
            diagram.write_text(ISLANDS + "\n", encoding="utf-8")
            result = subprocess.run([sys.executable, str(spec.origin), "--diagram", str(diagram)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("disconnected", result.stderr)

    def test_invalid_yaml_frontmatter_exits_one_not_two(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, source in (("bad-yaml.md", BAD_YAML), ("empty-fm.md", EMPTY_FRONTMATTER)):
                with self.subTest(case=name):
                    document = Path(folder) / name
                    document.write_text(f"# Title\n\n```mermaid\n{source}\n```\n", encoding="utf-8")
                    result = subprocess.run([sys.executable, str(spec.origin), str(document)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn("invalid diagram", result.stderr)

    def test_unclosed_fence_is_reported(self):
        self.assertTrue(verifier.parse_blocks("```mermaid\nflowchart LR\nA --> B\n")[1])

    def test_floating_subgraph_nodes_warn(self):
        errors, warnings = check(FLOATING_SUBGRAPH)
        self.assertEqual(errors, [])
        self.assertTrue(any("unconnected nodes" in w for w in warnings))
        self.assertEqual(check(TWO_FLOATING_SUBGRAPH), ([], []))
        self.assertEqual(check(WIRED_SUBGRAPH), ([], []))

    def test_render_png_writes_images(self):
        with tempfile.TemporaryDirectory() as folder:
            document = Path(folder) / "doc.md"
            out_dir = Path(folder) / "renders"
            out_dir.mkdir()
            stale = out_dir / "diagram-2.png"
            stale.write_bytes(b"stale")
            document.write_text(f"# Title\n\n**Diagram: Support channels.**\n\n```mermaid\n{TITLED_HUB}\n```\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(spec.origin), "--strict", "--render-png", str(out_dir), str(document)],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            png = out_dir / "diagram-1.png"
            self.assertTrue(png.is_file() and png.stat().st_size > 0)
            self.assertFalse(stale.exists())


if __name__ == "__main__":
    unittest.main()
