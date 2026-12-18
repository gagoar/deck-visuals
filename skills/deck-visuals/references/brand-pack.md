# Brand pack — what a team provides so the first render is on brand

A brand pack is a small folder that a team keeps and gives to the deck. `deck-visuals` does not
own any brand. It reads the pack.

```
brand-pack/
  profile.json        the budgets and bans the lint enforces
  brand-sheet.md      the brand sheet (see brand-intake.md), with sources
  template.html       an optional, tested slide template with archetypes to fill
  reference/          screenshots of the real brand surface, for the side-by-side
```

## profile.json

Every key is optional. These are the keys `assets/scripts/lint_deck.py` reads:

- `fonts`: the allowed font families, for example `["Manrope"]`. Empty means "at most `max_font_families`".
- `min_font_px`: the smallest text size on the stage.
- `max_words`: the most visible words on one slide.
- `max_shadowed`, `max_pills`, `max_boxes`: ornament budgets per slide.
- `forbid_dot_grid`: fail on a repeating dot or line pattern.
- `max_caps_px`: text larger than this must not be all caps. `0` turns the check off.
- `require_table_twin`: every chart needs a table.
- `stage`: the fixed stage size, `1920x1080` by default.

## template.html (optional, recommended)

A template is where taste lives. An agent that invents each layout repeats its own habits. An agent
that fills a tested archetype does not. A good template holds the stage and its scaling, the type
and color variables, the chrome (logo, counter, progress, arrows), and a short list of archetypes,
for example a title-and-diagram slide, a ledger of rows, a rail, a big number, a dark closing slide.
It holds no deck content.

When a pack has a template, the agent must pick from its archetypes. It invents a layout only when
none fits, and then lints it.

## A pack on a Notion page

A team can keep its pack on one Notion page that the plugin reads through the Notion connector. This is the
recommended home: it is shared, versioned by Notion, and needs no repo access.

**The page is for people.** Nobody saves, converts or pastes anything. A person gives the page URL to Claude; the
agent reads the page, in whatever shape the team wrote it, and shapes it into what the tools need. The headings and
file names below are a suggested layout, not a format. The agent must find each part by meaning, and ask the user
when a rule is unclear.

Suggested layout:

- `## Limits for every slide`: plain bullets (typeface, smallest text, words per slide, shadows, pills, boxes,
  patterns, caps, table twins). A JSON block is allowed but not needed.
- `## Brand sheet`: the sheet as plain text, one line per decision, each with its source.
- `## Template`: the slide shell as an attached file `template.html`. It holds the stage, the type and color
  variables, the chrome and the script, and placeholders, never content: `{{TITLE}}`, `{{SUMMARY}}`,
  `{{FONT_FACES}}`, `{{SLIDES}}`. Under it, `### Archetypes`: an attached `archetypes.html` with the slide layouts
  to fill. They use `{{LOGO}}`.
- `## Fonts`: one attached `font-faces.css` with ready `@font-face` rules (base64). Notion refuses `.woff2`
  uploads, so ship the rules as CSS. It goes whole into `{{FONT_FACES}}`.
- `## Logo`: the logo as an attached image. The agent base64-encodes it into `{{LOGO}}`.
- `## Reference`: screenshots of the real brand surface.

How the agent reads it (the lint script cannot call Notion, so the agent does):

1. `notion-fetch` the page. Turn the limits into profile keys itself, and pass them inline:
   `lint_deck.py <deck> --profile '{"fonts":["Manrope"],...}'`. No temporary file, no step for the user.
2. Read the brand sheet from the page text.
3. Read each attached file with `notion-get-file-content` (files up to 5 MiB), or get a link with
   `notion-get-file-download-urls`. Fill the template: `font-faces.css` into `{{FONT_FACES}}`, the archetype slides into
   `{{SLIDES}}`, and the base64 logo into `{{LOGO}}`.
4. Run `lint_deck.py --profile '<json>'` (and `--reference` for the live page).

The page must be readable by the Notion connection of whoever runs the plugin: share it with the team.
If a fetch fails, the agent says so and stops. It never guesses the brand.

## Where the pack lives

The team decides: a folder, or a Notion page as above. `deck-visuals` only needs the path or the page URL.
