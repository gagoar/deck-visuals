---
name: deck-visuals
description: >
  Guide and inject impactful visuals into an HTML deck — inline-SVG concept diagrams,
  dataviz charts, icon anchors, and GIF levity. This skill does not render decks.

  Use when the user asks to add visuals to a deck, make a slide impactful, chart a
  number, add a diagram, inject an icon, or add a GIF/levity slide. Trigger phrases:
  "add visuals to my deck", "make this slide impactful", "chart this", "add a
  gif/levity slide", "inject a diagram", "this slide needs an icon", "visualize this
  data in the deck". Also use when a new deck, report or presentation is built for a
  real company, product or team ("make a deck for my team", "progress report for the
  company"): then it runs the brand intake first and the look lint last.

  It also owns onboarding — a one-off, out-of-band flow that rebuilds the presenter's
  pop-culture profile by swipe. Trigger phrases: "onboard me", "set up / update my
  familiar sources", "build my pop-culture profile".

  Division of labor: `frontend-slides` renders the deck — shell, stage, theme,
  animations. This skill never touches that. It reads the deck content, decides
  where a visual belongs and which kind, builds that one visual as a small
  self-contained HTML fragment, and hands it back for injection into the slide
  already on the page. It leans on the built-in `dataviz` skill for chart rules and
  on `iceberg` for copy — it does not re-implement either.

  This skill never emits the deck's shell, stage or theme CSS, and does not write slide
  copy: that is `frontend-slides` (or a brand pack's template) and `iceberg`. For a new
  deck it still gates that work: brand intake before design, `lint_deck.py` before the
  user sees anything.
---

# deck-visuals

This skill decides **where** a visual belongs on a slide and **which kind**, then
hands back an injectable fragment. It does not render. `frontend-slides` owns the
shell, the stage, and the animations — never edit that layer from here.

## Onboarding (out-of-band)

Separate from the pipeline below, this skill maintains the presenter's analogy
profile (`assets/familiar-sources.md`). A swipe picker collects what he recognizes;
recognizing a show means he gets the jokes around it, so it earns a place. Run it on
its own — "onboard me", "update my familiar sources" — not as part of building a
deck. The pipeline's step 0 (audience familiarity) and step 5 (levity) then *read*
the refreshed profile. Full flow: `references/onboarding.md`.

## The pipeline

0. **Discovery.** Before placing any visual, run `references/story-discovery.md` —
   interview if the user has no material yet, extract if he brings an outline or
   draft. Output is a concept map: a deck-level header (`visual through-line` +
   `palette`) plus per-slide `claim` / `beat` / `story-role` / `audience` /
   `visual-intent`. Every step below reads this map; the `visual through-line` is the
   subject idiom every visual renders in. Never ask the user to name colors.
0b. **Brand intake.** Before any copy or visual, run `references/brand-intake.md`. Load a brand
   pack if the user gives one (`references/brand-pack.md`). Otherwise read the real brand surface
   (the website the audience knows, not the internal app), write the brand sheet with a source for
   each line (alone: `/deck-visuals:brand`). Never design from a color list alone. With no pack, there is no profile file to
   write by hand: step 7 derives one from the real brand page (`--reference`).
1. **Copy.** Draft slide text. Run `iceberg` on the prose only, never on the
   finished `.html` file — `iceberg` reads markup as prose and will corrupt SVG or
   `<img>` tags.
2. **Render (existing).** Open or generate the deck with `frontend-slides`, or fill the
   brand pack's template when the pack has one. This skill never emits the shell, stage or
   theme CSS itself; it only injects visuals into this output and then gates the result.
3. **Chart injection.** For each number that earns a chart, read
   `references/charts.md`. It points to the built-in `dataviz` skill for form,
   marks, interaction, and color. Build an inline-SVG chart plus a table-view twin.
   Inject `assets/fragments/chart-figure.html`.
4. **Concept-visual injection.** For each concept slide, read
   `references/visual-concepts.md` and apply its decision rule:
   - relationship / flow / architecture → inline-SVG **concept diagram**
     (`assets/fragments/concept-diagram.html`)
   - single idea needing an anchor → **icon** from `assets/icons/`
   - emotional / hero moment → **deferred**. Drop a placeholder and an image-prompt
     spec; do not fabricate a raster. See `references/visual-concepts.md`.
   Render the chosen flavor in the concept map's `visual through-line` (subject idiom)
   and let each visual carry its `story-role`, so the deck's visuals read as one set —
   idiom drives form/metaphor, brand tokens still drive color.
5. **Levity injection.** Read `references/levity.md`. Match the mapped `claim` to a
   scene (analogy-first), preferring `assets/familiar-sources.md`; fall back to
   reaction mode only for slides where the point is the audience's feeling, not a
   concept. Source a verified direct media URL with `WebSearch`/`WebFetch` plus
   `assets/tools/dv-tools check-media-url` — never a guessed URL. Insert GIF fragments
   at a tasteful cadence — openers, section breaks, the payoff. Never every slide.
   Pin the direct media URL, add alt text, respect `prefers-reduced-motion`. Inject
   `assets/fragments/levity-slide.html`. Let the human pick among the 2-3 candidates
   per slot either in chat or via the visual levity picker
   (`assets/onboarding/dv-onboard --form levity`) — see `references/levity.md`.
7. **Review gate.** Freeze the content, then run `assets/scripts/lint_deck.py <deck> --reference
   <brand page URL or file>` (add `--profile` when a pack has one; its keys win). The script measures
   the real page, derives the fonts and bans from it, and checks every slide at two sizes
   (`references/review-gate.md`). Fix every failure and only then show the user. A script judges the
   look, not the author (alone, on any finished deck: `/deck-visuals:lint`). Exit code 2 means it could not run: say so, never claim a pass.
The skill stops once the visuals are injected and the review gate passes. It does not publish or deliver the deck.

## Hard rules

- Never emit a full HTML page, a stage, or theme CSS. Fragments only.
- Every fragment carries its own scoped `<style>` and assumes nothing about the
  host page's classes or globals.
- Every chart ships with a reachable table-view twin.
- Every GIF has alt text and a `prefers-reduced-motion` fallback.
- Never embed a GIF/media URL that hasn't passed `dv-tools check-media-url` (or an
  equivalent manual check) — see `references/levity.md`.
- Colors come from `assets/brand-palette.md`, not ad hoc hex values.
- Visuals render in the deck's subject idiom (concept-map `visual through-line`) so
  they read as one set — but the idiom drives form/metaphor only, never color or
  legibility. Never ask the user to name colors; a per-deck theme is picked from
  swatches (`assets/onboarding/dv-onboard --form palette`) — every theme shares the same validated
  8-slot data palette, but the accent **and a coordinated surface** vary together
  (hue-matched, same pinned lightness/chroma as the house navy tokens — see
  `references/brand.md` and `assets/palette-presets.md`). Never hardcode the house
  navy (`#0a1428`/`#101d38`) as if it were universal — read the chosen theme's
  `surface`/`panel` from `results.json`, and in fragments, prefer the
  `--dv-surface`/`--dv-panel`/`--dv-border`/`--dv-accent` custom properties (with
  the house values as fallback) over hardcoded hex.
- Never run `iceberg:edit` on a rendered `.html` deck.
- No design before a brand sheet. When a brand pack has a template, fill its archetypes and do not
  invent layouts. Never show a deck to the user before the lint passes at both sizes.
- The picker pages (`assets/onboarding/picker.html` and `levity-picker.html`,
  compiled into the local binary) are the full HTML pages this skill owns — local
  tools, never deck artifacts, never injected or delivered. The "fragments only" rule
  governs deck output, not these tools.

## Helper binaries (`dv-tools`, `dv-onboard`)

Run them by their wrapper path, never as a bare command: `assets/tools/dv-tools …` and
`assets/onboarding/dv-onboard …`. The compiled Go binaries are not stored in this
repo. On first use the wrapper downloads the binary for this release and runs it only
if its SHA-256 matches the committed `SHA256SUMS`; it then caches it, so later runs are
instant and work offline. If the download fails and Go is installed, it builds from the
committed source instead.

`assets/scripts/lint_deck.py` is the exception. It is a standard-library Python script with no binary, so
run it directly: `python3 assets/scripts/lint_deck.py …`. It needs Chrome or Chromium on the machine.

If a wrapper exits with `no verified binary and no Go toolchain`, or with
`checksum mismatch`, stop and tell the user: they need network access to GitHub, or Go
installed, and a checksum mismatch means the release asset was altered, so do not work
around it. Never skip validation (`validate-palette`, `check-media-url`) or invent its
output because a binary is unavailable.

## Reference map

| Need | Read |
|---|---|
| Rebuilding the presenter profile by swipe | `references/onboarding.md` |
| The swipe catalog (config) | `assets/show-catalog.md` |
| Meme fallback for when no familiar source fits | `assets/meme-library.md` |
| The onboarding + levity picker pages (local tools) | `assets/onboarding/picker.html`, `assets/onboarding/levity-picker.html` |
| Shared picker styling (both pages) | `assets/onboarding/picker.css` |
| The picker server (`--form onboard`/`levity`/`palette`): Go source + the `dv-onboard` wrapper that fetches the pinned binary | `assets/onboarding/server/`, `assets/onboarding/dv-onboard` |
| Coverage check — 3 options per concept shape | `assets/tools/dv-tools coverage` |
| Building the concept map (interview vs extract) | `references/story-discovery.md` |
| Chart vs diagram vs icon vs placeholder | `references/visual-concepts.md` |
| Chart rules, `dataviz` handoff | `references/charts.md` |
| Analogy-first levity, reaction mode, WebSearch sourcing, cadence, accessibility, taste | `references/levity.md` |
| The user's curated analogy source list | `assets/familiar-sources.md` |
| Deck theme tokens, layer boundaries, subject-idiom layer | `references/brand.md` |
| Validated 8-slot palette + ramps | `assets/brand-palette.md` |
| Per-deck themes — accent + coordinated surface (swatch-picked, validated, shared data palette) | `assets/palette-presets.md`, `assets/onboarding/dv-onboard --form palette` |
| Icon set | `assets/icons/` |
| Injectable fragments | `assets/fragments/` |
| Verify a GIF/media URL resolves | `assets/tools/dv-tools check-media-url` |
| Look at the real brand before designing; the side-by-side check | `references/brand-intake.md` |
| What a team provides (profile, sheet, template, references) | `references/brand-pack.md` |
| Mechanical look check of a finished deck | `references/review-gate.md`, `assets/scripts/lint_deck.py` |
