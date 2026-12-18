---
name: lint
description: >
  /deck-visuals:lint — Check how a finished HTML deck looks, by numbers, and say in plain words what to fix on each slide.
  It opens the deck in headless Chrome at two screen sizes and checks the typeface, text size, word count, shadows,
  pill tags, boxed cards, patterns, all-caps headings, tables behind charts, text running off the page and text on
  top of text. With a brand page it also learns what the brand never does and holds the deck to it.
  Trigger when the user says "check how this deck looks", "does this deck match our brand", "lint the deck",
  "is this deck on brand", or runs /deck-visuals:lint. It changes nothing in the deck.
argument-hint: "<deck.html> [--brand <Notion page URL or brand pack>] [--reference <brand site URL or file>]"
allowed-tools: Read, mcp__notion__notion-fetch, Bash(python3 *lint_deck.py*)
---

# /deck-visuals:lint

You run the look check on a deck and explain the result to someone who does not write code.
The rules are in `../deck-visuals/references/review-gate.md`. Read that file first. Do not copy its rules here.

## Steps

1. Get the deck path from the argument. If there is none, ask for it. Never change the deck.
2. Get the brand source, in this order: a brand pack the user gave (a Notion page URL or a folder; see
   `../deck-visuals/references/brand-pack.md`); a `--reference` URL or file. With a Notion page, fetch it, read the
   limits yourself, and pass them inline as `--profile '<json>'`: the user saves and converts nothing. With none of
   them, ask once: "Which page shows the brand, for example the company website?"
3. Run the script. It lives next to this skill at `../deck-visuals/assets/scripts/lint_deck.py`.

   ```bash
   python3 <skill-base>/../deck-visuals/assets/scripts/lint_deck.py <deck.html> --plain [--reference <url>] [--profile '<json from the pack>']
   ```

4. Read the exit code.
   - `0`: say the deck passed at both sizes. Add that a script does not judge taste, so one human look is still needed.
   - `1`: list each failure as one plain sentence, grouped by slide, in the order the script prints them. Then say
     in one line which fix removes the most failures. Do not edit the deck unless the user asks.
   - `2`: say "the check did not run", and why. Never say the deck passed. Ask for `--chrome <path>` if Chrome is missing.

## Say it like this

"Slide 2 uses the wrong font. The brand font is Manrope. Change the text to Manrope, or tell me if the brand
file is out of date." One sentence per failure. No flag names, no "profile", no "limit" without a number.
