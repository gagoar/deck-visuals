# Review gate — a script judges the look, not the author

The agent that made a deck shares its blind spots, so its own review misses them. Run a script.

```bash
python3 assets/scripts/lint_deck.py deck.html --reference https://the-brand-site.example \
    [--profile brand-pack/profile.json]
```

`--reference` measures the real brand page and derives the font list and the bans from it, so no
profile file has to be written by hand. `--profile` keys override the derived ones. With neither, the
generic defaults apply.

It opens the deck in headless Chrome at the stage size and at one smaller size, shows each slide
in turn, and reads the computed styles. It fails on:

- a font outside the profile, too many font families, or a font that is set but not loaded (the text then shows in a fallback)
- text below the size floor
- more words than the budget on a slide
- too many shadows (box, text and drop-shadow filters), pills, or filled rounded boxes
- a repeating dot or line pattern, when the profile forbids it
- all-caps text above the caps limit, whether set by CSS or typed in capitals
- text that is scaled below the size floor by a transform
- text that leaves the stage, is clipped, or overlaps other text
- a chart with no table twin

Each failure names the slide. Exit code 1 means fix and run again. Exit code 2 means the tool could not
run. Then: pass `--chrome <path>` if Chrome is installed elsewhere, fix `--slide-selector` or
`--stage-selector` if no slide matched, or check the reference URL if it could not be read. If it still
cannot run, tell the user the lint did not run, hand the deck over as unchecked, and never claim a pass.

Use `--slide-selector` and `--stage-selector` when the deck does not use `.slide` and `#stage`.

## What it does not do

It does not judge taste or story, and it cannot read text that is baked into a picture.
A slide that is one image passes the word count. It catches the mistakes that people otherwise point out again and
again: the wrong font, too much text, too much ornament, text off the page. The side-by-side step in
`references/brand-intake.md` and one human look after a pass cover the rest.

## Order

1. Freeze the content. A look change must not carry new facts.
2. Build the deck from the pack's archetypes.
3. Run the lint until it passes at both sizes.
4. Do the side-by-side with the reference screenshot.
5. Show the user once.
