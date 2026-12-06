# סרגל החישוב

> **טיוטה לסקירה.** חלק "תפעול החדר" ייכתב אחרי שהחדר ייבנה.
>
> **החדר בקצרה:** המחשב של החללית נשרף, ונשאר רק סרגל חישוב מנייר. הקבוצות בונות אותו, מגלות למה הוא כופל, ומחשבות איתו את ארבעת מספרי ההצתה שפותחים את המנעול. כיתה ט׳ ומעלה, בלי ידע מוקדם בלוגריתמים, 60 עד 80 דקות, קבוצות של 3 עד 5, סרגל אחד לכל קבוצה.
>
> **מה לומדים:** מה זה לוגריתם, למה כפל יכול להפוך לחיבור, סקאלה לוגריתמית, הערכה של סדר גודל, ודיוק של מדידה.

הפרק הזה בנוי כמו הפרק על "שידור שבור": מתחילים ממה שכולם מכירים, כפל וחיבור, ומתקדמים צעד אחר צעד עד הסרגל שהתלמידים מחזיקים ביד. כמעט כל רעיון מופיע עם איור, ורוב הדוגמאות לקוחות מהסרגל עצמו.

החללית בחדר דמיונית, אבל הרעיון אמיתי: הצוות של אפולו 13 החזיק סרגל חישוב על הסיפון, באפריל 1970.[^apollo13] נחזור לזה בפרק הטכנולוגיה.

## המסלול בקצרה

![איור 9.1: כל החדר בשרשרת אחת. מבריסטול גזור ועד קוד של ארבע ספרות.](img/09-chain.svg)

1. **בונים.** גוזרים מבריסטול גוף ולשון, ומכניסים את הלשון לחריץ שבגוף.
2. **הכפל הראשון.** הוראה אחת בלבד, ויוצא 2×3=6. ואז דף קצר שמסביר למה זה עובד.
3. **כפל.** מספרים לא עגולים, שאי אפשר לחשב בקלות בראש.
4. **מקום הנקודה.** הסרגל נותן ספרות, והראש מחליט אם זה 6, 60 או 600. כאן נכנס גם חילוק.
5. **מספרי ההצתה.** ארבעה חישובים מהסיפור. כל תוצאה נותנת ספרה, וארבע הספרות פותחות את המנעול.

## המדע

### שני סוגים של גדילה

נתחיל משאלה פשוטה. יש שתי דרכים להגדיל מספר שוב ושוב: להוסיף לו משהו בכל צעד, או לכפול אותו במשהו בכל צעד. מי שמוסיף 2 בכל צעד מגיע אחרי 10 צעדים ל-20. מי שמכפיל ב-2 בכל צעד מגיע ל-1,024.

![איור 9.2: מוסיפים 2 מול מכפילים ב-2. בהתחלה ההבדל קטן, ואחרי עשרה צעדים כבר אין מה להשוות.](img/09-growth.svg)

לגדילה מהסוג הראשון קוראים **לינארית** (linear), ולשנייה **מעריכית** (exponential). גדילה מעריכית מפתיעה כמעט את כולם, כי בהתחלה היא נראית רגועה. האגדה הידועה על ממציא השחמט מספרת שביקש גרגר חיטה אחד על המשבצת הראשונה, שניים על השנייה, ארבעה על השלישית, וכך הלאה. על כל הלוח יוצאים 2⁶⁴ פחות 1 גרגרים, יותר מ-18 מיליארד מיליארד.[^chess]

גם בעולם של היום יש דוגמה מפורסמת. ב-1965 כתב גורדון מור, ממייסדי אינטל, שמספר הרכיבים על שבב גדל בערך פי 2 בכל שנה.[^moore] ב-1975 עדכן את התחזית להכפלה בכל שנתיים, והיא נודעה בשם **חוק מור** (Moore's law).[^chm]

### לעבור מעולם הכפל לעולם החיבור

כפל של מספרים גדולים קשה, וחיבור קל. הרעיון של הפרק כולו הוא דרך להחליף אחד בשני. נראה אותו קודם עם חזקות של 2:

![איור 9.3: טבלה של הכפלות. כדי לכפול 16 ב-64 לא כופלים בכלל: מחברים את מספר ההכפלות, 4 ועוד 6, וחוזרים לטבלה.](img/09-napier.svg)

16 הוא 2 כפול עצמו 4 פעמים, ו-64 הוא 2 כפול עצמו 6 פעמים. לכן 16×64 הוא 2 כפול עצמו 4+6=10 פעמים, כלומר 1,024. את הכפל הקשה החליף חיבור קל, 4 ועוד 6. כל מה שצריך הוא טבלה שאומרת, לכל מספר, כמה הכפלות הוא.

### מה זה לוגריתם

למספר ההכפלות הזה קוראים **לוגריתם** (logarithm). בבסיס 10, שהוא הבסיס של הסרגל, הלוגריתם של מספר הוא כמה פעמים צריך לכפול את 10 בעצמו כדי להגיע אליו.

![איור 9.4: לוגריתם עונה על שאלה אחת: כמה פעמים צריך לכפול. log 1000 הוא 3.](img/09-logmeaning.svg)

עם 100 ו-1,000 זה קל: <bdi dir="ltr">log 100 = 2</bdi>, <bdi dir="ltr">log 1000 = 3</bdi>. ומה עם 2? צריך "לכפול את 10 בעצמו" פחות מפעם אחת, ולכן הלוגריתם הוא שבר: <bdi dir="ltr">log 2 ≈ 0.301</bdi>. לא חייבים להבין עד הסוף מה זה לכפול 0.301 פעמים. מספיק לדעת שהלוגריתם מודד כמה "גדול" מספר במובן של כפל, ושלוגריתם של מכפלה הוא סכום של לוגריתמים.

<div class="try" markdown="1">
1. שאלו את הכיתה: כמה זה 32 כפול 32? אחרי שמישהו מחשב (1,024), הראו את הטבלה של איור 9.3: 32 הוא 5 הכפלות, 5 ועוד 5 הם 10, ו-10 הכפלות הן 1,024.
2. ועכשיו 8 כפול 128, רק בעזרת הטבלה. (3 ועוד 7 הם 10, כלומר 1,024.)
3. שאלה לחשיבה: מה צריך לעשות בטבלה כדי לחלק? (לחסר.)
</div>

<div class="sum" markdown="1">
- גדילה לינארית מוסיפה בכל צעד. גדילה מעריכית כופלת, ובסוף משאירה את הלינארית הרחק מאחור.
- לוגריתם הוא "כמה פעמים כופלים". בבסיס 10: <bdi dir="ltr">log 1000 = 3</bdi>.
- הלוגריתם של מכפלה הוא סכום הלוגריתמים. לכן כפל יכול להפוך לחיבור.
</div>

## הטכנולוגיה

### טבלאות: הכלי הראשון

הטריק של איור 9.3 עובד רק עם חזקות של 2. כדי שיעבוד עם כל מספר, צריך טבלה של לוגריתמים לכל המספרים, ואת זה מישהו צריך לחשב פעם אחת, בעבודה ארוכה מאוד. ג'ון נאפייר פרסם את הלוגריתמים ב-1614,[^napier] והנרי בריגס, שביקר אותו ב-1615, הוציא ב-1617 טבלאות בבסיס 10.[^briggs] מכאן, כל מי שצריך לכפול מספרים ארוכים מחפש את הלוגריתמים שלהם בטבלה, מחבר, ומחפש בטבלה את התוצאה.

### סקאלה ומחוגה

הצעד הבא היה לוותר על המספרים בטבלה ולהשתמש באורכים. אדמונד גנטר מלונדון סימן ב-1620 סקאלה לוגריתמית לאורך סרגל ישר: כל מספר עומד במרחק מתחילת הסרגל ששווה ללוגריתם שלו.[^oughtred-soc] כדי לכפול, לוקחים מחוגה (dividers), פותחים אותה לאורך של מספר אחד, ומעבירים את הפתיחה לסוף של המספר השני.[^gunter]

![איור 9.5: כפל בסקאלה של גנטר. האורך מ-1 עד 2, כשמניחים אותו החל מ-3, נוחת על 6.](img/09-gunter.svg)

### שתי סקאלות שמחליקות: סרגל החישוב

ויליאם אוטרד עשה את הצעד האחרון, כנראה עד 1622: במקום מחוגה, שתי סקאלות לוגריתמיות שמחליקות זו לאורך זו.[^lindahall] זה **סרגל החישוב** (slide rule).

![איור 9.6: חלקי הסרגל. הסקאלה C על הלשון, הסקאלה D על הגוף, וסמן שקוף שעוזר לקרוא.](img/09-anatomy.svg)

לסרגל שלושה חלקים:

- **הגוף** (body): החלק הקבוע. עליו הסקאלה **D**.
- **הלשון** (slide): הרצועה שמחליקה בתוך הגוף. עליה הסקאלה **C**, זהה ל-D.
- **הסמן** (cursor): חלון שקוף עם קו, שמחליק על הכל ועוזר להעביר קריאה מסקאלה לסקאלה.

### איך כופלים

![איור 9.7: 2 כפול 3. מזיזים את הלשון כך שה-1 שלה עומד מול 2 של הגוף, ומתחת ל-3 של הלשון קוראים 6.](img/09-multiply.svg)

כדי לכפול 2 ב-3:

1. מזיזים את הלשון עד שה-1 שלה עומד בדיוק מול 2 של הגוף.
2. מחפשים 3 על הלשון, וקוראים מה עומד מתחתיו על הגוף: 6.

מה קרה? המרחק מ-1 עד 2 על הגוף הוא log 2. המרחק מ-1 עד 3 על הלשון הוא log 3. הנחנו אותם זה אחרי זה, וחיברנו אורכים: <bdi dir="ltr">log 2 + log 3 = log 6</bdi>. הסרגל לא יודע לכפול. הוא יודע רק לחבר אורכים, וזה מספיק.[^ingersoll]

![איור 9.8: למה זה עובד. על הסקאלה, 1, 2, 4 ו-8 עומדים במרחקים שווים, כי כל צעד הוא כפל ב-2. מרחק על הסרגל הוא כמה פעמים כפלנו.](img/09-why.svg)

### איך מחלקים

חילוק הוא אותו דבר בכיוון ההפוך: מחסרים אורכים.

![איור 9.9: 6 חלקי 3. מעמידים 3 של הלשון מעל 6 של הגוף, ומתחת ל-1 של הלשון קוראים 2.](img/09-divide.svg)

### מאות שנים של חישוב

סרגלי חישוב היו הכלי של מהנדסים ומדענים במשך יותר משלוש מאות שנה. אגודת אוטרד (Oughtred Society), שמתעדת את ההיסטוריה של סרגלי החישוב, כותבת שבעזרתם תוכננו כמעט כל המבנים הגדולים שנבנו בתקופה הזאת, ומונה ביניהם את גשר שער הזהב ואת פרופיל הדחף של טיל רדסטון.[^oughtred-soc]

גם בחלל הם היו שם. נאס"א בחרה לצוותים של אפולו סרגל מתכת קצר, באורך 5 אינץ', דגם Pickett N600-ES, שהיה נפוץ אז בקרב מהנדסים, מדענים וסטודנטים. את החישובים הקריטיים עשו המחשבים, והסרגל שימש לחישובים שגרתיים יותר. הסרגל של צוות אפולו 13 נמצא היום באוסף מוזיאון האוויר והחלל של הסמיתסוניאן.[^apollo13]

### הסוף: המחשבון

ב-1972 הכריזה חברת HP על ה-HP-35, מחשבון כיס מדעי, ופרסמה אותו כ"סרגל חישוב אלקטרוני מהיר ומדויק מאוד". לפי ציון הדרך של IEEE, הסרגל, שליווה דורות של מהנדסים, הפך למיושן בתוך שנה.[^hp35] חברת Keuffel & Esser, מהיצרניות הגדולות, הפסיקה לייצר סרגלים ב-11 ביולי 1976, ואת האחרון שיצא מהפס תרמה לסמיתסוניאן.[^ke]

ויש לסיפור סוף מפתיע. מהנדס של HP, במאמר על החישובים של ה-HP-35, כתב שהשיטה שבחרו לחישוב לוגריתמים תוארה לראשונה ב-1624, על ידי הנרי בריגס.[^hpj] המכשיר שהחליף את הסרגל עושה בפנים כמעט את אותו טריק.

<div class="sum" markdown="1">
- טבלאות לוגריתמים (1614, 1617), סקאלה ומחוגה (1620), ושתי סקאלות מחליקות (בערך 1622).
- כפל הוא חיבור של אורכים, וחילוק הוא חיסור של אורכים.
- הסרגל שימש מהנדסים יותר משלוש מאות שנה, עד שהמחשבון החליף אותו בשנות ה-70.
</div>

## המתמטיקה

### החוק שמאחורי הכל

כל הפרק נשען על חוק אחד של חזקות: כשכופלים חזקות של אותו בסיס, מחברים את המעריכים. <bdi dir="ltr">10² × 10³ = 10⁵</bdi>, כי 100 כפול 1,000 הוא 100,000. בלשון של לוגריתמים, אותו חוק נראה כך:

<bdi dir="ltr">log(a × b) = log a + log b</bdi>

ובחילוק: <bdi dir="ltr">log(a ÷ b) = log a − log b</bdi>. כפל הופך לחיבור, וחילוק לחיסור.[^whipple]

### איך בונים סקאלה לוגריתמית

בסרגל רגיל, כל סנטימטר שווה לכל סנטימטר אחר. בסקאלה לוגריתמית, המרחק של כל מספר מתחילת הסקאלה הוא הלוגריתם שלו, כפול אורך הסקאלה. בסקאלה באורך 250 מ"מ, למשל, 2 עומד ב-<bdi dir="ltr">250 × 0.301 ≈ 75</bdi> מ"מ, ו-10 בסוף, ב-250 מ"מ.

![איור 9.10: איפה שמים כל מספר בסקאלה באורך 250 מ"מ. המספרים הכחולים הם המרחק במילימטרים מהקצה השמאלי.](img/09-build.svg)

### הקטעים הולכים וקטנים

בסקאלה לוגריתמית, הקטע מ-1 עד 2 ארוך בהרבה מהקטע מ-9 עד 10. הסיבה: מ-1 ל-2 זה כפל ב-2, ומ-9 ל-10 זה כפל ב-1.11 בלבד. הקטע מ-1 עד 2 תופס 30.1% מהסקאלה, והקטע מ-9 עד 10 רק 4.6%. נחזור למספרים האלה בחלק "למתקדמים", כי הם מסתתרים גם בעולם.

![איור 9.11: כמה מהאורך תופס כל קטע. מ-1 עד 2 כמעט שליש מהסקאלה.](img/09-shrink.svg)

### הסרגל נותן ספרות, הראש נותן את הנקודה

על הסרגל יש רק מספרים מ-1 עד 10. אז איך כופלים 23 ב-41? מתייחסים ל-23 כאל 2.3, ול-41 כאל 4.1, וקוראים 9.43. הסרגל נתן את הספרות, 943. כדי לדעת איפה הנקודה, מעריכים בראש: 23×41 הוא בערך 20×40, כלומר 800. לכן התשובה היא 943 ולא 94.3 או 9,430.

![איור 9.12: הסרגל נותן את הספרות, וההערכה בראש קובעת את מקום הנקודה.](img/09-decimal.svg)

זו מיומנות שחשובה גם בלי סרגל: לפני כל חישוב, להעריך בערך מה צריך לצאת. מי שעושה את זה תופס טעויות של פי 10 מיד.

### כמה מדויק הסרגל

בסקאלה של 250 מ"מ, הקטע מ-1 עד 2 ארוך 75 מ"מ. לכן 0.01 בתחילת הסקאלה הוא כמעט מילימטר, ואפשר לקרוא בה 3 ספרות. בסוף הסקאלה, בין 9 ל-10, אותו 0.01 תופס כעשירית מילימטר, ושם קוראים בערך שתיים וחצי ספרות. מהנדסים שעבדו עם סרגל ידעו בדיוק כמה ספרות יש להם.

![איור 9.13: המחשבון מציג את כל הספרות, תמיד. בסרגל קוראים כ-3 ספרות, ומי שקורא יודע את זה.](img/09-precision.svg)

<div class="try" markdown="1">
1. בלי מחשבון: כמה זה בערך 48 כפול 52? (בערך 50×50=2,500. התשובה המדויקת 2,496.)
2. ומה בערך 0.3 כפול 700? (בערך 0.3×700=210.)
3. אתגר: על סקאלה באורך 250 מ"מ, באיזה מרחק עומד 3? (<bdi dir="ltr">250 × log 3 ≈ 250 × 0.477 ≈ 119</bdi> מ"מ. אפשר לבדוק באיור 9.10.)
</div>

<div class="sum" markdown="1">
- <bdi dir="ltr">log(a × b) = log a + log b</bdi>: זה כל הסוד של הסרגל.
- בסקאלה לוגריתמית, מרחק המספר מההתחלה הוא הלוגריתם שלו כפול האורך.
- הסרגל נותן ספרות, ההערכה בראש נותנת את מקום הנקודה.
- סרגל של 250 מ"מ נותן כ-3 ספרות.
</div>

## ההיסטוריה

![איור 9.14: מנאפייר ועד המחשבון. 360 שנה של כפל בעזרת חיבור.](img/09-timeline.svg)

- **1614: נאפייר.** ג'ון נאפייר הסקוטי פרסם את הלוגריתמים בספר *Mirifici logarithmorum canonis descriptio*. בהקדמה כתב שאין דבר מטריד יותר בעבודה המתמטית מכפל, חילוק והוצאת שורשים של מספרים גדולים, שגוזלים זמן רב ומלאים בטעויות חמקמקות.[^napier]
- **1615 עד 1617: בריגס.** הנרי בריגס, הפרופסור הראשון לגאומטריה בקולג' גרשם בלונדון, נסע לאדינבורו ובילה עם נאפייר חודש. השניים סיכמו שהטבלאות החדשות יהיו בבסיס 10, ו-log 1 יהיה 0.[^napier] ב-1617 פרסם בריגס את הטבלאות הראשונות שלו, וב-1624 ספר גדול של טבלאות, *Arithmetica Logarithmica*.[^briggs]
- **1616 עד 1628: קפלר.** יוהאנס קפלר, האסטרונום, שמח מאוד כשנתקל בלוגריתמים ב-1616, וחישב בעצמו טבלאות שהתפרסמו ב-1628 עם הטבלאות האסטרונומיות הגדולות שלו.[^kepler]
- **1620: גנטר.** אדמונד גנטר סימן סקאלה לוגריתמית על סרגל ישר, וכפל בעזרת מחוגה.[^oughtred-soc] את התיאור שלה פרסם ב-1623.[^gunter]
- **בערך 1622 עד 1632: אוטרד.** ויליאם אוטרד החליף את המחוגה בשתי סקאלות שמחליקות זו לאורך זו.[^lindahall] את התיאור של הסרגל העגול שלו פרסם ב-1632.[^oughtred-mt] סרגל ממשי נבנה בשבילו ב-1638 על ידי בונה המכשירים אליאס אלן.[^lindahall]
- **1798: לפלס.** המתמטיקאי פייר־סימון לפלס כתב שהלוגריתמים, שמקצרים לכמה ימים עבודה של חודשים רבים, מכפילים, אם אפשר לומר כך, את חייהם של האסטרונומים, וחוסכים מהם את הטעויות שבחישובים ארוכים.[^laplace]
- **1970: אפולו 13.** הצוות החזיק סרגל Pickett N600-ES, שנמצא היום בסמיתסוניאן.[^apollo13]
- **1972 עד 1976: הסוף.** ה-HP-35 מופיע ב-1972, והסרגל מתיישן בתוך שנה.[^hp35] ב-1976 Keuffel & Esser מייצרת את הסרגל האחרון שלה.[^ke]

## היבטים אתיים

### מי המציא?

ויליאם אוטרד לא היה היחיד. ריצ'רד דלמיין, אחד מתלמידיו וממשיכי דרכו, פרסם ב-1630 תיאור של סרגל חישוב עגול, לפני אוטרד. ייתכן ששניהם המציאו אותו כל אחד לבד. התפתח ויכוח חריף מאוד, שהעיב על השנים האחרונות בחייו של אוטרד.[^oughtred-mt]

**שאלה לכיתה:** מי צריך לקבל קרדיט על רעיון: מי שחשב עליו ראשון, מי שפרסם ראשון, או מי שבנה אותו? ומה קורה אצלכם כשמישהו מציג רעיון שלכם כאילו הוא שלו?

### דיוק מדומה

מחשבון מציג את כל הספרות שהוא יכול, גם כשהמספרים שהכנסנו אליו נמדדו בסרגל של בית ספר. מהנדס עם סרגל חישוב ידע שיש לו כ-3 ספרות, וחשב בהתאם. מי שמעתיק מהמחשבון עשר ספרות נראה מדויק, אבל לא באמת יודע יותר.

**שאלה לכיתה:** אם מדדתם את אורך השולחן בסרגל ויצא 1.2 מטר, ואז חילקתם ל-7 במחשבון, כמה ספרות כדאי לכתוב בתשובה? למה?

### האם צריך להבין איך המכשיר עובד?

הוויכוח בין אוטרד לדלמיין לא היה רק על קרדיט. בבסיסו עמדה שאלה: האם צריך להבין איך מכשיר עובד לפני שמשתמשים בו? דלמיין טען שמותר ללמד להשתמש במכשירים בלי להסביר למה הם עובדים, ושכך אפשר להנגיש מתמטיקה גם בלי ללמד את כל התיאוריה.[^oughtred-mt] במילים של היום: האם מותר להשתמש במכשיר כ"קופסה שחורה" (black box)?

השאלה רק החריפה מאז. כשהמחשבון החליף את הסרגל, החישוב נעשה מהיר ומדויק יותר. אבל מי שעבד עם סרגל היה חייב להעריך בראש את סדר הגודל של כל תשובה, ולכן הרגיש מיד כשמשהו לא הגיוני. והחדר הזה בנוי לפי הצד השני של הוויכוח: קודם מבינים למה הסרגל כופל, ורק אחר כך משתמשים בו.

**שאלה לכיתה:** מי צודק? האם צריך להבין איך עובדים מחשבון, טלפון או בינה מלאכותית כדי להשתמש בהם באחריות? ומה אפשר לתפוס בעזרת הערכה בראש, שמכשיר לא יתפוס?

## לדיון בכיתה

1. למה הסרגל יכול לכפול, אם כל מה שהוא עושה זה להזיז רצועה?
2. למה הקטע מ-1 עד 2 בסרגל ארוך כל כך, והקטע מ-9 עד 10 קצר כל כך?
3. איך יודעים אם התשובה היא 943 או 94.3?
4. מה ההבדל בין גדילה של "עוד 2 כל שנה" לבין "פי 2 כל שנה"? תנו דוגמה מהחיים.
5. אסטרונאוטים לקחו לחלל סרגל חישוב, למרות שהיו להם מחשבים. למה, לדעתכם?
6. האם צריך להבין איך מכשיר עובד כדי להשתמש בו? (הוויכוח של אוטרד ודלמיין, אז והיום.)

## לקריאה נוספת

- מוזיאון וויפל לתולדות המדע, אוניברסיטת קיימברידג', "Slide Rules": הסבר קצר עם תמונות של סרגלים מהאוסף.[^whipple]
- ספריית לינדה הול, "Scientist of the Day: William Oughtred": סיפור ההמצאה, עם תמונות.[^lindahall]
- מוזיאון האוויר והחלל של הסמיתסוניאן: הדף של הסרגל של אפולו 13, עם תמונות.[^apollo13]
- MacTutor, אוניברסיטת סנט אנדרוז: הביוגרפיות של נאפייר, בריגס ואוטרד, למי שרוצה את הסיפור המלא.[^napier]

## למתקדמים: העולם לוגריתמי, ואנחנו חושבים לינארית {: .adv }

החלק הזה הוא למי שרוצה לראות איפה הלוגריתמים מסתתרים בעולם האמיתי. הטענה שלו פשוטה: הרבה מהעולם משתנה בכפל, אבל אנחנו לומדים לחשוב בחיבור. הסרגל שהתלמידים גזרו מראה את זה בעיניים.

### העמודים השחוקים

ב-1881 פרסם האסטרונום סיימון ניוקומב הערה קצרה. מי שמשתמש הרבה בטבלאות לוגריתמים, כתב, רואה כמה מהר העמודים הראשונים נשחקים לעומת האחרונים. הספרה הראשונה של מספרים היא 1 יותר מכל ספרה אחרת, והשכיחות יורדת עד 9.[^newcomb] האסטרונומים חיפשו בטבלה יותר מספרים שמתחילים ב-1 מאשר מספרים שמתחילים ב-9.

![איור 9.15: עמודי טבלת הלוגריתמים, לפי הספרה הראשונה. העמודים של 1 נשחקו הכי הרבה.](img/09-newcomb.svg)

### חוק בנפורד

ב-1938 גילה את אותו דבר מחדש הפיזיקאי פרנק בנפורד, ובדק אותו ב-20,229 מספרים מ-20 טבלאות שונות: שטחים של נהרות, משקלים אטומיים, שיעורי תמותה, סטטיסטיקות בייסבול ומספרים מכתבות בעיתון.[^leemis] החוק, שנקרא על שמו **חוק בנפורד** (Benford's law), אומר שהסיכוי שמספר יתחיל בספרה d הוא <bdi dir="ltr">log(1 + 1/d)</bdi>. כ-30.1% מתחילים ב-1, ורק כ-4.6% ב-9, במקום 11.1% לכל ספרה.[^mwbenford] (הוגן להוסיף: יש עדויות שבנפורד עיגל חלק מהנתונים לטובתו, אבל גם הנתונים שלא נגע בהם מתאימים לחוק היטב.[^hill])

![איור 9.16: למעלה, השכיחות של כל ספרה ראשונה. למטה, אותם יחסים בדיוק על הסקאלה של הסרגל.](img/09-benford.svg)

ופה הסרגל נכנס: 30.1% הוא בדיוק האורך של הקטע מ-1 עד 2 בסקאלה (איור 9.11), ו-4.6% הוא הקטע מ-9 עד 10. למה? כשנתונים משתרעים על כמה סדרי גודל, ואין להם יחידה מועדפת, הלוגריתמים שלהם מתפזרים באופן שווה. החוק לא אמור להשתנות אם מודדים במטרים או ברגליים, וחוק שלא תלוי ביחידות חייב להיות החוק הזה.[^hill] במילים של הסרגל: מספר אקראי מהעולם "נוחת" על הסקאלה הלוגריתמית במקום אקראי, וקטע 1 עד 2 פשוט הכי ארוך.

### והכוכבים?

ב-2014 בדקו שני חוקרים את המרחקים מכדור הארץ של 115,256 כוכבים, ומצאו שהם מתאימים לחוק בנפורד היטב מאוד. הם עצמם הזהירו שייתכן שהסיבה היא האופן שבו נבחרו הכוכבים לקטלוג.[^alex] ב-2020 בדקו חוקרים מסוכנות החלל האירופית מדידות של 1.3 מיליארד כוכבים מהלוויין Gaia. המדידות אכן מצייתות לחוק, אבל לפי הניתוח שלהם רק בגלל שגיאות המדידה, והמרחקים האמיתיים לא צפויים לציית לו.[^gaia]

זו דוגמה טובה לכיתה: דפוס יפה בנתונים הוא רק ההתחלה. השאלה האמיתית היא מאיפה הוא בא, מהעולם או מהדרך שבה מדדנו אותו.

### תופסים זייפנים

מומחה ראיית החשבון מארק ניגריני הראה שאפשר להשתמש בחוק כדי לחפש זיופים, כי בני אדם שממציאים מספרים לא בוחרים באקראי, ולכן מספרים מומצאים כמעט לא מצייתים לחוק בנפורד.[^nigrini] במאמר שלו הוא מתאר מקרה מאריזונה, שבו מנהל במשרד הגזבר של המדינה הורשע בניסיון להונות אותה בכמעט 2 מיליון דולר.[^nigrini] חשוב להוסיף שהשיטה מייצרת גם אזעקות שווא, ולכן היא סימן לבדוק, לא הוכחה.[^leemis]

### המכשירים יודעים שהעולם לוגריתמי

מהנדסים ומדענים מודדים הרבה דברים בסקאלות לוגריתמיות, בדיוק מאותה סיבה: הם משתנים בכפל, על פני הרבה סדרי גודל.

![איור 9.17: שלוש סקאלות לוגריתמיות. בכל אחת, מדרגה אחת היא כפל, לא תוספת.](img/09-scales.svg)

- **דציבל** (decibel): עוד 10 דציבל הם פי 10 בהספק של הקול. עלייה של 10 דציבל נשמעת בערך כפי 2 בעוצמה.[^unsw]
- **רעידות אדמה:** הסקאלה בבסיס 10. כל מדרגה היא פי 10 בתנודת הקרקע, ובערך פי 32 באנרגיה.[^mtu]
- **בהירות כוכבים** (magnitude): נורמן פוגסון קבע ב-1856 שכל מדרגה היא פי 2.512 באור, כך ש-5 מדרגות הן בדיוק פי 100.[^pogson]

### ואנחנו?

גם החושים שלנו עובדים כך. גוסטב פכנר ניסח ב-1860 שעוצמת התחושה פרופורציונית ללוגריתם של עוצמת הגירוי.[^fechner] ומה עם מספרים? כשמבקשים מילדים לסמן מספרים על קו מ-0 עד 1,000, רוב ילדי כיתה ב׳ מסדרים אותם בצורה לוגריתמית: המספרים הקטנים מקבלים הרבה מקום, והגדולים נדחסים בסוף. רוב ילדי כיתה ו׳ כבר מסדרים אותם בקווים ישרים, לינארית.[^siegler]

![איור 9.18: אותם מספרים על שני צירים. למעלה, כמו שמסדרים אחרי שנים בבית הספר. למטה, כמו שילדים צעירים מסדרים.](img/09-numberline.svg)

מחקר מ-2008 בדק את בני המונדורוקו, עם ילידי באמזונס, וגילה שבכל גיל הם ממפים מספרים על סקאלה לוגריתמית. מסקנת החוקרים: נראה שציר מספרים לינארי הוא המצאה תרבותית, שלא מתפתחת בלי חינוך פורמלי.[^dehaene] במילים אחרות: ייתכן שהאינטואיציה הטבעית שלנו לוגריתמית, כמו הסרגל, ובית הספר מלמד אותנו ליישר אותה.

<div class="try" markdown="1">
**למתקדמים: לבדוק את חוק בנפורד בכיתה.** כל תלמיד מביא 20 מספרים אמיתיים שמשתרעים על כמה סדרי גודל: אוכלוסיות של ערים, אורכים של נהרות, מחירים של דברים בבית, מספרי עמודים של ספרים. סופרים יחד כמה מהם מתחילים בכל ספרה, ומשווים לאיור 9.16. אחר כך מניחים את הסרגל שהכיתה גזרה, ומודדים: איזה חלק מהסקאלה תופס הקטע מ-1 עד 2? ולבסוף, מבקשים מכל תלמיד להמציא 20 מספרים "אקראיים" מהראש, ובודקים אם הם מצייתים לחוק.
</div>

<div class="sum" markdown="1">
- בהרבה נתונים מהעולם, כ-30% מהמספרים מתחילים ב-1 (חוק בנפורד). זה בדיוק האורך של הקטע 1 עד 2 בסרגל.
- דפוס בנתונים יכול לבוא מהעולם, או מהדרך שבה מדדנו. הכוכבים הם דוגמה.
- דציבלים, רעידות אדמה ובהירות כוכבים נמדדים בסקאלות לוגריתמיות.
- ילדים צעירים מסדרים מספרים לוגריתמית, ובית הספר מלמד אותם לסדר לינארית.
</div>

## תפעול החדר {: .ops }

החלק הזה ייכתב אחרי שהחדר ייבנה (שלב 4 בתוכנית): הדפסה והכנה, מהלך השיעור, חמשת השלבים עם אישור, הסבר לכיתה ורמזים, מפתח תשובות, וטבלת תקלות.

[^apollo13]: Smithsonian National Air and Space Museum, "Slide Rule, 5-inch, Pickett N600-ES, Apollo 13": "NASA chose a 5-inch, metal rule, model "N600-ES," manufactured by the Pickett Company"; "It was a model that was popular among engineers, scientists and students at the time"; "This rule was used by the crew of Apollo 13, in April 1970."; "an on-board computer and large computers on Earth performed the critical guidance and navigation calculations"; "crews carried a slide rule for more routine calculations." https://airandspace.si.edu/collection-objects/slide-rule-5-inch-pickett-n600-es-apollo-13/nasm_A19840160000
[^chess]: MathWorld, "Wheat and Chessboard Problem": "Let one grain of wheat be placed on the first square of a chessboard, two on the second, four on the third, eight on the fourth"; הסכום 2⁶⁴−1 = 18,446,744,073,709,551,615. https://mathworld.wolfram.com/WheatandChessboardProblem.html
[^moore]: G. E. Moore, "Cramming More Components onto Integrated Circuits", *Electronics* (1965), הדפסה מחודשת ב-Proceedings of the IEEE (1998): "The complexity for minimum component costs has increased at a rate of roughly a factor of two per year". https://www.cs.utexas.edu/~fussell/courses/cs352h/papers/moore.pdf
[^chm]: Computer History Museum, "1965: Moore's Law Predicts the Future of Integrated Circuits": ב-1975 עדכן מור ל-"a doubling every two years, rather than every year". https://www.computerhistory.org/siliconengine/moores-law-predicts-the-future-of-integrated-circuits/
[^napier]: MacTutor History of Mathematics, אוניברסיטת סנט אנדרוז, "John Napier": "Napier's discussion of logarithms appears in Mirifici logarithmorum canonis descriptio in 1614"; מתוך ההקדמה: "there is nothing ... so troublesome to mathematical practice, nor that doth more molest and hinder calculators, than the multiplications, divisions, square and cubical extractions of great numbers, which besides the tedious expense of time are for the most part subject to many slippery errors"; "Napier suggested to Briggs the new tables should be constructed with base 10 and with log 1 = 0". https://mathshistory.st-andrews.ac.uk/Biographies/Napier/
[^briggs]: MacTutor, "Henry Briggs": "In 1596 Briggs became the first professor of geometry at Gresham College, London"; "He spent a month with Napier on his first visit of 1615"; "Logarithmorum Chilias Prima was published in London in 1617"; Arithmetica Logarithmica, 1624. https://mathshistory.st-andrews.ac.uk/Biographies/Briggs/
[^kepler]: MacTutor, "Johannes Kepler": "Kepler was accordingly delighted when in 1616 he came across Napier's work on logarithms"; "tables of eight-figure logarithms, which were published with the Rudolphine Tables (Ulm, 1628)". https://mathshistory.st-andrews.ac.uk/Biographies/Kepler/
[^oughtred-soc]: The Oughtred Society, "Slide Rule History": "In 1620 Edmund Gunter of London makes a straight logarithmic scale and performs multiplication and division on it with the use of a set of dividers"; השימוש בסרגל ל-"virtually all the major structures built on this earth"; "Golden Gate Bridge and the thrust profile of the Redstone Rocket". https://www.oughtred.org/history.shtml
[^gunter]: MacTutor, "Edmund Gunter": מכשיר שכופל עם "a single scale and a pair of dividers"; "Gunter published his description in 1623". https://mathshistory.st-andrews.ac.uk/Biographies/Gunter/
[^lindahall]: Linda Hall Library, "Scientist of the Day: William Oughtred": "What Oughtred did, perhaps by 1622, was to make two logarithmic scales, and slide them along each other"; "An actual slide rule was fabricated in 1638, by instrument maker Elias Allen, at the request of Oughtred". https://www.lindahall.org/about/news/scientist-of-the-day/william-oughtred/
[^oughtred-mt]: MacTutor, "William Oughtred": "His description was published in Circles of Proportion in 1632"; "Delamain certainly published a description of a circular slide rule before Oughtred. His Grammelogia ... was published in 1630. It may well be that both invented this instrument independently"; "a very heated argument ensued and to some extent this formed a cloud over the later years of Oughtred's life"; "The argument came down to whether one needed to understand how an instrument worked before one could make use of it"; "Delamain proposed that it was acceptable to teach the use of instruments without explaining why the instruments worked the way they did"; בין תלמידיו ומקורביו של אוטרד מוזכר גם Richard Delamain. https://mathshistory.st-andrews.ac.uk/Biographies/Oughtred/
[^ingersoll]: Ingersoll Physics Museum, University of Wisconsin-Madison, "Slide Ruler": "The lengths on our scale correspond to logarithms of each number"; "the logarithm of two numbers multiplied together is equal to adding up the logarithm of each number individually". https://physics.wisc.edu/ingersollmuseum/exhibits/mechanics/slideruler/
[^whipple]: Whipple Museum of the History of Science, University of Cambridge, "Slide Rules": "the conversion of multiplication and division into addition and subtraction". https://www.whipplemuseum.cam.ac.uk/explore-whipple-collections/calculating-devices/slide-rules
[^hp35]: IEEE Milestone, "Development of the HP-35, the First Handheld Scientific Calculator, 1972": HP announced the HP-35 as "a fast, extremely accurate electronic slide rule"; "The ubiquitous slide-rule was obsolete within a year". https://www.ethw.org/Milestones:Development_of_the_HP-35,_the_First_Handheld_Scientific_Calculator,_1972
[^ke]: The Centre for Computing History, "K&E manufacture their last slide rule": "On 11th July 1976, K&E stopped production of slide rules"; "The last one off the production line was presented to the Smithsonian Institution". https://www.computinghistory.org.uk/det/6156/K&E%20manufacture%20their%20last%20slide%20rule
[^hpj]: D. S. Cochran, "Algorithms and Accuracy in the HP-35", *Hewlett-Packard Journal* (יוני 1972), עמ' 10: "an iterative pseudo-division and pseudo-multiplication method first described in 1624 by Henry Briggs in 'Arithmetica Logarithmica'". https://worldradiohistory.com/Archive-Company-Publications/HP-Journal/70s/HPJ-1972-06.pdf
[^laplace]: P.-S. Laplace, *Exposition du système du monde* (1798), ספר חמישי: "qui en réduisant à quelques jours, le travail de plusieurs mois, double, si l'on peut ainsi dire, la vie des astronomes, et leur épargne les erreurs et les dégoûts inséparables des longs calculs". https://fr.wikisource.org/wiki/Exposition_du_syst%C3%A8me_du_monde_(1798)/Livre_cinqui%C3%A8me
[^newcomb]: S. Newcomb, "Note on the Frequency of Use of the Different Digits in Natural Numbers", *American Journal of Mathematics* 4(1) (1881), עמ' 39-40: "noticing how much faster the first pages wear out than the last ones. The first significant figure is oftener 1 than any other digit, and the frequency diminishes up to 9." https://pdodds.w3.uvm.edu/research/papers/others/1881/newcomb1881a.pdf
[^leemis]: L. M. Leemis, B. W. Schmeiser, D. L. Evans, "Survival Distributions Satisfying Benford's Law", *The American Statistician* (2000): "his 20,229 total observations, including datasets as diverse as the areas of rivers, American League baseball statistics, atomic weights of elements, death rates, and numbers appearing in Reader's Digest"; ואזהרה מפני "an unacceptably high rate of false positives" בחיפוש הונאות. https://www.math.wm.edu/~leemis/2000amstat.pdf
[^mwbenford]: MathWorld, "Benford's Law": "the leading digit 1 has probability about 30.1%, rather than the 11.1% that would result if all nine possible digits were equally likely". https://mathworld.wolfram.com/BenfordsLaw.html
[^hill]: T. P. Hill, "A Statistical Derivation of the Significant-Digit Law", *Statistical Science* (1995): "Diaconis and Freedman ... offer convincing evidence that Benford manipulated round-off errors to obtain a better fit"; "any universal law should be independent of units (e.g., metric or English)". https://ocw.mit.edu/courses/hst-508-quantitative-genomics-fall-2005/2336fc0608052c67fa90a24ddac62f6f_hill_stat_der_96.pdf
[^alex]: T. Alexopoulos, S. Leontsinis, "Benford's Law in Astronomy", *Journal of Astrophysics and Astronomy* 35 (2014): "the star distances agree very well with the first, second and third significant digit". https://arxiv.org/abs/1401.5794
[^gaia]: J. de Jong, J. de Bruijne, J. De Ridder, "Benford's law in the Gaia universe", *Astronomy & Astrophysics* 642 (2020): "Gaia DR2 parallaxes only follow Benford's Law as a result of observational errors". https://arxiv.org/abs/2008.12271
[^nigrini]: M. J. Nigrini, "I've Got Your Number", *Journal of Accountancy* (מאי 1999): "Because human choices are not random, invented numbers are unlikely to follow Benford's law"; פרשת State of Arizona v. Wayne James Nelson. https://www.journalofaccountancy.com/issues/1999/may/nigrini/
[^unsw]: UNSW Physics, "What is a decibel?": "If the second had 10 times the power of the first, the difference in dB would be 10 log 10 = 10 dB"; "a 10 dB increase in sound level corresponds approximately to a perceived doubling of loudness". https://animations.physics.unsw.edu.au/jw/dB.htm
[^mtu]: Michigan Technological University, "How are Earthquakes Measured?": "Magnitudes are based on a logarithmic scale (base 10)"; "about 32 times as much energy would be released". https://www.mtu.edu/geo/community/seismology/learn/earthquake-measure/
[^pogson]: N. Pogson, *Monthly Notices of the Royal Astronomical Society* 17 (1856): "the assumed ratio of the light of 2.512"; MathWorld, "Pogson's Ratio": "setting the brightness ratio between first and sixth magnitude at 100". https://articles.adsabs.harvard.edu/pdf/1856MNRAS..17...12P ; https://mathworld.wolfram.com/PogsonsRatio.html
[^fechner]: G. T. Fechner, *Elements of Psychophysics* (1860), Classics in the History of Psychology, York University: התחושה "is proportional to the logarithm of the fundamental stimulus value". https://psychclassics.yorku.ca/Fechner/
[^siegler]: J. L. Booth, R. S. Siegler, "Developmental and Individual Differences in Pure Numerical Estimation", *Developmental Psychology* (2006), על Siegler & Opfer (2003): "the large majority of second graders generated logarithmic distributions of estimates, the large majority of sixth graders produced linear distributions". https://www.cs.cmu.edu/~jlbooth/booth-sieg06.pdf
[^dehaene]: S. Dehaene, V. Izard, E. Spelke, P. Pica, "Log or Linear? Distinct Intuitions of the Number Scale in Western and Amazonian Indigene Cultures", *Science* 320 (2008): "The concept of a linear number line appears to be a cultural invention that fails to develop in the absence of formal education." https://pmc.ncbi.nlm.nih.gov/articles/PMC2610411
