# Escape Rooms

Escape rooms project.

## Run

```
python -m venv env
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
```

## GitHub Pages

Served from `index.html` at https://avisalmon.github.io/escape-rooms/

## שני חדרי הדוגמה

[למידה דרך גילוי](docs/method.md) · [מחזור העבודה](docs/plan.md) · [מצב הבדיקות](HANDOFF.md)

התקינו בנוסף Chromium או `python -m playwright install chromium`, את Ghostscript להפקת הספר בשחור־לבן, את FFmpeg עם libx264 ואת DejaVu Sans. להפקת עברית בסרטונים נדרשת תמיכת RAQM ב־Pillow. הפעילו משורש הפרויקט.

```sh
python scripts/build_book.py
python scripts/shidur.py
python scripts/sargel.py
python scripts/check_pilots.py
```

הדגל `--print-only` בשני תסריטי החדרים מפיק דפי הדפסה וקודים ובודק אותם בלי לקודד סרטונים מחדש. לאחר שינוי באיורים או ברכיבי ההדגמה הפיקו גם סרטונים. שמרו את כתובות הצפייה שכבר מודפסות בערכות.
