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

## חדר 5 · הנפה

`python scripts/nafa.py` מפיק את הערכה, המצגת, הסרטונים, איורי הפרק ואת הספר ומריץ את בדיקות החדר. השתמשו בתלויות של חדר 2. מחולל הנפה נעזר בפונקציות ציור מ־sfina.py ובתבנית הצפייה של סרגל החישוב. מקור הפרק ב־book/05-nafa.md. הדגל `--print-only` מדלג על קידוד סרטונים שכבר קיימים. `python scripts/nafa.py --check` בודק את הקבצים הקיימים ללא בנייה. אם שונו דפי הפעילות או דוגמאות הסרטונים יש לבצע הפקה מלאה.

[החלטות וחומרי הכנה](docs/rooms/nafa.md) · [דף המורה](https://avisalmon.github.io/escape-rooms/rooms/nafa/)
