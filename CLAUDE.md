# Escape rooms: instructions for every chat
מועמדים לאישור השיטה הם חדרים 1 ו־9. קראו את docs/method.md לפני עבודה. הנחיות האריזה והגילוי שם גוברות על תיאורים היסטוריים. מצב הבדיקות ב־HANDOFF.md.

Read `docs/plan.md` first. It is the plan we follow: the rooms and the companion book are built together, one room + one chapter at a time.

## The rule that matters most

**Before every room and before every book chapter, stop and review the direction with Avi.** Present a short proposal (story, learning goals, stages, final message, age, time, chapter outline) and wait for his approval before writing or building. Also stop for review between the steps of the cycle in `docs/plan.md` (background draft, built room, operating section).

## Every fact has a source (Avi, 2026-12-05)

Nothing is written from memory. Every fact in the book, the teacher pages and the student pages (dates, names, numbers, standards, history, claims about technology) is checked against a reliable source (standards bodies, original papers, official sites, reputable encyclopedias) and cited as a numbered footnote in the chapter's Markdown. The source list shows on the site (book/index.html) only; the printed PDF hides the markers and the list and prints one line pointing to the site, so no pages are wasted. A claim that cannot be verified is removed. Facts computed from the room's own data need no source.

## Where things are

- Rooms: `rooms/<slug>/` (teacher `index.html`, `students.html`, `bristol.html`, `room.js`, `pdf/`). PDFs: `.\env\Scripts\python.exe scripts\build_pdfs.py`.
- Book: Markdown chapters in `book/` (order in `book/chapters.txt`, template `book/_template.md`). Build HTML + PDF: `.\env\Scripts\python.exe scripts\build_book.py`. The `.md` files are the source; never hand-edit `book/index.html` or the PDF.
- Main page room cards: `index.html`; rooms not built yet carry the "בבנייה" badge. Backlog: `docs/backlog.md`. Design and room decisions: `docs/spec.md`.

Lessons learned (what went wrong and the rule that came out of it) go in `docs/lessons.md`. This repo is independent: nothing about it goes into babook.

## Style

Hebrew, right to left, riso design (see `docs/spec.md`). Plain human writing: no em dashes, no emojis. Virtualenv is `env`.

## How the book explains (Avi, 2026-12-06: "keep this style")

Chapter 1 is the model for every chapter, and Avi approved its style and structure.
- Start from what the reader already knows, one idea at a time, each idea with a figure, and most with an example taken from the room itself (the same bits, numbers and letters the students see).
- End each section with a "בקצרה" box. Use "נסו בעצמכם" boxes for things to try with the class, and a "בכיתה אפשר להגיד" box for teacher scripts. Every stage of the operating section has: what they do, approval, a one-minute class explanation, and hints.
- Professional terms carry the English term in parentheses where they are defined, for example **התקפת כוח גס** (brute-force attack), because that is the term engineers actually use. Do this in the book, on the teacher page, and lightly on the student pages.
- Say what students do "בעצמם", never "ביד".
- Before publishing a room, solve it from the printed PDF itself (tape colours, table, wheel positions), not from the code, and check every hint against the actual data (a hint about something that can never happen is a bug).
- Every chapter ends (before the operating section) with a "למתקדמים" section, required (Avi, 2026-12-06: "בכל פרק"): the real thing as professionals see it (real instruments, real times, frequencies and voltages, an experiment to try). Chapter 1 has one on UART and the oscilloscope (Avi, 2026-12-06).
