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

## Where the pack lives

The team decides. `deck-visuals` only needs a path or a pasted folder.
