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

## Room 1: שידור שבור (`rooms/shidur/`)

- One data source, `room.js`: message "כל הכבוד", key 7, flipped bit at address 3 in the column worth 2. Every bit, table and the answer key are computed from it, so the three parts always agree.
- Words are 8 bits: 7 data bits (64 on the left) and an even-parity bit on the right. 8 words plus a column-parity word = 72 bits, printed as tape pieces of 26, 26 and 20.
- "Hebrew ASCII": Windows-1255 minus 128 (א = 96 to ת = 122, finals included); space = 32.
- Wheel: 23 symbols (22 letters and the space, the space is encrypted too). Decrypt: inner א opposite outer number = key.
- Cipher text: צקזלצטמכ. A group that skips the bit fix gets מ instead of ל at address 3.
- Parts: `index.html` (teacher), `students.html` (6 pages, plain A4 portrait), `bristol.html` (3 pages, A4 bristol landscape). Print at 100%; cells are 10 mm.
- Printables are delivered as PDF: `rooms/<slug>/pdf/<slug>-students.pdf` and `-bristol.pdf`, built from the HTML print pages by `scripts/build_pdfs.py` (Playwright). Rebuild and commit the PDFs whenever a room changes.

## Companion book

A teacher's book that grows with the rooms: one chapter per room with background (science, technology, math, history, ethics) and, at the end, how to operate the room. Source is Markdown in `book/`; `scripts/build_book.py` builds `book/index.html` and `book/pdf/escape-rooms-book.pdf` (17×24 cm, page numbers). Process and review gates: `docs/plan.md`.
