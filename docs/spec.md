# Spec

## Design

Chosen 2026-12-04: direction 6, "riso poster" (see `designs/6-riso.html`).

- Riso print colors: pink `#ff48b0`, blue `#0078bf`, yellow `#ffe800`, on paper `#f6f2ea`; black `#111` for text and thick 6px rules.
- Shapes overlap with `mix-blend-mode: multiply`, like two ink layers; halftone dots for texture.
- Titles are cut-out "ransom note" blocks, each word in a different font and color, slightly rotated, with a hard black shadow.
- Fonts (Google Fonts, Hebrew): Suez One, Karantina, Rubik Spray Paint, Rubik.
- Sections are separated by thick black lines, not cards; no soft shadows, no rounded buttons.
- Hebrew, right to left. Desktop first, very good on phone.

Shared styles live in `assets/style.css`. The other six directions stay in `designs/` for reference.

## What an escape room is

Every room is a story, and every room has three parts:

1. **Teacher page (HTML, on the site).** The story, the challenge, how to prepare and run it, and what can be taught and explained at each puzzle and step.
2. **Student pages (print on plain A4).** The instructions and the story text the groups receive.
3. **Cut-and-build sheets (print on A4 bristol).** Sheets the teacher cuts, folds and assembles; these are the puzzles the students physically use (wheels with split pins, windows, folds, tape).

First room (planned): a computer message that was sent, encrypted, and arrived with errors. Topics: communication, encryption, error correction.
