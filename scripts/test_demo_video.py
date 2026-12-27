"""Behavior tests for the demo-video publisher and recorder guard.

An upload is public and permanent, so every test puts a fake ``gh`` first on PATH.
Recording needs a browser and an app, which only a fresh-agent trial covers.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "demo-video" / "scripts"
COMMENT = "https://github.com/o/r/issues/4#issuecomment-99"
ADDRESS = "https://github.com/user-attachments/assets/0000-a1"
BLOCK = "<!-- video:one -->\n\n<!-- /video:one -->\n"

FAKE_GH = """#!/usr/bin/env python3
import os, sys
args = sys.argv[1:]
with open(os.environ["GH_LOG"], "a") as log:
    log.write(" ".join(args) + "\\n")
if args[:2] == ["repo", "view"]:
    print('{"nameWithOwner": "o/r", "visibility": "PUBLIC"}')
elif "--help" in args:
    print("--attach file")
elif args[0] == "api":
    print(os.environ["GH_BODY"])
else:
    print("COMMENT")
""".replace('"COMMENT"', f'"{COMMENT}"')


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class PublishTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write(
            "demo-video.config.mjs",
            textwrap.dedent("""\
                export default {
                  storageIssue: 4,
                  file: "index.html",
                  clips: { one: { sources: ["index.html"], title: "T", outcome: "O", steps: [{ do: "wait" }] } },
                };
                """),
        )
        self.write("index.html", "app")
        self.write("README.md", BLOCK)
        self.write("bin/gh", FAKE_GH)
        (self.root / "bin/gh").chmod(0o755)
        self.log = self.root / "gh.log"
        self.env = {
            **os.environ,
            "PATH": f"{self.root / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "GH_LOG": str(self.log),
            "GH_BODY": f"Clip `one`\n\n{ADDRESS}",
        }

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def read(self, name):
        return (self.root / name).read_text(encoding="utf-8")

    def publish(self, *args):
        return subprocess.run(
            ["node", str(SCRIPTS / "publish.mjs"), *args], cwd=self.root, env=self.env, capture_output=True, text=True
        )

    def record(self, name="one"):
        """Stands in for the recorder: a video stamped with the current fingerprint."""
        code = (
            f"import {{ loadConfig, fingerprint }} from {str((SCRIPTS / 'lib.mjs').as_uri())!r};"
            "const c = await loadConfig('.', 'demo-video.config.mjs');"
            "console.log(fingerprint(c, process.argv[1], '.'));"
        )
        stamp = subprocess.run(
            ["node", "--input-type=module", "-e", code, name], cwd=self.root, capture_output=True, text=True, check=True
        ).stdout.strip()
        self.write(f"demo-videos-out/{name}.mp4", "video")
        self.write(f"demo-videos-out/{name}.json", f'{{"sources": "{stamp}"}}')

    def uploads(self):
        return self.log.read_text().count("--attach ") if self.log.exists() else 0

    def test_nothing_uploads_without_yes(self):
        self.record()
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PUBLIC: anyone can watch them", result.stdout)
        self.assertEqual(self.uploads(), 0)
        self.assertEqual(self.read("README.md"), BLOCK)

    def test_yes_uploads_once_and_writes_the_address(self):
        self.record()
        self.assertEqual(self.publish("--yes").returncode, 0)
        self.assertIn(f"\n\n{ADDRESS}\n\n", self.read("README.md"))
        self.assertIn(ADDRESS, self.read("demo-videos.json"))
        self.assertEqual(self.publish("--yes").returncode, 0)
        self.assertEqual(self.uploads(), 1)
        self.assertEqual(self.publish("--check").returncode, 0)

    def test_a_changed_source_marks_the_video_old(self):
        self.record()
        self.publish("--yes")
        self.write("index.html", "changed")
        self.assertEqual(self.publish("--check").returncode, 1)
        result = self.publish("--yes")
        self.assertIn("older than its sources", result.stderr)
        self.assertEqual(self.uploads(), 1)

    def test_problems_stop_before_any_upload(self):
        self.record()
        for args, readme, message in [
            (["--yess"], BLOCK, "Unknown option"),
            (["two"], BLOCK, "Unknown clip"),
            (["--yes"], "<!-- video:one -->\n", "one opening and one closing"),
            (["--yes"], "<!-- video:two -->\n<!-- /video:two -->\n", "names no clip"),
        ]:
            with self.subTest(message=message):
                self.write("README.md", readme)
                result = self.publish(*args)
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)
                self.assertEqual(self.uploads(), 0)

    def test_a_missing_storage_issue_stops_before_any_upload(self):
        self.record()
        self.write("demo-video.config.mjs", self.read("demo-video.config.mjs").replace("storageIssue: 4", "storageIssue: 0"))
        self.assertIn("a new storage issue", self.publish().stdout)
        self.assertIn("storageIssue", self.publish("--yes").stderr)
        self.assertEqual(self.uploads(), 0)

    def test_a_preview_writes_nothing_for_a_new_block(self):
        self.record()
        self.publish("--yes")
        self.write("demo-video.config.mjs", self.read("demo-video.config.mjs").replace("storageIssue", 'documents: ["README.md", "GUIDE.md"], storageIssue'))
        self.write("GUIDE.md", BLOCK)
        self.assertIn("Preview only", self.publish().stdout)
        self.assertEqual(self.read("GUIDE.md"), BLOCK)
        self.publish("--yes")
        self.assertIn(ADDRESS, self.read("GUIDE.md"))
        self.assertEqual(self.uploads(), 1)

    def test_an_unfinished_upload_is_remembered_after_a_later_upload(self):
        config = self.read("demo-video.config.mjs").replace("clips: {", 'clips: { two: { sources: ["index.html"], title: "T", outcome: "O", steps: [{ do: "wait" }] },')
        self.write("demo-video.config.mjs", config)
        self.write("README.md", BLOCK + BLOCK.replace("one", "two"))
        self.record("one")
        self.record("two")
        self.env["GH_BODY"] = ""
        self.publish("one", "--yes")
        self.env["GH_BODY"] = f"Clip `two`\n\n{ADDRESS}"
        self.assertEqual(self.publish("two", "--yes").returncode, 0)
        result = self.publish("--yes")
        self.assertIn("uploaded already", result.stderr)
        self.assertEqual(self.uploads(), 2)

    def test_the_server_command_and_build_are_part_of_the_fingerprint(self):
        self.record()
        self.publish("--yes")
        self.write("demo-video.config.mjs", self.read("demo-video.config.mjs").replace("storageIssue", 'build: "make", storageIssue'))
        self.assertEqual(self.publish("--check").returncode, 1)

    def test_a_half_finished_upload_resumes_without_a_second_upload(self):
        self.record()
        self.env["GH_BODY"] = ""
        self.assertIn("No address", self.publish("--yes").stderr)
        self.assertEqual(self.read("README.md"), BLOCK)
        self.env["GH_BODY"] = f"Clip `one`\n\n{ADDRESS}"
        self.assertIn("--from", self.publish("--yes").stderr)
        self.assertEqual(self.publish("--from", COMMENT).returncode, 0)
        self.assertIn(ADDRESS, self.read("README.md"))
        self.assertEqual(self.uploads(), 1)

    def test_a_clip_that_viewers_could_not_follow_is_rejected(self):
        long_caption = " ".join(["word"] * 15)
        for step, message in [
            ('{ do: "tap" }', '"do" must be one of'),
            ('{ do: "click", target: "#a" }', '"say" is missing'),
            (f'{{ do: "click", target: "#a", say: "{long_caption}" }}', "over 14 words"),
            ('{ do: "drag", target: "#a", say: "Drag it" }', 'needs "to" or "by"'),
        ]:
            with self.subTest(message=message):
                self.write(
                    "demo-video.config.mjs",
                    'export default { file: "index.html", clips: { one: '
                    f'{{ title: "T", outcome: "O", sources: ["index.html"], steps: [{step}] }} }} }};\n',
                )
                result = self.publish("--check")
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)

    def test_manifest_without_url_is_marked_stale(self):
        self.record()
        stamp = self.read("demo-videos-out/one.json")
        self.write("demo-videos.json", f'{{"clips": {{"one": {stamp}}}}}\n')
        self.write("README.md", f"{BLOCK}undefined\n")
        result = self.publish("--check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Out of date: one.", result.stdout)

    def test_trailing_slash_out_dir_is_excluded_from_dot_source(self):
        self.write(
            "demo-video.config.mjs",
            textwrap.dedent("""\
                export default {
                  storageIssue: 4,
                  file: "index.html",
                  outDir: "./demo-videos-out/",
                  clips: { one: { sources: ["."], title: "T", outcome: "O", steps: [{ do: "wait" }] } },
                };
                """),
        )
        code = (
            f"import {{ loadConfig, fingerprint }} from {str((SCRIPTS / 'lib.mjs').as_uri())!r};"
            "const c = await loadConfig('.', 'demo-video.config.mjs');"
            "console.log(fingerprint(c, 'one', '.'));"
        )
        before = subprocess.run(
            ["node", "--input-type=module", "-e", code], cwd=self.root, capture_output=True, text=True, check=True
        ).stdout.strip()
        self.write("demo-videos-out/one.mp4", "video")
        after = subprocess.run(
            ["node", "--input-type=module", "-e", code], cwd=self.root, capture_output=True, text=True, check=True
        ).stdout.strip()
        self.assertEqual(before, after)

    def test_fingerprint_changes_when_lib_changes(self):
        copy_dir = self.root / "scripts-copy"
        shutil.copytree(SCRIPTS, copy_dir)
        code = (
            f"import {{ loadConfig, fingerprint }} from {str((copy_dir / 'lib.mjs').as_uri())!r};"
            "const c = await loadConfig('.', 'demo-video.config.mjs');"
            "console.log(fingerprint(c, 'one', '.'));"
        )
        before = subprocess.run(
            ["node", "--input-type=module", "-e", code], cwd=self.root, capture_output=True, text=True, check=True
        ).stdout.strip()
        lib_file = copy_dir / "lib.mjs"
        lib_file.write_text(lib_file.read_text(encoding="utf-8") + "\n// changed\n", encoding="utf-8")
        after = subprocess.run(
            ["node", "--input-type=module", "-e", code], cwd=self.root, capture_output=True, text=True, check=True
        ).stdout.strip()
        self.assertNotEqual(before, after)


@unittest.skipUnless(shutil.which("node") and shutil.which("ffmpeg"), "node or ffmpeg is not installed")
class FrameGuardTests(unittest.TestCase):
    def test_a_video_padded_with_grey_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            for color, accepted in [("white", True), ("black", True), ("gray", False)]:
                video = Path(temp) / f"{color}.mp4"
                subprocess.run(
                    ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=64x64:d=1"]
                    + ["-pix_fmt", "yuv420p", str(video)],
                    check=True,
                )
                code = (
                    f"import {{ assertFillsFrame }} from {str((SCRIPTS / 'record.mjs').as_uri())!r};"
                    f"assertFillsFrame({str(video)!r});"
                )
                result = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, accepted, f"{color}: {result.stderr}")

    def test_short_videos_are_checked_at_zero_seconds(self):
        with tempfile.TemporaryDirectory() as temp:
            for color, accepted in [("white", True), ("gray", False)]:
                video = Path(temp) / f"short-{color}.mp4"
                subprocess.run(
                    ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s=64x64:d=0.2"]
                    + ["-pix_fmt", "yuv420p", str(video)],
                    check=True,
                )
                code = (
                    f"import {{ assertFillsFrame }} from {str((SCRIPTS / 'record.mjs').as_uri())!r};"
                    f"assertFillsFrame({str(video)!r});"
                )
                result = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, accepted, f"{color}: {result.stderr}")

    def test_server_crash_surfaces_stderr(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "index.html").write_text("app", encoding="utf-8")
            (root / "crash.mjs").write_text(
                'console.error("CRASH_STDERR_MARKER"); process.exit(42);\n', encoding="utf-8"
            )
            (root / "demo-video.config.mjs").write_text(
                textwrap.dedent("""\
                    export default {
                      storageIssue: 4,
                      server: { command: "node crash.mjs", url: "http://127.0.0.1:53264" },
                      clips: { one: { sources: ["index.html"], title: "T", outcome: "O", steps: [{ do: "wait" }] } },
                    };
                    """),
                encoding="utf-8",
            )
            result = subprocess.run(
                ["node", str(SCRIPTS / "record.mjs")], cwd=root, capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("CRASH_STDERR_MARKER", result.stderr)


if __name__ == "__main__":
    unittest.main()
