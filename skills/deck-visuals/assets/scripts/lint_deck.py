#!/usr/bin/env python3
"""
lint_deck.py — a mechanical look check for an HTML deck.

Why it exists: an agent that designs a deck and then judges it by eye repeats its own
taste. This script judges a deck by numbers instead. It opens the deck in headless
Chrome, shows each slide in turn, and reads the computed styles. It fails on things a
brand profile forbids (a wrong typeface, shadows, pills, a dot grid, caps headlines),
on too many words or boxes, on text below a size floor, and on overflow or overlap.

It does not judge taste. It catches the mistakes that a person has to point out again
and again: the wrong font, too much text, too much ornament, text that runs off the page.

Usage:
  python3 lint_deck.py <deck.html> [--profile profile.json] [--sizes 1920x1080,1366x768]
                       [--reference <url-or-file>] [--slide-selector .slide]
                       [--stage-selector "#stage,.stage"] [--chrome <path>] [--plain]

Exit code: 1 if any check fails, 2 on a usage or Chrome error, else 0. Standard library only.

With --reference, the script first measures the real brand page and derives profile keys from it:
the fonts it uses, and a ban on pills, shadows, caps headlines and dot patterns when the page uses none.
Keys in --profile override the derived ones. This replaces a by-eye comparison that an agent can skip.

Profile (JSON, every key optional; the defaults suit any deck):
  fonts              list of allowed font families, first family of each element
  max_font_families  how many families may appear when `fonts` is empty (default 2)
  min_font_px        smallest text size on the stage (default 14)
  max_words          most visible words on one slide (default 90)
  max_shadowed       most elements with a box shadow on one slide (default 2)
  max_pills          most pill shapes (fully rounded, filled, with text) per slide (default 3)
  max_boxes          most filled, gradient, outlined or boxed panels per slide (default 6)
  forbid_dot_grid    fail on a repeating dot or line pattern (default false)
  max_caps_px        text above this size must not be all caps (default 0: off)
  require_table_twin every chart figure needs a table (default true)
  stage              "WxH" of the fixed stage (default 1920x1080)
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

DEFAULTS = {
    "fonts": [],
    "max_font_families": 2,
    "min_font_px": 14,
    "max_words": 90,
    "max_shadowed": 2,
    "max_pills": 3,
    "max_boxes": 6,
    "forbid_dot_grid": False,
    "max_caps_px": 0,
    "require_table_twin": True,
    "stage": "1920x1080",
}

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "chrome",
]

# Runs inside the page. It shows one slide at a time and measures it.
PROBE = r"""
<style id="dv-lint-style">*{animation:none!important;transition:none!important}</style>
<script id="dv-lint-script">
(function () {
  var CFG = __CFG__;
  function stageEl() { return document.querySelector(CFG.stageSelector) || document.body; }
  function words(el) { return (el.innerText || "").split(/\s+/).filter(Boolean).length; }
  function first(f) { return f.split(",")[0].replace(/["']/g, "").trim(); }
  function hasOwnText(el) {
    return Array.prototype.some.call(el.childNodes, function (n) { return n.nodeType === 3 && n.textContent.trim(); });
  }
  function px(v) { return parseFloat(v) || 0; }
  var GENERIC = ["serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace", "-apple-system", "blinkmacsystemfont"];
  var availCache = {};
  // A family is available when text set in it measures differently from the plain fallbacks.
  function available(fam) {
    if (GENERIC.indexOf(fam.toLowerCase()) >= 0) return true;
    if (fam in availCache) return availCache[fam];
    var ctx = document.createElement("canvas").getContext("2d"), sample = "mmmmmmmmmmlliWQ@#0123456789", ok = false;
    ["monospace", "serif", "sans-serif"].forEach(function (base) {
      ctx.font = "72px " + base; var w0 = ctx.measureText(sample).width;
      ctx.font = '72px "' + fam + '", ' + base; var w1 = ctx.measureText(sample).width;
      if (Math.abs(w0 - w1) > 0.5) ok = true;
    });
    availCache[fam] = ok; return ok;
  }
  // A panel is a container the eye reads as a card: filled (colour or gradient), outlined, or
  // bordered on two or more sides. A single hairline on one side is a rule, not a card.
  function isPanel(s, filled, w, h, stage, el) {
    if (w <= 120 || h <= 40 || el.tagName === "BUTTON" || /^(TABLE|THEAD|TBODY|TR|TD|TH|SECTION)$/.test(el.tagName)) return false;
    if (w * h > CFG.stageW * CFG.stageH * 0.6) return false;
    var sides = ["Top", "Right", "Bottom", "Left"].filter(function (d) { return px(s["border" + d + "Width"]) > 0 && s["border" + d + "Style"] !== "none" && s["border" + d + "Color"] !== "rgba(0, 0, 0, 0)"; }).length;
    var gradient = /gradient/.test(s.backgroundImage) && !/repeating/.test(s.backgroundImage);
    var outlined = px(s.outlineWidth) > 0 && s.outlineStyle !== "none";
    return filled || gradient || outlined || sides >= 2;
  }
  function letters(s) { return s.replace(/[^A-Za-z\u00C0-\u024F]/g, ""); }
  function textRect(el) {
    var range = document.createRange();
    range.selectNodeContents(el);
    var rects = Array.prototype.filter.call(range.getClientRects(), function (q) { return q.width > 0 && q.height > 0; });
    if (!rects.length) return el.getBoundingClientRect();
    var l = Math.min.apply(null, rects.map(function (q) { return q.left; })), t = Math.min.apply(null, rects.map(function (q) { return q.top; }));
    var rr = Math.max.apply(null, rects.map(function (q) { return q.right; })), bb = Math.max.apply(null, rects.map(function (q) { return q.bottom; }));
    return { left: l, top: t, right: rr, bottom: bb, width: rr - l, height: bb - t };
  }
  function visible(el) {
    var r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none";
  }
  function measure(slide, scale, stage) {
    var all = Array.prototype.slice.call(slide.querySelectorAll("*")).filter(visible);
    var missing = {}, fams = {}, minPx = 1e9, minEl = "", shadowed = 0, pills = 0, boxes = 0, caps = [], dots = 0;
    var textEls = [], overflow = [];
    var sr = stage.getBoundingClientRect();
    all.forEach(function (el) {
      var s = getComputedStyle(el), r = el.getBoundingClientRect();
      var w = r.width / scale, h = r.height / scale;
      if (hasOwnText(el)) {
        var fam = first(s.fontFamily);
        fams[fam] = (fams[fam] || 0) + 1;
        if (!available(fam)) missing[fam] = true;
        var ratio = (r.width / (el.offsetWidth || r.width)) / scale;
        var size = px(s.fontSize) * (ratio > 0 && isFinite(ratio) ? ratio : 1);
        if (size < minPx) { minPx = size; minEl = (el.className && el.className.toString()) || el.tagName; }
        var own = Array.prototype.map.call(el.childNodes, function (n) { return n.nodeType === 3 ? n.textContent : ""; }).join(" ").trim();
        var typedCaps = letters(own).length >= 6 && own === own.toUpperCase() && own !== own.toLowerCase();
        if ((s.textTransform === "uppercase" || typedCaps) && size > CFG.max_caps_px && CFG.max_caps_px > 0) caps.push(own.slice(0, 40));
        textEls.push({ el: el, r: textRect(el) });
      }
      var hasShadow = (s.boxShadow && s.boxShadow !== "none") || (s.textShadow && s.textShadow !== "none") || /drop-shadow/.test(s.filter || "");
      if (hasShadow && el.tagName !== "BUTTON" && el.tagName !== "svg" && el.tagName !== "SVG") shadowed++;
      var bg = s.backgroundColor, filled = bg && bg !== "rgba(0, 0, 0, 0)" && bg !== "transparent";
      var bordered = px(s.borderTopWidth) > 0 && s.borderTopStyle !== "none" && s.borderTopColor !== "rgba(0, 0, 0, 0)";
      var radius = px(s.borderTopLeftRadius);
      var isPill = radius >= Math.min(w, h) / 2 - 1 && h < 64 && w > h && (filled || bordered) && hasOwnText(el);
      if (isPill) pills++;
      else if (isPanel(s, filled, w, h, stage, el)) boxes++;
      if (/gradient/.test(s.backgroundImage) && s.backgroundSize && s.backgroundSize !== "auto" && /repeating|radial/.test(s.backgroundImage) && px(s.backgroundSize) > 0 && px(s.backgroundSize) < 80) dots++;
      if (/repeating-(linear|radial)-gradient/.test(s.backgroundImage) && el.className.toString().indexOf("miss") < 0 && w > 300 && h > 300) dots++;
      if ((r.right - sr.left) / scale > CFG.stageW + 2 || (r.bottom - sr.top) / scale > CFG.stageH + 2 || (r.left - sr.left) / scale < -2 || (r.top - sr.top) / scale < -2) {
        if (hasOwnText(el)) overflow.push("off the stage: " + el.textContent.trim().slice(0, 40));
      }
      if (hasOwnText(el) && (el.scrollWidth > el.clientWidth + 2) && ["hidden", "clip"].indexOf(s.overflowX) >= 0) overflow.push("clipped: " + el.textContent.trim().slice(0, 40));
    });
    var overlaps = [];
    for (var i = 0; i < textEls.length; i++) {
      for (var j = i + 1; j < textEls.length; j++) {
        var a = textEls[i], b = textEls[j];
        if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
        var x = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
        var y = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
        if (x > 2 && y > 2) {
          var small = Math.min(a.r.width * a.r.height, b.r.width * b.r.height);
          if (x * y / small > 0.15) overlaps.push(a.el.textContent.trim().slice(0, 24) + " / " + b.el.textContent.trim().slice(0, 24));
        }
      }
    }
    var twins = [];
    Array.prototype.forEach.call(slide.querySelectorAll("figure, [data-chart]"), function (f) {
      if (f.querySelector("svg, .hb, canvas") && !f.querySelector("table")) twins.push((f.getAttribute("aria-label") || f.className || f.tagName).toString().slice(0, 30));
    });
    return { words: words(slide), fonts: fams, missing: Object.keys(missing), textEls: textEls.length, minPx: minPx === 1e9 ? 0 : minPx, minEl: minEl, shadowed: shadowed, pills: pills, boxes: boxes, caps: caps, dots: dots, overflow: overflow, overlaps: overlaps, noTwin: twins };
  }
  function run() {
    var slides = Array.prototype.slice.call(document.querySelectorAll(CFG.slideSelector));
    var stage = stageEl();
    var scale = stage.getBoundingClientRect().width / (stage.offsetWidth || CFG.stageW) || 1;
    var out = [];
    slides.forEach(function (s) {
      slides.forEach(function (o) { o.style.setProperty("display", o === s ? "block" : "none", "important"); });
      var rv = s.querySelectorAll(".rv, [class*=reveal]");
      Array.prototype.forEach.call(rv, function (e) { e.style.setProperty("opacity", "1", "important"); e.style.setProperty("transform", "none", "important"); });
      out.push(measure(s, scale, stage));
    });
    var pre = document.createElement("pre");
    pre.id = "dv-lint-result";
    pre.textContent = JSON.stringify({ slides: out });
    document.body.appendChild(pre);
  }
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(function () { setTimeout(run, 300); });
})();
</script>
"""


def find_chrome(explicit):
    if explicit:
        return explicit
    for cand in CHROME_CANDIDATES:
        found = shutil.which(cand) or (cand if Path(cand).exists() else None)
        if found:
            return found
    return None


def run_chrome(chrome, deck_html, size, tmp):
    probe_path = Path(tmp) / "probe.html"
    probe_path.write_text(deck_html, encoding="utf-8")
    width, height = size
    cmd = [
        chrome, "--headless=old", "--disable-gpu", "--no-sandbox",
        f"--window-size={width},{height}", "--virtual-time-budget=6000",
        "--dump-dom", probe_path.as_uri(),
    ]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    match = re.search(r'<pre id="dv-lint-result">(.*?)</pre>', done.stdout, re.S)
    if not match:
        raise RuntimeError("Chrome returned no lint result (is the slide selector right?)")
    text = match.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return json.loads(text)["slides"]


def load_reference(source):
    """Return the HTML of the reference page, with a <base> so its fonts and styles load."""
    if re.match(r"https?://", source):
        request = urllib.request.Request(source, headers={"User-Agent": "deck-visuals-lint"})
        with urllib.request.urlopen(request, timeout=30) as response:
            html = response.read().decode("utf-8", "replace")
        base = f'<base href="{source}">'
        return re.sub(r"(<head[^>]*>)", lambda m: m.group(1) + base, html, count=1, flags=re.I) if re.search(r"<head", html, re.I) else base + html
    return Path(source).read_text(encoding="utf-8")


def derive_profile(chrome, source, tmp):
    """Measure the reference page and turn what it does, and never does, into profile keys."""
    cfg = {"slideSelector": "body", "stageSelector": "body", "stageW": 1440, "stageH": 900, "max_caps_px": 20}
    html = load_reference(source)
    probe = PROBE.replace("__CFG__", json.dumps(cfg))
    page = html.replace("</body>", probe + "</body>", 1) if "</body>" in html else html + probe
    page_stats = run_chrome(chrome, page, (1440, 900), tmp)[0]
    total = sum(page_stats["fonts"].values()) or 1
    families = [f for f, n in sorted(page_stats["fonts"].items(), key=lambda kv: -kv[1]) if n / total >= 0.05]
    derived = {"fonts": families}
    if page_stats["pills"] == 0:
        derived["max_pills"] = 0
    if page_stats["shadowed"] == 0:
        derived["max_shadowed"] = 0
    if not page_stats["caps"]:
        derived["max_caps_px"] = 20
    if page_stats["dots"] == 0:
        derived["forbid_dot_grid"] = True
    return derived


def judge(slide, profile, size_label, first_size):
    """Return a list of failure strings for one slide at one size."""
    fails = []
    allowed = [f.lower() for f in profile["fonts"]]
    families = sorted(slide["fonts"])
    if first_size:
        if slide.get("missing"):
            fails.append(f"font: {', '.join(slide['missing'])} is set but not loaded, so the text shows in a fallback")
        if allowed:
            bad = [f for f in families if f.lower() not in allowed]
            if bad:
                fails.append(f"font: {', '.join(bad)} is not in the profile ({', '.join(profile['fonts'])})")
        elif len(families) > profile["max_font_families"]:
            fails.append(f"font: {len(families)} families ({', '.join(families)}), the limit is {profile['max_font_families']}")
        if slide["words"] > profile["max_words"]:
            fails.append(f"words: {slide['words']} visible words, the limit is {profile['max_words']}")
        if 0 < slide["minPx"] < profile["min_font_px"] - 0.5:
            fails.append(f"text size: {slide['minPx']:.1f}px on '{slide['minEl']}', the floor is {profile['min_font_px']}px")
        if slide["shadowed"] > profile["max_shadowed"]:
            fails.append(f"shadows: {slide['shadowed']} elements have a box shadow, the limit is {profile['max_shadowed']}")
        if slide["pills"] > profile["max_pills"]:
            fails.append(f"pills: {slide['pills']} pill shapes, the limit is {profile['max_pills']}")
        if slide["boxes"] > profile["max_boxes"]:
            fails.append(f"boxes: {slide['boxes']} filled, gradient, outlined or boxed panels, the limit is {profile['max_boxes']}")
        if profile["forbid_dot_grid"] and slide["dots"]:
            fails.append("pattern: a repeating dot or line pattern is on the slide")
        if slide["caps"]:
            fails.append(f"caps: all-caps text above {profile['max_caps_px']}px ({'; '.join(slide['caps'][:3])})")
        if profile["require_table_twin"] and slide["noTwin"]:
            fails.append(f"chart: no table twin for {', '.join(slide['noTwin'])}")
    for item in slide["overflow"]:
        fails.append(f"overflow at {size_label}: {item}")
    for item in slide["overlaps"][:3]:
        fails.append(f"overlap at {size_label}: {item}")
    return fails


PLAIN = {
    "font": "uses a typeface that is not the brand's, or one that did not load ({d}). Use the brand font and embed its file in the deck.",
    "words": "has too much text ({d}). Cut it, or move the detail to the speaker notes.",
    "text size": "has text that is too small to read ({d}). Make it bigger, or remove it.",
    "shadows": "has too many shadows ({d}). The brand page does not use them. Remove the shadows and use a thin line instead.",
    "pills": "has too many pill-shaped tags ({d}). Use plain text or a small marker instead.",
    "boxes": "has too many boxed cards ({d}). Use spacing and thin lines to group things, not boxes.",
    "pattern": "has a repeating pattern ({d}). The brand page does not use one. Remove it.",
    "caps": "has all-caps text that is too large ({d}). Use sentence case for headings.",
    "chart": "has a chart without a table version ({d}). Add the table so every number can be read as text.",
}


def plain_line(number, message):
    """Turn 'font: Alfarn is not in the profile' into a sentence a non-developer can act on."""
    head, _, detail = message.partition(": ")
    if head.startswith("overflow") or head.startswith("overlap"):
        kind = head.split(" at ")[0]
        size = head.split(" at ")[1] if " at " in head else ""
        what = "runs off the page" if kind == "overflow" else "has text on top of other text"
        return f"Slide {number} {what} on a {size} screen ({detail}). Give that text more room."
    template = PLAIN.get(head)
    if not template:
        return f"Slide {number}: {message}"
    return f"Slide {number} {template.format(d=detail)}"


def main():
    parser = argparse.ArgumentParser(description="Mechanical look check for an HTML deck.")
    parser.add_argument("deck")
    parser.add_argument("--profile", help="A profile JSON file, or the JSON itself. An agent that read the brand passes it inline.")
    parser.add_argument("--sizes", default="1920x1080,1366x768")
    parser.add_argument("--slide-selector", default=".slide")
    parser.add_argument("--stage-selector", default="#stage,.stage")
    parser.add_argument("--chrome")
    parser.add_argument("--plain", action="store_true", help="Print one plain sentence per failure, for people who do not write code.")
    parser.add_argument("--reference", help="URL or file of the real brand page. Its fonts and the ornament it never uses become profile keys.")
    args = parser.parse_args()

    chrome = find_chrome(args.chrome)
    if not chrome:
        print("lint_deck: Chrome or Chromium not found. Pass --chrome <path>.", file=sys.stderr)
        return 2
    profile = dict(DEFAULTS)
    if args.reference:
        try:
            with tempfile.TemporaryDirectory() as ref_tmp:
                derived = derive_profile(chrome, args.reference, ref_tmp)
        except (OSError, RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as err:
            print(f"lint_deck: could not read the reference ({err}).", file=sys.stderr)
            return 2
        print(f"derived from the reference: {json.dumps(derived)}")
        profile.update(derived)
    if args.profile:
        raw = args.profile.strip()
        profile.update(json.loads(raw if raw.startswith("{") else Path(args.profile).read_text(encoding="utf-8")))
    stage_w, stage_h = (int(n) for n in profile["stage"].lower().split("x"))
    sizes = [tuple(int(n) for n in s.lower().split("x")) for s in args.sizes.split(",")]

    cfg = {
        "slideSelector": args.slide_selector, "stageSelector": args.stage_selector,
        "stageW": stage_w, "stageH": stage_h, "max_caps_px": profile["max_caps_px"],
    }
    deck = Path(args.deck).read_text(encoding="utf-8")
    probe = PROBE.replace("__CFG__", json.dumps(cfg))
    injected = deck.replace("</body>", probe + "</body>", 1) if "</body>" in deck else deck + probe

    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        for index, size in enumerate(sizes):
            label = f"{size[0]}x{size[1]}"
            try:
                slides = run_chrome(chrome, injected, size, tmp)
            except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as err:
                print(f"lint_deck: {err}", file=sys.stderr)
                return 2
            if not slides:
                print("lint_deck: no slides found with the slide selector.", file=sys.stderr)
                return 2
            for number, slide in enumerate(slides, start=1):
                for message in judge(slide, profile, label, index == 0):
                    failures += 1
                    print(plain_line(number, message) if args.plain else f"slide {number}: FAIL {message}")
    if failures:
        print(f"{failures} failure(s)")
        return 1
    print(f"ok: {len(slides)} slides, {len(sizes)} sizes, no failures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
