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

## חדר 2 · הספינה החשוכה

המקור לדפי החדר, המצגת, קודי QR, איורי הפרק והסרטונים הוא `scripts/sfina.py`. התוכן העיוני ב־`book/02-sfina.md`. השתמשו בסביבת ההפקה של חדרי הדוגמה עם ffprobe. סדר ההפקה חשוב כי בניית הספר מטמיעה את האיורים בכיתוביהם במצגת ובדף המורה.

```sh
python scripts/sfina.py
python scripts/build_book.py
python scripts/check_pilots.py
```

אפשר להעביר `--print-only` ל־sfina.py אם הסרטונים קיימים ולא השתנו חומרי ההדגמה. לבדיקה ללא כתיבה של ערכת חדר 2 בלבד הריצו `python -c "from scripts.sfina import verify; verify()"`.
