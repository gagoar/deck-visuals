# Brand intake — look at the real brand before designing

Run this after story discovery and before any copy or visual. It stops the most common
failure: an agent reads a color list, designs from its own taste (cards, pills, shadows,
all-caps), and a person then corrects it over many rounds.

Facts about a brand (a hex value, a font name) do not say how the brand feels. A page does.
So the intake works from the page the audience knows, and it is checked by a script, not by
the agent's own eye.

## Order of sources

1. **A brand pack**, if the user gives one (`references/brand-pack.md`). Load it. Skip the rest of
   this file. Use its template and its profile as they are.
2. **The surface the audience knows**: the public website or the main product page, not the
   internal app. Open it, take screenshots, and read the CSS of its main components.
3. **The token file** of the repo, only to confirm values you already saw on the page.

When the website and the app disagree (a different typeface, a different surface), the website
wins. Say which one you chose and why.

## What to write down: the brand sheet

Write a short sheet before any design. Each line names its source (a file, a component, a screenshot).

- **Type**: the display, body and label families; weights; tracking; case (sentence case or caps).
- **Color roles** as the surface uses them: page, band, ink, accent, marker. Which color is rare.
- **Surface**: are there boxes, shadows, rounded pills, patterns, glows, hairlines? List what the page does and what it never does.
- **Motif**: one repeated shape or line the brand uses.
- **Density**: how many words one block holds on the real page.
- **Voice**: sentence length, person, tone.

Never ask the user to name colors. Ask them to point at a page.

## Compare with the real page, by script

This is the last step of the pipeline (SKILL.md step 7), after the deck exists and its content is frozen. Do
not compare by eye. Run the lint with the reference page and let it measure:

```bash
python3 assets/scripts/lint_deck.py deck.html --reference https://the-brand-site.example
```

It opens the reference page, reads the fonts it really renders, and notes what the page never uses
(pills, shadows, all-caps headlines, dot patterns). Those become the limits for every slide.
A pack's `profile.json` (`--profile`) overrides the derived keys. See `references/review-gate.md`.

After it passes, answer these four questions once, against a screenshot of the reference page, and write
the four answers in your hand-off message to the user. They cover what a script cannot: the feel. A hand-off
without the four answers is incomplete.

1. Same typeface family and case?
2. Same surface treatment (boxes, shadows, patterns, glow)?
3. Same density (words per block)?
4. Same color roles, with the marker color rare?
