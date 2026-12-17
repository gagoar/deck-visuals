#!/usr/bin/env python3
"""Tests for lint_deck.py. They need Chrome or Chromium and skip without it.

Run: python3 skills/deck-visuals/assets/scripts/test_lint_deck.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINT = HERE / "lint_deck.py"
sys.path.insert(0, str(HERE))
import lint_deck  # noqa: E402

CHROME = lint_deck.find_chrome(None)

CLEAN = """<!doctype html><html><body style="margin:0"><div id="stage" style="width:1920px;height:1080px;position:relative">
<section class="slide" style="position:absolute;inset:0;font-family:Manrope,sans-serif">
<h1 style="font-size:64px;margin:80px">A calm slide</h1><p style="font-size:28px;margin:0 80px">Short and plain.</p>
</section></div></body></html>"""

LOUD = """<!doctype html><html><body style="margin:0"><div id="stage" style="width:1920px;height:1080px;position:relative">
<section class="slide" style="position:absolute;inset:0;font-family:Alfarn,sans-serif">
<h1 style="font-size:64px;margin:80px;text-transform:uppercase">A LOUD SLIDE</h1>
<span style="display:inline-block;margin:0 80px;padding:6px 14px;border-radius:99px;background:#eee;font-size:11px">tiny pill</span>
<div style="margin:20px 80px;padding:20px;border-radius:14px;background:#fff;box-shadow:0 8px 30px #0003;font-size:24px">card</div>
</section></div></body></html>"""

PROFILE = {"fonts": ["Manrope"], "min_font_px": 14, "max_pills": 0, "max_shadowed": 0, "max_caps_px": 20}


def run(deck_html, profile):
    with tempfile.TemporaryDirectory() as tmp:
        deck = Path(tmp) / "deck.html"
        prof = Path(tmp) / "profile.json"
        deck.write_text(deck_html, encoding="utf-8")
        prof.write_text(json.dumps(profile), encoding="utf-8")
        done = subprocess.run(
            [sys.executable, str(LINT), str(deck), "--profile", str(prof), "--sizes", "1920x1080"],
            capture_output=True, text=True,
        )
        return done.returncode, done.stdout


@unittest.skipUnless(CHROME, "Chrome or Chromium is not installed")
class LintDeck(unittest.TestCase):
    def test_clean_deck_passes(self):
        code, out = run(CLEAN, PROFILE)
        self.assertEqual(code, 0, out)

    def test_loud_deck_fails_for_each_reason(self):
        code, out = run(LOUD, PROFILE)
        self.assertEqual(code, 1, out)
        for reason in ("font:", "text size:", "pills:", "shadows:", "caps:"):
            self.assertIn(reason, out)


if __name__ == "__main__":
    unittest.main()
