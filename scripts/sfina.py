"""Generate room 2. Card dimensions and SVG coordinates are in millimetres."""
from itertools import product
from pathlib import Path
import math
import shutil
import sys
import subprocess
import io
import re
import fitz
import qrcode
import zxingcpp
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ROOM = ROOT / 'rooms/sfina'
URL = 'https://avisalmon.github.io/escape-rooms/rooms/sfina/animation.html?step='
BLUE, PINK, YELLOW, INK = '#0078bf', '#ff48b0', '#ffe800', '#111'
SKY, CREAM = '#cfe8ff', '#fff6a8'
OPS = {'AND':lambda a,b:a & b, 'OR':lambda a,b:a | b,
       'NOT':lambda a,b:1-a, 'XOR':lambda a,b:a ^ b}
PAIRS = list(product(range(2),repeat=2))
TRIPLES = list(product(range(2),repeat=3))
TESTS = [(2,1),(3,3),(1,3),(3,2)]
NAMES = ['תאורת החירום','משאבת המים','מי מחזיק בהגה?','המחשב הראשון','התנעת המנועים']


def half(a,b):
    return OPS['XOR'](a,b), OPS['AND'](a,b)


def add(a,b):
    c = 0
    trace = []
    for i in range(2):
        x,y = (a>>i)&1, (b>>i)&1
        u,p = half(x,y)
        s,q = half(u,c)
        carry = OPS['OR'](p,q)
        trace.append((x,y,c,u,p,q,s,carry))
        c = carry
    bits = f'{c}{trace[1][-2]}{trace[0][-2]}'
    return trace,bits,int(bits,2)


def svg(w,h,body,label=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" direction="ltr" role="img" aria-label="{label}" font-family="Arial,sans-serif">{body}</svg>'


def txt(x,y,label,size=4,color=INK):
    direction = 'rtl' if re.search('[א-ת]',str(label)) else 'ltr'
    return f'<text x="{x}" y="{y}" text-anchor="middle" direction="{direction}" font-weight="bold" font-size="{size}" fill="{color}">{label}</text>'


def rect(x,y,w,h,fill='none',stroke=INK,width=.4,dash=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>'


def line(x,y,u,v,col=INK,width=.65):
    return f'<path d="M{x} {y}L{u} {v}" stroke="{col}" stroke-width="{width}" fill="none"/>'


def at(x,y,body):
    return f'<g transform="translate({x} {y})">{body}</g>'


def cut(w,h,fill='white'):
    return rect(0,0,w,h,fill,'#444',.35,'2 1')


def gate(name):
    op=name.split()[0]
    s=cut(90,90)+rect(20,20,50,50,'#f4f4f4','#888',.3,'1 1')
    s+=txt(12,9,name,4.6)+txt(78,9,'בסיס',3.6)
    for a,b in PAIRS:
        x,y=37+16*a,37+16*b
        s+=rect(x-8,y-8,16,16,'white')+txt(x,y+3,OPS[op](a,b),9)
    for i in range(2):
        end=72+16*i
        s+=line(end,23,end,67,BLUE,.65)+txt(end-2,21,i,5,BLUE)
        s+=line(23,end,67,end,PINK,.65)+txt(20,end+1,i,5)
    return s+txt(80,77,'A ↔',4,BLUE)+txt(10,82,'B ↕',4)


def mask(axis,open_slot=False):
    a=axis=='A'
    w,h=(70,34) if a else (34,70)
    x,y=(29,3) if a else (3,29)
    sw,sh=(12,28) if a else (28,12)
    if open_slot:
        # Even-odd cutout, identical to the slot cut from the printed piece.
        s=f'<path fill="{SKY if a else "#ffe3f2"}" fill-rule="evenodd" stroke="#111" stroke-width=".4" d="M0 0h{w}v{h}H0Z M{x} {y}h{sw}v{sh}H{x}Z"/>'
    else:
        s=cut(w,h,SKY if a else '#ffe3f2')+rect(x,y,sw,sh,'white')
        s+=line(x,y,x+sw,y+sh,'#777',.35)+line(x,y+sh,x+sw,y,'#777',.35)
    for k in (6,64):
        s+=txt(k if a else 17,19 if a else k+2,axis,5)
    return s


def frame(open_slot=False):
    if open_slot:
        s=f'<path fill="{YELLOW}" fill-rule="evenodd" stroke="#111" stroke-width=".4" d="M0 0h50v50H0Z M6 6h38v38H6Z"/>'
    else:
        s=cut(50,50,YELLOW)+rect(6,6,38,38,'white')+line(6,6,44,44)+line(44,6,6,44)
    for x,y in product([0,44],repeat=2):
        s+=rect(x,y,6,6,INK)
    return s


def assembled(op,a,b,layer=3):
    s=gate(op)
    if layer>=1:s+=at(2+16*a,28,mask('A',True))
    if layer>=2:s+=at(28,2+16*b,mask('B',True))
    if layer>=3:s+=at(20,20,frame(True))
    return s


def circuit(parallel,a=None,b=None):
    s=rect(1,1,118,65,'#fff')+txt(60,9,'במקביל' if parallel else 'בטור',5)
    s+=line(11,21,11,45)+line(11,54,11,59)+line(11,59,107,59)+line(107,59,107,47)
    s+=line(4,45,18,45,INK,1.3)+line(7,54,15,54,INK,1.3)+txt(23,52,'סוללה',3.6)
    lit=(a or b) if parallel else (a and b)
    s+=f'<circle cx="107" cy="41" r="6" stroke="#111" stroke-width=".8" fill="{YELLOW if lit else "white"}"/>'
    s+=line(103,37,111,45)+line(103,45,111,37)+line(107,35,107,21)
    s+=line(11,21,107,21)
    if parallel:s+=line(33,21,33,42)+line(33,42,88,42)+line(88,42,88,21)
    for x,y,k,v in [(60 if parallel else 40,21,'A',a),(60 if parallel else 80,42 if parallel else 21,'B',b)]:
        s+=rect(x-12,y-7,24,14,'#f4f4f4','#888',.35,'1 1')+txt(x-16,y-3,k)
        if v is not None:s+=at(x-12,y-7,switch(v))
    return s


def switch(on):
    s=rect(0,0,24,14,CREAM if on else SKY)+txt(12,12.5,on,4)
    return s+line(0,7,5,7)+line(19,7,24,7)+line(5,7,19,7 if on else 1.5,INK,1.2)


def flow(labels):
    n=len(labels)
    w=180/n
    s=''
    for i,label in enumerate(labels):
        x=w*i
        s+=rect(x+1,2,w-9,15,[SKY,CREAM,'#ffe3f2'][i%3])+txt(x+w/2-3,11.5,label,4.2)
        if i<n-1:s+=txt(x+w-4,11,'→',6)
    return svg(180,19,s,'מסלול האות משמאל לימין')


def bristol():
    # The upper row on sheet 2 holds three independent 90 mm cards.
    one=at(8,3,circuit(False))+at(143,3,circuit(True))
    for j in range(4):
        one+=at(12+35*j,80,switch(0)+at(0,14,switch(1)))
        one+=at(12+35*j,80,line(0,14,24,14,PINK,1))
    one+=txt(78,117,'מתגים · קפלו על הפס הוורוד, הדפסה בחוץ')
    for j in range(2):
        one+=at(170+40*j,80,rect(0,0,28,14,'#ddd')+txt(14,9,'כבוי 0')+rect(0,14,28,14,YELLOW)+txt(14,23,'דולק 1')+line(0,14,28,14,PINK,1))
    one+=txt(205,117,'סמני נורות · קפלו והפכו')
    one+=line(13,144,113,144,BLUE,1)+line(13,141,13,147)+line(113,141,113,147)+txt(63,155,'בדיקת הדפסה · 100 מ״מ')
    one+=rect(143,130,120,28,CREAM)+txt(203,141,'עמדת החשמלאי',5)+txt(203,152,'גזרו את המתגים והנורות בלבד')
    pages=[('תאורת החירום · מעטפה 1',one)]
    for num,names in [(2,['AND 1','OR','NOT']),(3,['AND 2']),(4,['XOR 1','XOR 2'])]:
        s=''
        for i,name in enumerate(names):
            x=i*92+1
            s+=at(x,1,gate(name))
            s+=at(x,95,mask('A'))+at(x,131,'<g transform="translate(70 0) rotate(90)">'+mask('B')+'</g>')
        if num==3:
            for i in range(6):
                s+=at(100+58*(i%3),2+55*(i//3),frame())
            s+=txt(183,118,'מסגרות לכל השערים · שמרו שתיים למעטפה 4')
            for j in range(6):
                s+=at(100+j*29,127,rect(0,0,23,16,SKY)+txt(11.5,11,'0',8)+rect(0,16,23,16,CREAM)+txt(11.5,27,'1',8)+line(0,16,23,16,PINK,1))
        if num==4:
            for j in range(6):
                s+=at(190,3+j*17,cut(80,13,SKY)+txt(40,9,'──────────→',6))
            s+=txt(230,116,'רצועות חיבור',5)+txt(230,126,'הניחו בין השערים')
            s+=txt(230,135,'בכיוון העברת הפלט')
        if num==2:
            s+=txt(265,108,'A',6)+txt(265,118,'אופקית',3.5)+txt(265,141,'B',6)+txt(265,151,'אנכית',3.5)
        pages.append((['','', 'שערים · מעטפה 2','שער, מסגרות וסמני ביטים · מעטפה 2','שערי ההיגוי ורצועות · מעטפה 4'][num],s))
    return ''.join(f'<section><h2>בריסטול {i} · {name}</h2><p>{"קווי גזירה סביב החלקים. הוציאו רק מלבנים עם אלכסונים בלשוניות ובמסגרות. את הפינות השחורות שומרים להדבקה." if i>1 else "הניחו את המתגים על המקומות המסומנים. נורה דולקת אם יש מסלול סגור דרך הסוללה."}</p>{svg(276,166,s,name)}</section>' for i,(name,s) in enumerate(pages,1))


def table(head,rows,out=0,cls=''):
    cells=''.join(f'<th>{v}</th>' for v in head.split('|'))
    body=''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'<td></td>'*out+'</tr>' for row in rows)
    return f'<table class="{cls}" dir="ltr"><thead><tr>{cells}</tr></thead><tbody>{body}</tbody></table>'


def panel(body):
    return '<div class="panel">'+body+'</div>'


def students():
    pages=[]
    def add(step,title,content,hint,end):
        footer=f'<div class="hint"><b>רמז</b> · {hint}</div><div class="gate"><a href="{URL}{step}"><img src="qr-{step}.png" alt="סרטון מעטפה {step}"></a><div><b>אחרי ניסיון עצמאי אפשר לסרוק להדגמה שקטה</b><br>{end}</div></div>' if step else ''
        number=len(pages)+1
        tag=f'מעטפה {step} מתוך 5' if step else ('פתיחה' if number==1 else 'אצל המורה · למסירה אחרי הניצחון')
        pages.append(f'<section><header><b>{tag}</b>ספינת המחקר אופק · חדר 02</header><h1>{title}</h1>{content}{footer}<footer>הספינה החשוכה · {tag} <bdi dir="ltr">{number} / 8</bdi></footer></section>')
    add(0,'הספינה החשוכה',f'''
    <div class="ship">{ship()}</div>
    <h2>02:17 בלילה · חדר הבקרה</h2>
    <p>ברק פגע בספינת המחקר אופק. לוח החשמל חשוך, המנועים דממו והזרם סוחף את הספינה לעבר שונית. על הדלת של ארון החירום נשאר פתק מהמהנדסת.</p>
    <blockquote>״אם המחשב כבה, התחילו בנורות. אם תצליחו להחליט מתי להדליק נורה אחת, יש לכם כבר חלק מהמחשב שיחזיר אותנו הביתה.״</blockquote>
    <h2>המשימה שלכם</h2>
    <p>החזירו את האור, הפעילו את המשאבה, החזירו את השליטה בהגה ובנו מחשב מנייר. הצוות הראשון שמוסר למורה את יומן החישוב הנכון ואת ארבע ספרות ההתנעה מנצח.</p>
    <div class="box"><b>כללי הסיפון</b><ol>
    <li>פותחים רק את מעטפה 1. מציגים את התוצר למורה ומתקדמים רק באישור.</li>
    <li>שומרים את כל החלקים. מתחלפים בגזירה, בכיוון השערים, בקריאה וברישום.</li>
    <li>צריך מספריים, סלוטייפ, עיפרון ומחק. הכול מנייר. אין לחבר דבר לחשמל.</li>
    <li>אפשר להיעזר בסרטונים אחרי ניסיון עצמאי. כל ההוראות מופיעות גם בדפים.</li></ol></div>
    <p>שם הצוות ____________________ &nbsp; שעת הזינוק __________</p>''','','')
    add(1,NAMES[0],'''
    <p>כדי למצוא את המשאבה צריך אור. בכל אחד משני המעגלים בבריסטול 1 יש סוללה, נורה ושני מתגים. נורה נדלקת כשאפשר לצאת מקוטב אחד של הסוללה, לעבור דרך הנורה ולחזור לקוטב השני לאורך קו רצוף.</p>
    <p>במתג <b>פתוח (0)</b> יש רווח שעוצר את המסלול. במתג <b>סגור (1)</b> הקו מתחבר. במעגל בטור שני המתגים נמצאים על אותה דרך. במעגל במקביל יש שתי דרכים לבחירה.</p>
    '''+panel(svg(180,51,at(0,0,'<g transform="scale(.75)">'+circuit(False,1,0)+'</g>')+at(90,0,'<g transform="scale(.75)">'+circuit(True,1,0)+'</g>'),'דוגמה של שני המעגלים'))+'''
    <p><b>דוגמה</b> כשמתג A סגור ו־B פתוח, הדרך בטור נקטעת. במקביל אפשר עדיין לעבור בענף של A. זו אחת מארבע השורות שתמלאו.</p>
    <h2>ועכשיו תורכם להחזיר את האור</h2>
    <ol><li>גזרו את ארבעת המתגים ואת שני סמני הנורות מבריסטול 1. השאירו כל זוג מחובר בקו הוורוד. קפלו כך שההדפסה תיראה משני הצדדים.</li>
    <li>הניחו על שני הלוחות את אותם מצבי A ו־B לפי כל שורה בטבלה. הפכו את המתגים כדי לשנות מצב.</li>
    <li>עקבו באצבע אחר המסלול. הפכו את סמן הנורה ליד כל מעגל ורשמו 1 לדולק או 0 לכבוי.</li></ol>'''+table('A|B|בטור|במקביל',PAIRS,2),
    'בצומת אפשר לבחור ענף. המסלול חייב לעבור בנורה ולחזור לסוללה.',
    'הציגו את שתי עמודות התאורה המלאות. באישור המורה פתחו את מעטפה 2.')
    add(2,'בונים את לוח הבקרה',f'''
    <p>האור חזר. הטבלה שבניתם מתארת איך שני מצבי קלט קובעים פלט אחד. לטבלה כזאת קוראים <b>טבלת אמת</b>. במקום לעקוב שוב אחרי כל חוט, נבנה רכיב שמציג את התוצאה בחלון. זהו דגם של <b>שער לוגי</b>.</p>
    <p>כל שער בנוי מבסיס עם ארבע ספרות, לשונית A שבוחרת עמודה, לשונית B שבוחרת שורה ומסגרת שמחזיקה את שתיהן. בכל מצב מכוון רק ספרה אחת נראית דרך שני הפתחים יחד.</p>
    <div class="assembly">{''.join(svg(90,90,assembled("AND 1",0,1,i),str(i+1)) for i in range(4))}</div>
    <div class="legend"><span>1 · בסיס</span><span>2 · לשונית A</span><span>3 · לשונית B</span><span>4 · מסגרת</span></div>
    <h2>מרכיבים ארבעה שערים במקביל</h2>
    <ol><li>חלקו ביניכם את הבסיסים והלשוניות בבריסטולים 2 ו־3. גזרו מסביב לכל חלק. שמרו שתי מסגרות למעטפה 4. קפלו גם את ששת סמני הביטים בבריסטול 3 כמו את המתגים.</li>
    <li>הוציאו רק את המלבנים עם האלכסונים בלשוניות ובמסגרות. כדי להתחיל פתח פנימי, צבטו בעדינות את מרכז השטח שיוצא וגזרו חתך קטן בקפל. בקשו עזרה מהמורה לפי הצורך.</li>
    <li>הניחו את A הכחולה לרוחב מעל הספרות. סובבו את B הוורודה לאורך והניחו מעל A. פתח A אנכי ופתח B אופקי.</li>
    <li>הניחו את המסגרת על הריבוע המקווקו. הדביקו רק בארבע הפינות השחורות, בפיסות קטנות באלכסון החוצה אל הבסיס. השאירו את צדי המסגרת פתוחים.</li></ol>
    <div class="check"><b>כיוון</b> הזיזו את הקצה הימני של A עד קו 0 או 1 מימין. הזיזו את הקצה התחתון של B עד קו 0 או 1 למטה. בדגם שמימין בחרנו A=0 ו־B=1. בחלון של AND מתקבל 0.</div>''',
    'אם רואים שתי ספרות, יישרו את קצות הלשוניות לפי הקווים. אם לשונית תקועה, בדקו את הסרט הדביק.',
    'השאירו את השערים על השולחן והמשיכו לדף הבא באותה מעטפה.')
    add(2,NAMES[1],'''
    <p>בתא המכונות יש מים. המשאבה צריכה לפעול רק כשיש מים, יש מתח והמכונאית סיימה את התחזוקה. ארבעת השערים שהרכבתם מאפשרים לבנות מערכת אחת מכמה החלטות פשוטות.</p>
    <div class="box"><bdi>AND</bdi> · כמו המתגים בטור. רק שני קלטים של 1 נותנים 1.<br>
    <bdi>OR</bdi> · כמו הענפים במקביל. מספיק קלט אחד שערכו 1, גם אם שניהם 1.<br>
    <bdi>NOT</bdi> · הופך את A. קלט 0 נותן 1 וקלט 1 נותן 0. בשער הזה השאירו את B על 0. הוא אינו משפיע על התוצאה.</div>
    <p><b>העברת אות</b> קראו את הספרה בחלון, הפכו סמן ביט לצד המתאים והניחו אותו ליד הכניסה של השער הבא. עכשיו כוונו את הלשונית לאותו ערך. אתם מעבירים את האות בין השערים.</p>
    '''+flow(['מים ומתח','AND 1 → X','X , Y','AND 2','משאבה'])+'''
    <p>בדוגמה של תחזוקה פעילה, הקלט לשער NOT הוא 1. הפלט שלו הוא 0 ולכן הוא חוסם את המשאבה גם אם יש מים ומתח.</p>
    <h2>ועכשיו תורכם להפעיל את המשאבה</h2>
    <ol><li>הזינו לשער הראשון את המים ב־A ואת המתח ב־B. רשמו את הפלט X.</li>
    <li>הזינו ל־NOT את מצב התחזוקה. רשמו את הפלט Y.</li>
    <li>הזינו את X ואת Y לשער AND השני. רשמו את פלט המשאבה. 1 פירושו פועלת.</li></ol>'''+table('מים|מתח|תחזוקה|X|Y|משאבה',TRIPLES,3),
    'בעמודת התחזוקה 1 פירושו שאדם עובד על המשאבה. שער NOT הופך את האות לאישור הפעלה.',
    'הציגו את שמונה הבדיקות המלאות. באישור המורה פתחו את מעטפה 3.')
    add(3,NAMES[2],'''
    <p>המים נשאבו. עכשיו שני גשרי הפיקוד של אופק מבקשים לשלוט בהגה. פקודות סותרות עלולות לסובב את הספינה לכיוון הלא נכון. בקר ההיגוי צריך להעביר פקודה רק כש<b>בדיוק גשר אחד</b> מבקש שליטה.</p>
    <p>שער OR מזהה שיש בקשה. הבעיה היא שהוא נותן 1 גם כששני הגשרים מבקשים יחד. אפשר לזהות את המצב המסוכן בנפרד ולהשתמש בתוצאה כדי לחסום את הפקודה.</p>
    <h2>מפרט הבדיקה של המהנדסת</h2>'''+table('גשר A|גשר B|פלט דרוש|X|Y|Z|פלט בפועל',[(a,b,int(a!=b)) for a,b in PAIRS],4)+'''
    <div class="box"><b>מחסן הרכיבים</b> · השתמשו פעם אחת בכל כרטיס. כתבו את שמות השערים במקומות החסרים.</div>
    '''+flow(['A , B','(1) → X','X , Z','(4) → OUT'])+flow(['A , B','(2) → Y','(3) → Z','אל (4)'])+'''
    <ol><li>הציבו בשתי העמדות הראשונות שער שמזהה לפחות בקשה אחת ושער שמזהה שתי בקשות יחד. שניהם מקבלים את אותם קלטים.</li>
    <li>בעמדה השלישית הפכו את Y לאישור Z. בעמדה הרביעית דרשו גם בקשה X וגם אישור Z.</li>
    <li>העבירו את הפלטים בסמנים ובדקו את כל ארבע השורות מול המפרט.</li></ol>
    <p dir="ltr" class="fields">(1) ______ &nbsp; (2) ______ &nbsp; (3) ______ &nbsp; (4) ______</p>''',
    'אם שני הגשרים ביקשו שליטה, בעמדה (2) צריך להופיע 1 ובעמדה (3) צריך להופיע 0.',
    'הציגו את סדר השערים ואת ארבע שורות הבדיקה. באישור המורה פתחו את מעטפה 4.')
    add(4,NAMES[3],'''
    <p>ההגה שוב בידיכם. במעטפה הקודמת בניתם מעגל שנותן 1 כשבדיוק קלט אחד הוא 1. המהנדסת סימנה אותו בקיצור <bdi dir="ltr">XOR</bdi>. בבריסטול 4 יש שני שערים שמבצעים את אותה פעולה בכרטיס אחד. הרכיבו אותם עם המסגרות ששמרתם וגזרו את רצועות החיבור.</p>
    <h2>איך נורה הופכת למחשבון?</h2>
    <p>במחשב כל ספרה נקראת ביט ויכולה להיות 0 או 1. בבסיס שתיים, בכל פעם שמצטברות שתי יחידות מעבירים אחת לטור הבא, ששווה שתיים. לכן אחת ועוד אחת נכתבות <bdi dir="ltr">10</bdi>. מימין 0 יחידות, ומשמאל 1 בטור השתיים. לספרה שעוברת שמאלה קוראים <b>נשא</b>.</p>
    <div class="check"><b>דוגמה</b> · <bdi dir="ltr">1 + 1 = 10</bdi> בבסיס שתיים. נורת הסכום S כבויה ונורת הנשא C דולקת. קראו את שתי הנורות לפי הסדר <bdi dir="ltr">C S</bdi>.</div>
    <h2>ועכשיו תורכם לבנות חצי מחבר</h2>
    <p>השלימו את שתי העמודות הימניות. פצלו את אותם קלטים לשני שערים, AND ו־XOR. התאימו לכל עמודה את השער שהחלון שלו מציג את הספרה הנכונה בכל ארבע השורות.</p>'''+table('A|B|סכום בשני ביטים|נשא C|יחידות S',[(a,b,f'{a+b:02b}') for a,b in PAIRS],2)+'''
    <p class="fields">שער הנשא C __________ &nbsp; שער הסכום S __________</p>
    <p>הניחו רצועה עם חץ בין כל שער לסמן הפלט שלו. שמרו את הצמד מורכב. הרכיבו עוד צמד זהה משני השערים הנותרים מאותו סוג.</p>''',
    'עקבו אחרי עמודה שלמה מלמעלה למטה. שתי תוצאות זהות בשורה בודדת אינן מספיקות לזיהוי שער.',
    'הציגו את הטבלה ואת שני חצאי המחבר. באישור המורה פתחו את מעטפה 5.')
    add(5,'מחברים את מחשב ההתנעה','''
    <p>חצי המחבר שבניתם יודע לחבר שני ביטים. אבל כשעוברים לטור הבא, ייתכן שכבר מחכה בו נשא מהטור הקודם. מחשב ההתנעה צריך לקלוט שלוש ספרות יחד. לשם כך מחברים את שני חצאי המחבר ומוסיפים שער OR.</p>
    <div class="box"><b>לוח החיבורים · קוראים משמאל לימין</b>'''+flow(['A , B','חצי מחבר 1','U , P'])+flow(['U , C','חצי מחבר 2','S , Q'])+flow(['P , Q','OR','נשא חדש'])+'''</div>
    <ol><li>בחצי הראשון הזינו את A ואת B לשני השערים. הסכום הוא U והנשא הוא P.</li>
    <li>בחצי השני חברו את U עם הנשא הנכנס C. הסכום הוא S והנשא הוא Q.</li>
    <li>הזינו את P ואת Q לשער OR. אם אחד החצאים העביר נשא, הפלט יהיה 1. זהו הנשא לטור הבא. השתמשו בחצים לסימון הדרך ובסמנים להעברת האותות.</li></ol>
    <h2>דוגמה למספר שלם · <bdi dir="ltr">01 + 01</bdi></h2>
    <p>מתחילים בטור הימני עם נשא 0. מעתיקים את הנשא החדש לטור השמאלי. תמיד קוראים את הפלט הסופי בסדר הבא משמאל לימין.</p>'''+table('טור|A|B|C|U|P|Q|S|נשא חדש',[('ימין',1,1,0,0,1,0,0,1),('שמאל',0,0,1,1,0,0,1,0)])+'''
    <div class="check">הנשא האחרון, S של שמאל, S של ימין · <bdi dir="ltr">0 1 0</bdi>. ערכי המקומות הם 4, 2, 1. רק 2 דולק ולכן הספרה היא 2.</div>''',
    'הסכום של חצי המחבר הראשון עובר לחצי השני. שני פלטי הנשא עוברים ל־OR.',
    'השאירו את המחשב מחובר ועברו ליומן ההתנעה בדף 8 באותה מעטפה.')
    rows=[]
    for i,(a,b) in enumerate(TESTS,1):
        for k in (0,1):
            rows.append((i,'ימין' if not k else 'שמאל',(a>>k)&1,(b>>k)&1,'' if k else '0'))
    add(5,'יומן ההתנעה','''
    <p>חדר הבקרה ממתין לארבע ספרות. כל מערכת שולחת שני מספרים בני שני ביטים. המחשב שלכם מחבר אותם טור אחרי טור. עבדו לפי הסדר ושמרו על האפסים שבתחילת כל מספר.</p>
    '''+panel(flow([f'{a:02b} + {b:02b}' for a,b in TESTS]))+'''
    <p>עבדו לפי דף 7. העתיקו את הנשא החדש של שורת ימין ל־C בשורת שמאל. בכל מערכת חדשה מתחילים בנשא 0.</p>
    '''+table('מס׳|טור|A|B|C|U|P|Q|S|נשא חדש',rows,5,'log')+'''
    <h2>מלוח הנורות לספרות הקוד</h2>
    <p>העתיקו את שלושת הביטים לכל מערכת. 1 הוא נורה דולקת. חברו את הערכים הדולקים בלבד. למשל <bdi dir="ltr">111 → 4 + 2 + 1 = 7</bdi>.</p>
    '''+table('מערכת|4 · נשא אחרון|2 · S שמאל|1 · S ימין|ספרה',[(i,) for i in range(1,5)],4)+'''
    <p class="fields" dir="ltr">1 [ &nbsp; ] &nbsp; 2 [ &nbsp; ] &nbsp; 3 [ &nbsp; ] &nbsp; 4 [ &nbsp; ]</p>''',
    'התחילו במערכת 1 משמאל. בדקו את העתקת הנשא בין הטורים.',
    'הציגו למורה את היומן המלא ואת ארבע הספרות. כשהקוד והחישובים נכונים המנועים נדלקים!')
    return ''.join(pages)


def ship():
    s=rect(0,0,180,51,'#122639','none')+txt(148,13,'02:17',8,YELLOW)
    for i in range(15):
        s+=rect((i*37)%175+2,(i*17)%23+2,.65,.65,'white','none')
    s+='<path d="M25 29H137L121 43H41Z" fill="#ffe800"/>'+rect(53,16,42,13,'white')+rect(60,11,26,6,SKY)
    for x in range(58,94,8):s+=rect(x,20,5,4,INK)
    s+=line(71,11,71,3,'white')+'<path d="M111 2L98 15H107L104 26L119 10H111Z" fill="#ff48b0"/>'
    for i in range(9):s+=line(20*i,46,20*i+14,46,'#3fd0ff',1.3)
    return svg(180,51,s,'ספינת המחקר אופק בסערה')


def html(title,body,css=''):
    return f'''<!doctype html>
<html lang="he" dir="rtl"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>הספינה החשוכה · {title}</title>
{css}
<body>{body}</body></html>'''


def write_kit():
    css='<link rel="stylesheet" href="print.css">'
    (ROOM/'students.html').write_text(html('דפי הצוות',students(),css))
    css+='''<style>@page{size:A4 landscape}section{width:297mm;height:210mm;padding:9mm 10.5mm}
    section h2{color:black;background:#ffe800;line-height:10mm;margin:0;padding:0 3mm}
    section p{font-size:10pt;margin:1mm 0}section svg{width:276mm;height:166mm}</style>'''
    (ROOM/'bristol.html').write_text(html('בריסטולים',bristol(),css))
    for i in range(1,6):
        qrcode.make(URL+str(i)).save(ROOM/f'qr-{i}.png')
    template=(ROOT/'rooms/sargel/animation.html').read_text()
    (ROOM/'animation.html').write_text(re.sub('const titles = .*?;',f'const titles = {NAMES};',
                                              template.replace('סרגל החישוב','הספינה החשוכה')))


def print_kit(browser):
    page=browser.new_page(device_scale_factor=3)
    page.route('http://sfina.test/**',lambda r:r.fulfill(path=ROOM/r.request.url.split('/')[-1]))
    page.emulate_media(media='print')
    for name in ['students','bristol']:
        page.goto('http://sfina.test/'+name+'.html')
        print(name,page.locator('section').evaluate_all('''els=>els.map(e=>{
          const f=e.querySelector('footer');
          return Math.round((f?f.getBoundingClientRect().top:e.getBoundingClientRect().bottom)-
             (f?f.previousElementSibling:e.lastElementChild).getBoundingClientRect().bottom)
        })'''),flush=True)
        page.pdf(path=str(ROOM/f'pdf/sfina-{name}.pdf'),prefer_css_page_size=True,print_background=True)
    return page


def movies(page):
    """The animated layers use the same SVG paths and dimensions as the scissors sheets."""
    page.goto('http://sfina.test/students.html')
    targets=[(2,'table'),(3,'.assembly'),(5,'table'),(6,'table'),(7,'table')]
    stills=[]
    for n,sel in targets:
        crop=page.locator('section').nth(n-1).locator(sel)
        pic=Image.open(io.BytesIO(crop.screenshot())).convert('RGB')
        pic.thumbnail((665,335))
        stills.append(pic)
    draw_svg="""async markup=>{
      const img=new Image();
      img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(markup);
      await img.decode();
      const c=document.createElement('canvas');
      c.width=640;c.height=460;
      const ctx=c.getContext('2d');
      ctx.fillStyle='white';ctx.fillRect(0,0,640,460);
      const [,w,h]=markup.match(/viewBox="0 0 ([0-9.]+) ([0-9.]+)"/);
      const scale=Math.min(640/w,460/h);
      ctx.drawImage(img,(640-scale*w)/2,(460-scale*h)/2,w*scale,h*scale);
      return c.toDataURL('image/png').split(',')[1]
    }"""
    import base64
    from functools import lru_cache

    @lru_cache(maxsize=180)
    def render(markup):
        return Image.open(io.BytesIO(base64.b64decode(page.evaluate(draw_svg,markup)))).convert('RGB')

    lessons=[
        ['קפלו על הפס, הדפסה בחוץ','בטור, מתג פתוח קוטע את הדרך','במקביל, עקבו אחרי הענף הסגור','רשמו את מצב שתי הנורות'],
        ['התחילו בבסיס השער','הניחו את הלשוניות בהצלבה','הדביקו רק בארבע הפינות','כוונו לפי הקצה וקראו בחלון'],
        ['כוונו את שני קלטי הגשרים','קראו את הפלט של שער אחד','העבירו את הספרה בעזרת סמן','השוו כל שורה למפרט ההיגוי'],
        ['שתי כניסות לשני שערים','הזינו את אותו זוג לשניהם','קראו כל פלט בנפרד','התאימו שער לעמודה שלמה'],
        ['התחילו בטור הימני','חברו את סכום הביניים עם הנשא','אחדו את שני הנשאים בשער OR','העבירו נשא לשורת שמאל']]
    font=ImageFont.truetype('DejaVuSans-Bold.ttf',34)
    for step,beats in enumerate(lessons,1):
        output=ROOM/f'step-{step}.mp4'
        print(output,flush=True)
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
            '-s','720x1000','-r','15','-i','-','-an','-c:v','libx264','-preset','veryfast',
            '-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdin=subprocess.PIPE)
        for beat,caption in enumerate(beats):
            for f in range(60):
                t=min(1,f/38)
                t=round(t*t*(3-2*t),3)
                frame=Image.new('RGB',(720,1000),'white')
                d=ImageDraw.Draw(frame)
                def label(y,msg,color=INK):
                    assert d.textlength(msg,font=font)<708,msg
                    d.text((360,y),msg,anchor='mm',direction='rtl',font=font,fill=color)
                d.rectangle((0,0,720,85),fill=INK)
                label(42,f'הספינה החשוכה   /   מעטפה {step}','white')
                if step==1:
                    if beat==0:
                        s=at(48,41,f'<g transform="scale(1 {math.cos(math.pi*t)})">'+switch(1)+'</g>')+at(48,27,switch(0))
                    else:
                        s=at(0,7,circuit(beat>=2,1,0))
                        # Trace the conducting upper path of the parallel circuit.
                        s+=line(11,28,11+(96 if beat>=2 else 62)*t,28,PINK,1.3)
                    graphic=svg(120,82,s)
                elif step==2:
                    if beat==0:s=gate('AND 1')
                    elif beat==1:
                        s=gate('AND 1')+at(2-60*(1-min(1,2*t)),28,mask('A',True))
                        s+=at(28,18-93*(1-max(0,2*t-1)),mask('B',True))
                    elif beat==2:
                        s=assembled('AND 1',0,1)
                        for x,y in list(product([23,67],repeat=2))[:1+int(t*3)]:
                            s+=rect(x-3,y-3,6,6,PINK)
                    else:s=assembled('AND 1',t,1)
                    graphic=svg(94,94,at(2,2,s))
                elif step==3:
                    s=assembled('OR',t if beat==0 else 1,0)
                    if beat in [1,2]:
                        x=53+(t*22 if beat==2 else 0)
                        s+=rect(x-6,31,12,12,YELLOW)+txt(x,40,1,8)
                    graphic=svg(94,94,at(2,2,s))
                elif step==4:
                    x=t if beat==1 else int(beat>1)
                    s=assembled('AND 1',x,0)+at(100,0,assembled('XOR 1',x,0))
                    if beat==2:
                        s+=rect(46+(100 if t>.5 else 0),30,14,14,'none',PINK,2)
                    graphic=svg(190,95,s)
                else:
                    # An isolated column from the worked example on page 7.
                    data=[('A=1   B=1','U=0   P=1'),('U=0   C=0','S=0   Q=0'),
                          ('P=1   Q=0','OR = 1'),('OUT = 1','C = 1')]
                    a,b=data[beat]
                    s=rect(9,3,102,24,SKY)+txt(60,19,a,10)+line(60,27,60,27+25*t,INK,1)
                    s+=at(0,10*(1-t),rect(9,52,102,24,CREAM)+txt(60,68,b,10))
                    graphic=svg(120,80,s)
                frame.paste(render(graphic),(40,90))
                pic=stills[step-1]
                frame.paste(pic,((720-pic.width)//2,704-pic.height//2))
                if beat==3:
                    w,h=pic.size
                    y=704-h//2+round(h*t)
                    d.line((360-w//2,y,360+w//2,y),fill='#d60768',width=4)
                d.rectangle((0,880,720,974),fill=YELLOW)
                label(927,caption)
                d.rectangle((0,974,round(720*(beat+(f+1)/60)/4),990),fill=PINK)
                ff.stdin.write(frame.tobytes())
        ff.stdin.close()
        if ff.wait():raise RuntimeError(output)
        render.cache_clear()


def figures():
    def save(name,art):
        (ROOT/f'book/img/02-{name}.svg').write_text(art.replace('<svg ', '<svg style="display:block;width:100%;height:auto" ',1))
    save('ship',ship())
    for name,k in [('series',False),('parallel',True)]:
        save(name,svg(240,67,circuit(k,1,0)+at(120,0,circuit(k,1,1)),name))
    save('card',svg(282,94,''.join(at(94*i+2,2,assembled('AND 1',i>0,1,l)) for i,l in enumerate([0,2,3])),'שכבות השער'))
    save('choice',svg(192,94,at(2,2,assembled('OR',1,1))+at(100,2,assembled('XOR 1',1,1)),'שתי בקשות'))
    def diagram(name,rows):
        content=''
        for i,row in enumerate(rows):
            content+=at(0,i*21,flow(row).split('>',1)[1].split('</svg>')[0])
        save(name,svg(180,21*len(rows),content,name))
    diagram('half',[['A , B','XOR','S'],['A , B','AND','C']])
    diagram('full',[['A , B','HALF 1','U , P'],['U , C','HALF 2','S , Q'],['P , Q','OR','Carry out']])
    diagram('relay',[['זרם בסליל','משיכת עוגן','סגירת מגע','אור בנורה']])
    diagram('cmos',[['IN = 0','p ON / n OFF','OUT = 1'],['IN = 1','p OFF / n ON','OUT = 0']])
    diagram('chip',[['HDL','Synthesis','Placement','Routing']])
    s=''
    for i,(tag,bits) in enumerate([('A','0111'),('B','0101'),('Carry in','1110'),('Sum','1100')]):
        s+=txt(23,13+i*19,tag,6)
        for j,v in enumerate(bits):
            s+=rect(43+32*j,1+19*i,31,18, [SKY,SKY,CREAM,'#ffe3f2'][i])+txt(59+32*j,13+19*i,v,8)
    save('sum',svg(174,77,s,'שבע ועוד חמש'))
    s=''
    for i in range(4):
        x=42+i*26
        s+=txt(14,14+15*i,['IN','C1','C2','C3'][i],5)
        s+=line(28,16+i*15,x,16+i*15)+line(x,16+i*15,x,6+i*15)+line(x,6+i*15,157,6+i*15)
        s+=line(x,17+i*15,x,67,BLUE,.4)
    save('delay',svg(160,69,s,'גל של שינויים'))


def verify():
    for a,b,c in TRIPLES:
        assert OPS['AND'](a & b, OPS['NOT'](c,0)) == int((a,b,c)==(1,1,0))
        assert ((a|b)&(1-(a&b))) == (a^b)
        u,p=half(a,b)
        s,q=half(u,c)
        assert s+2*(p|q)==a+b+c and not p*q
    for a,b in product(range(4),repeat=2):
        assert add(a,b)[2]==a+b
    assert ''.join(str(add(*args)[2]) for args in TESTS)=='3645'
    for key,steps in [('students',[0,1,2,2,3,4,5,5]),('bristol',[0]*4)]:
        doc=fitz.open(ROOM/f'pdf/sfina-{key}.pdf')
        assert len(doc)==len(steps)
        for page,k in zip(doc,steps):
            assert (page.rect.width>page.rect.height)==(key=='bristol')
            im=page.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY)
            pic=Image.frombytes('L',(im.width,im.height),im.samples)
            bbox=pic.point(lambda v:255 if v<220 else 0).getbbox()
            assert min(*bbox[:2],pic.width-bbox[2],pic.height-bbox[3])>16,bbox
            if k:
                assert [z.text for z in zxingcpp.read_barcodes(pic)]==[URL+str(k)]
    gates=[]
    for page,names in enumerate([['AND','OR','NOT'],['AND'],['XOR','XOR']],1):
        words=doc[page].get_text('words')
        for i,name in enumerate(names):
            card={}
            gates.append(card)
            for a,b in PAIRS:
                x,y=48.5+i*92+a*16,64+b*16
                found=[v for l,t,r,d,v,*_ in words if abs((l+r)/5.6693-x)<6 and abs((t+d)/5.6693-y)<6]
                assert found==[str(OPS[name](a,b))],(name,a,b,found)
                card[a,b]=int(found[0])
    # Solve again using only values extracted from the two PDFs.
    and1,union,inv,and2,xor1,xor2=gates
    with fitz.open(ROOM/'pdf/sfina-students.pdf') as sheets:
        words=sheets[7].get_text('words',sort=True)
        pairs=re.findall(r'([01]{2}) \+ ([01]{2})',' '.join(w[4] for w in words))
    code=''
    for left,right in pairs:
        carry=0
        digit=0
        for bit,(a,b) in enumerate(zip(map(int,left[::-1]),map(int,right[::-1]))):
            u=xor1[a,b]
            digit+=xor2[u,carry]<<bit
            carry=union[and1[a,b],and2[u,carry]]
        code+=str(4*carry+digit)
    assert code=='3645',pairs
    for i in range(1,6):
        result=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames','-of','csv=p=0',ROOM/f'step-{i}.mp4'])
        assert result.strip()==b'h264,240',result
    print('Verified logic, printed gates, margins, QR and video streams')



def teacher():
    def fig(name):
        return f'<!--fig:02-{name}--><!--/fig-->'
    videos=''.join(f'<a href="animation.html?step={i}">{i} · {name}</a>' for i,name in enumerate(NAMES,1))
    key=table('A|B|בטור|במקביל|X בהגה|Y|Z|היגוי|נשא|יחידות',
              [(a,b,a&b,a|b,a|b,a&b,1-(a&b),a^b,a&b,a^b) for a,b in PAIRS])
    pump=table('מים|מתח|תחזוקה|X|Y|משאבה',[(a,b,c,a&b,1-c,a&b&(1-c)) for a,b,c in TRIPLES])
    log=table('מס׳|טור|A|B|C|U|P|Q|S|נשא חדש',[(i,['ימין','שמאל'][k],*row)
             for i,pair in enumerate(TESTS,1) for k,row in enumerate(add(*pair)[0])])
    body=f'''<main>
    <a href="../../">כל חדרי הבריחה</a> / 02
    <header>{fig('ship')}<div><b>מדריך הפעלה למורה · שערים לוגיים</b>
    <h1>הספינה החשוכה</h1>
    <p>ברק פגע בספינת המחקר אופק. כדי להתרחק מהשונית צריך להחזיר את האור, לשאוב את המים ולהתניע. בדרך מגלים שהמעגל שמחליט מתי להדליק נורה יכול גם לחבר מספרים.</p>
    <b>מכיתה ח׳ · 3 עד 5 בצוות · 70 עד 90 דקות בהכנה מראש</b></div></header>
    <nav><a href="pdf/sfina-students.pdf">דפי צוות · PDF</a><a href="pdf/sfina-bristol.pdf">בריסטולים · PDF</a>
    <a href="slides.html">מצגת לכיתה</a><a href="../../book/#ch-02-sfina">לקריאת הפרק</a>
    <a href="../../book/pdf/escape-rooms-book.pdf">הספר בשחור לבן</a></nav>
    <h2>לפני שמגיעים לכיתה</h2>
    <p>הדפיסו לכל צוות בצד אחד בגודל אמיתי, שמונה <a href="students.html">דפי צוות</a> לאורך וארבעה <a href="bristol.html">בריסטולים</a> לרוחב, כולם A4. ודאו שקו הבקרה בבריסטול הראשון באורך 10 ס״מ. הכינו חמש מעטפות, מספריים, סלוטייפ, עיפרון ומחק. הכול מנייר. אין לחבר לחשמל.</p>
    <p>זמן הפעילות משוער. לקראת שיעור כפול פתחו מראש את 12 חריצי הלשוניות ואת ששת חלונות המסגרות. מתחילים בחתך קטן בקפל בתוך השטח המסומן באלכסונים. שומרים על ארבע הפינות השחורות.</p>
    {fig('card')}
    <p><b>בדיקת שער לוגי (logic gate).</b> הניחו את A לרוחב ואת B לאורך מעליה. הדביקו את המסגרת לבסיס בפינות בלבד. ישרו את הקצה הימני של A והתחתון של B מול הסימונים. בכל מצב אמורה להיראות ספרה אחת. פלט עובר בסמן נייר, והתלמידים מכוונים לפיו את הכניסה הבאה.</p>
    <h2>אריזה וניהול המרוץ</h2>
    <p>חלקו דף 1 בנפרד והקרינו את השקופית הראשונה. השאירו את השקופיות הבאות לסיכום. החליפו תפקידים בין המעטפות. בקשו לראות רק את התוצר לפני מסירת המעטפה הבאה.</p>
    <ol>
    <li><b>תאורה · 8 דקות.</b> דף 2 ובריסטול 1. מאשרים שתי עמודות מלאות בטבלת האמת (truth table). אם נתקעים, בקשו לעקוב באצבע עד ההדק השני.</li>
    <li><b>משאבה · 20 דקות.</b> דפים 3 ו־4 ובריסטולים 2 ו־3. שומרים שתי מסגרות להמשך. בודקים שמונה שורות כולל X ו־Y. במקרה של שגיאה בדקו אם הפכו את אות התחזוקה.</li>
    <li><b>הגה · 10 דקות.</b> דף 5 בלבד. דרשו סדר שערים וארבע בדיקות. רמז מועיל הוא לנסות שתי בקשות בו זמנית. השאירו את בריסטול 4 במעטפה הבאה.</li>
    <li><b>מחשב · 12 דקות.</b> דף 6 ובריסטול 4. מאשרים טבלה ושני חצאי מחבר (half adders). אם יש ספק בזיהוי השער, השוו עמודות שלמות.</li>
    <li><b>התנעה · 20 דקות.</b> דפים 7 ו־8. מחברים את שני הצמדים בעזרת OR למחבר מלא (full adder). בדקו שהנשא (carry) עובר מהטור הימני לשמאלי ומתאפס בין מערכות. לניצחון דרושים יומן מלא וקוד.</li></ol>
    <h2>הדגמות שקטות</h2>
    <p>אפשר להוריד מראש דרך דפי הצפייה. כל קוד QR מפנה להדגמה של אותה מעטפה. כל ההוראות זמינות גם ללא טלפון.</p><div class="films">{videos}</div>
    <details><summary>למורה בלבד · מפתח בדיקה וקוד ההתנעה</summary>
    <h3>תאורה, היגוי וחצי מחבר</h3>
    <p>בהיגוי מציבים לפי הסדר OR, AND, NOT, AND. שני כרטיסי AND ניתנים להחלפה. בחצי מחבר מחלקים את שני הקלטים ל־AND לנשא ול־XOR ליחידות.</p>{key}
    <h3>משאבה</h3>{pump}
    <h3>יומן ההתנעה</h3>{fig('full')}{log}
    <p>לכל מערכת קוראים נשא אחרון, סכום שמאל וסכום ימין במשקלים 4, 2, 1.</p>
    <p dir="ltr">011 → 3 · 110 → 6 · 100 → 4 · 101 → 5</p>
    <b>קוד ההתנעה הוא 3645.</b></details>
    <h2>אחרי עצירת השעון</h2>
    <p>הניחו על השולחן שני מטבעות של שקל והחליפו אותם במטבע אחד של שני שקלים. תנו לצוות להראות היכן רואים את ההחלפה בשתי נורות חצי המחבר. לסיום נסו לדמיין מה יקרה אם חוט חיישן התחזוקה ייקרע והמשאבה תקרא 0.</p>
    <a href="../../book/#sources-02-sfina">מקורות ומראי מקום</a></main>'''
    (ROOM/'index.html').write_text(html('מדריך למורה',body,'<link rel="stylesheet" href="teacher.css">'))
    slides=[
    ('הספינה החשוכה','ship','השעה 02:17. אופק נסחפת לעבר שונית. המחשב כבה. פתחו את מעטפה 1 והחזירו את האור.','קראו את דף הפתיחה. עצרו כאן עד סוף המרוץ. החל מהשקופית הבאה מסכמים אחרי המשחק.'),
    ('דרך אחת אל הנורה','series','הצמידו שתי אצבעות כדי לסמן מגע סגור. עקבו מהסוללה דרך שני המגעים ובחזרה.','בקשו להצביע על הקטע החסר בציור השמאלי.','האם מספיק לדעת שמתג אחד סגור?'),
    ('מה משתנה כשמוסיפים ענף?','parallel','שתי הדרכים נפגשות לפני הנורה. כסו את הענף התחתון והתבוננו בעליון.','השוו לטור עם אותם מצבי קלט.','מתי אפשר לנבא את התוצאה בלי להרים את הכיסוי?'),
    ('מגע שמזיז מגע','relay','בממסר, זרם בסליל מפעיל מגנט שמזיז מגע במעגל אחר.','דברו על ההבדל בין העברת הסמן בכיתה לבין פעולה חשמלית.','מי מילא אצלנו את תפקיד החיבור בין המעגלים?'),
    ('טבלה בתוך חלון','card','לשונית אחת בוחרת עמודה והשנייה בוחרת שורה. רק החיתוך גלוי.','הוציאו לשונית אחת כדי לחשוף שני ערכים.','איך אפשר להפוך את הכרטיס לשער אחר?'),
    ('שתי בקשות על ההגה','choice','המהנדסת רוצה להבחין בין מצב שיש בו בקשה לבין מצב שיש בו בדיוק בקשה אחת.','בדקו תחילה קלט שבו יש הסכמה בין השערים.','מהו הניסוי היחיד שמבדיל בין השערים?'),
    ('שקל ועוד שקל','half','החליפו שני מטבעות של שקל במטבע אחד של שני שקלים. כעת ספרו בנפרד יחידות וזוגות.','תנו לשני תלמידים להחזיק את נורות הפלט.','איזה שער מודיע שנוצר זוג?'),
    ('מה מחכה בטור הבא?','full','חצי אחד מקבל את שתי הספרות. השני מקבל את השארית ואת הנשא שהגיע מימין.','הדגימו שלושה אחדים, ואז שניים בלבד.','האם שני החצאים יכולים לשלוח נשא יחד?'),
    ('שבע ועוד חמש','sum','קראו מימין. השורה השלישית מראה את הנשא שנכנס לכל טור.','סכמו את המשקלים שמונה וארבע.','באיזה טור מחכים לנו שלושה אחדים?'),
    ('המרוץ של הנשא','delay','ארבעה תלמידים מחזיקים את הביטים של 0111. הוסיפו אחת והעבירו את הנשא לאורך השורה.','ציר הזמן בתרשים מתקדם ימינה. השוו להוספת אחת לאפס.','מתי אפשר לסמוך על הפלט האחרון?'),
    ('מי הופך את האות בשבב?','cmos','במהפך יש שני מתגים משלימים. אחד מחבר את הפלט למתח גבוה והשני לנמוך.','הצביעו על המתג המוליך בכל שורה.','איזה כרטיס בחדר מתנהג כך?'),
    ('איך מתכננים שבב?','chip','מתארים את הפעולה, בוחרים רכיבים, מוצאים לכל אחד מקום ומתכננים את החיבורים.','חזרו למודל על השולחן. השוו שני סידורים שונים של אותו מעגל.','איך בודקים ששני סידורים עושים אותו דבר?'),
    ('כשחיישן נעלם','ship','נניח שהחיישן שולח 1 בזמן תחזוקה. החוט נקרע והבקר קורא 0.','דונו בסכנה לאיש התחזוקה מול סכנת הצפה.','איזה אות הייתם דורשים כדי לאשר הפעלה?')]
    src='../../book/#sources-02-sfina'
    deck='<div class="deck" data-title="הספינה החשוכה">'
    for i,(title,name,body,note,*q) in enumerate(slides):
        deck+=f'''<section class="slide"><div class="kicker">{"שיחה אחרי המרוץ" if i else "חדר 02 · זינוק"}</div><h2>{title}</h2>
        <div class="two"><p>{body}</p><div class="art">{fig(name)}</div></div>
{('<div class="q">'+q[0]+'</div>') if q else ''}
        <aside class="notes">{note} <a style="color:#ffe800" href="{src}">מקורות הפרק</a></aside></section>'''
    deck+='</div><div class="help">חצים לדפדוף · N להערות · F למסך מלא</div><script src="../../assets/deck.js"></script>'
    links=(ROOT/'rooms/sargel/slides.html').read_text().split('<link rel="preconnect"',1)[1].split('</head>')[0]
    (ROOM/'slides.html').write_text(html('מצגת לכיתה',deck,'<link rel="preconnect"'+links))


if __name__=='__main__':
    (ROOM/"pdf").mkdir(exist_ok=True)
    write_kit()
    figures()
    teacher()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        p=print_kit(browser)
        if '--print-only' not in sys.argv:
            movies(p)
        browser.close()
    verify()
