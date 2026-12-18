---
name: brand
description: >
  /deck-visuals:brand — Look at a company's real brand page, or read its brand pack, and write down how its decks must
  look, before anything is designed: typeface, color roles, what the surface does and never does, motif, density and
  voice, each with its source. Trigger when the user says "get the brand for this deck", "what does our brand look
  like", "load the brand pack", or runs /deck-visuals:brand. It writes nothing to disk. It shows the brand sheet and
  asks where to keep it.
argument-hint: "<brand site URL | brand pack path | Notion page URL>"
disable-model-invocation: true
allowed-tools: Read, WebFetch, mcp__notion__notion-fetch, mcp__notion__notion-get-file-content, mcp__notion__notion-get-file-download-urls
---

# /deck-visuals:brand

You build the brand sheet for a deck. The method is in `../deck-visuals/references/brand-intake.md`. The pack
format is in `../deck-visuals/references/brand-pack.md`. Read both first. Do not copy their rules here.

## Steps

1. Read the argument.
   - A **Notion page URL**: fetch it with `notion-fetch`. It is a brand pack, written for people in any shape.
     Follow "A pack on a Notion page" in `brand-pack.md`: read the rules and the sheet by meaning, turn the limits
     into profile keys yourself, and read the attached files with `notion-get-file-content`. Never ask the user to
     save, convert or paste anything. Ask only when a rule is unclear.
   - A **folder path**: read `profile.json`, `brand-sheet.md`, and the template if there is one.
   - A **website URL**: no pack exists. Follow the intake: read the real page, not the internal app, and write the
     sheet with a source for each line.
2. Show the brand sheet and, when a pack was read, the profile keys that will limit the deck.
3. Say what comes next: build the deck from the pack's template, then run `/deck-visuals:lint`.
4. Ask where to keep a sheet you wrote yourself (a pack on Notion is the recommended home). Do not write files.

If a Notion fetch fails, say so and name the page. Never guess a brand from memory.
