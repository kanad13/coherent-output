"""Opt-in end-to-end test of the demo-video recorder on the fixture app.

It downloads Playwright from the npm registry and needs ffmpeg and a Chromium or
Chrome browser, so it runs only when asked:

    DEMO_VIDEO_E2E=1 python3 -m unittest scripts/test_demo_video_e2e.py

It uploads nothing and never calls the GitHub CLI.
"""

from __future__ import annotations

import os
import shutil
import signal
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = REPO_ROOT / "skills" / "demo-video" / "scripts"
FIXTURE = REPO_ROOT / "scripts" / "fixtures" / "demo-video-app"
CLIPS = ("add-task", "drag-to-done", "delete-task")

# Drags a card with the recorder's label script loaded and prints every label text.
LABELS = """
import { chromium } from "playwright";
import { showInput } from "./demo-video/record.mjs";

const browser = await chromium.launch().catch(() => chromium.launch({ channel: "chrome" }));
const page = await browser.newPage();
await page.addInitScript(showInput);
// An init script runs on navigation only, so load the page from a data address.
await page.goto("data:text/html,<p draggable='true' style='margin:40px'>card</p><div style='height:200px'>target</div>");
await page.addScriptTag({
  content: `window.seen = [];
    new MutationObserver(() => seen.push(document.body.lastElementChild.textContent))
      .observe(document.body, { subtree: true, childList: true, characterData: true });`,
});
await page.locator("p").dragTo(page.locator("div").first());
console.log(JSON.stringify(await page.evaluate(() => window.seen)));
await browser.close();
"""


@unittest.skipUnless(os.environ.get("DEMO_VIDEO_E2E") == "1", "set DEMO_VIDEO_E2E=1 to record for real")
class RecorderEndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.app = Path(temp.name) / "app"
        shutil.copytree(FIXTURE, cls.app)
        shutil.copytree(SCRIPTS, cls.app / "demo-video")
        cls.run_in_app("npm", "install", "--no-audit", "--no-fund")

    @classmethod
    def run_in_app(cls, *command):
        result = subprocess.run(command, cwd=cls.app, capture_output=True, text=True, timeout=600)
        if result.returncode != 0:
            raise AssertionError(f"{' '.join(command)} failed:\n{result.stdout}\n{result.stderr}")
        return result.stdout

    def test_records_every_clip_and_stops_the_server(self):
        self.run_in_app("node", "demo-video/record.mjs")
        for clip in CLIPS:
            with self.subTest(clip=clip):
                self.assertTrue((self.app / "demo-videos-out" / f"{clip}.mp4").stat().st_size > 10_000)
                self.assertTrue((self.app / "demo-videos-out" / f"{clip}-sheet-01.png").exists())
        self.assertFalse(self.port_answers(), "the server is still running")

    def port_answers(self):
        with socket.socket() as probe:
            return probe.connect_ex(("127.0.0.1", 4173)) == 0

    def wait_for_port(self, answering):
        for _ in range(100):
            if self.port_answers() == answering:
                return True
            time.sleep(0.2)
        return False

    def test_an_interrupted_recording_stops_the_server(self):
        process = subprocess.Popen(
            ["node", "demo-video/record.mjs"], cwd=self.app, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        self.addCleanup(process.kill)
        self.assertTrue(self.wait_for_port(True), "the server never started")
        process.send_signal(signal.SIGINT)
        process.wait(timeout=60)
        self.assertTrue(self.wait_for_port(False), "the server is still running")

    def test_a_built_in_drag_is_labeled_as_a_drag(self):
        (self.app / "labels.mjs").write_text(LABELS, encoding="utf-8")
        labels = self.run_in_app("node", "labels.mjs")
        self.assertIn("Left button held, drag", labels)
        self.assertIn("Left button released", labels)


if __name__ == "__main__":
    unittest.main()
