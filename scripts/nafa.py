"""Generate room 5. All board coordinates in mm, all matrices read LTR."""
from pathlib import Path
import math, random, re, sys, shutil, subprocess, io, itertools
import fitz, qrcode, zxingcpp
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from sfina import svg, txt, at, rect, line, table, BLUE, SKY, PINK, YELLOW, INK, CREAM

ROOT=Path(__file__).resolve().parents[1]
ROOM=ROOT/'rooms/nafa'
URL='https://avisalmon.github.io/escape-rooms/rooms/nafa/animation.html?step='
NAMES=['המלבן הכפול','תשעת החוקרים','ארבע יריעות לשליח','חותמות הריבוע','המגילה האבודה']
SEALS=(22,25,28,36,49,54)
DS=range(2,11)
NS=range(1,101)
MSG='חפשו את המגילה בתוך הכד המנוקד'
P=[n for n in NS if n>1 and all(n%d for d in range(2,n))]
assert len(P)==len(MSG.replace(' ',''))==25
rng=random.Random(517)
LETTERS={n:rng.choice('אבגדהוזחטיכלמנסעפצקרשת') for n in NS}
LETTERS.update(zip(P,MSG.replace(' ','')))


def page(title,content,css='print.css'):
    return f'''<!doctype html><html dir="rtl" lang="he"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>הנפה · {title}</title><link rel="stylesheet" href="{css}">
<body>{content}</body></html>'''


def pairs(n):
    return [(i,n//i) for i in range(1,math.isqrt(n)+1) if n%i==0]


def hits(d):
    return list(range(2*d,101,d))


def counts(d):
    return [sum(r*10<n<=r*10+10 for n in hits(d)) for r in range(10)]


def dot(x,y,r=.83,fill=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{INK if fill==INK else "#999"}" stroke-width=".13"/>'


def pos(d):
    return 3+6*((d-2)%3),6.6+4.4*((d-2)//3)


def marks(d,n):
    x,y=pos(d)
    return dot(x,y,1.27)


def cell(n,d=None,letter=False,show=()):
    s=rect(0,0,18,18,'#eee' if n==1 else 'white',INK,.22)
    s+=txt(9,4,('×' if n==1 else LETTERS[n]) if letter else n,4.2)
    if n==1:return s+line(1,5,17,17)+line(17,5,1,17)
    for k in DS:
        x,y=pos(k)
        if k==d:
            s+=rect(x-2.85,y-1.95,5.7,3.9,CREAM,INK,.23)
            s+=dot(x,y,1.35,'white')
        elif not letter:
            s+=txt(x,y+.75,k,2.1,'#aaa')
        if k in show:s+=marks(k,n)
    return s


def grid(d=None,letter=False):
    s=''.join(at(18*((n-1)%10),18*((n-1)//10),cell(n,d,letter)) for n in NS)
    for x,y in itertools.product([-3,183],repeat=2):
        s+=line(x-2,y,x+2,y,INK,.35)+line(x,y-2,x,y+2,INK,.35)
    return svg(180,180,s,'לוח של מאה משבצות').replace('<svg ','<svg style="overflow:visible" ')


def mul(m=10,w=16):
    s=''
    for i,j in itertools.product(range(1,m+1),repeat=2):
        s+=rect(j*w,i*w,w,w,CREAM if i==j else SKY if j>i else 'white',INK,.25)
        s+=txt((j+.5)*w,(i+.62)*w,i*j,w*.32)
    for k in range(1,m+1):
        for i,j in [(0,k),(k,0)]:
            s+=rect(i*w,j*w,w,w,INK)+txt((i+.5)*w,(j+.62)*w,k,w*.38,'white')
    return s+txt(w*.5,w*.68,'×',w*.55)+line(0,0,(m+1)*w,(m+1)*w,PINK,.75)


def tiles(w,h,u=6):
    return ''.join(rect(x*u,y*u,u,u,CREAM if (x+y)%2 else SKY,INK,.24)
                   for x,y in itertools.product(range(w),range(h)))


def pots():
    s=''
    for i,label in enumerate(['פסים','נקודות','גלים']):
        a='<path d="M20 5H40L38 13Q60 28 40 49H20Q0 28 22 13Z" stroke="#111" fill="#ffe59b"/>'
        a+=rect(18,3,24,5,YELLOW)+txt(30,58,label,5)
        for y in (22,30,38):
            if i==1:a+=''.join(dot(x,y,2) for x in (20,30,40))
            elif i==0:a+=line(18,y,42,y,INK,2)
            else:a+=f'<path d="M18 {y}q6 -7 12 0t12 0" fill="none" stroke="#111" stroke-width="1.7"/>'
        s+=at(i*60,0,a)
    return svg(180,61,s,'כדי הארכיון')


def zoom(s,k=3):
    return f'<g transform="scale({k})">{s}</g>'


def example():
    return svg(180,64,''.join(at(i*61+3,1,zoom(cell(n,4,show=[4]))+txt(27,61,f'4 × {n//4} = {n}',5))
                               for i,n in enumerate([8,12,16])),'הסימון של חוקר ארבע')


def control():
    return table('חוקר|ראשון|אחרון|תאים|צעד|'+'|'.join(map(str,range(1,11))),
                 [(d,2*d,hits(d)[-1],len(hits(d)),d,*counts(d)) for d in DS],cls='small')


def bristol():
    pages=[]
    def add(title,content,kind='פעילות'):
        i=len(pages)+1
        pages.append(f'<section><header><b>{kind} {i}</b>הנפה · אלכסנדריה</header><h1>{title}</h1>{content}<footer>הנפה · דפי פעילות <bdi>{i} / 14</bdi></footer></section>')
    add('המלבנים של הסופר · מעטפה 1','''<p>גזרו את 16 האריחים לפי הקווים. שמרו אותם יחד. כרטיסי הבדיקה נשארים על הדף.</p>'''+svg(180,102,at(42,3,tiles(4,4,24)),'אריחים')+
        '<h2>כרטיסי בדיקה · השתמשו שוב באותם אריחים</h2>'+svg(180,46,''.join(at(36*i,3,rect(1,1,33,38,CREAM)+txt(17,24,n,10)) for i,n in enumerate([8,11,12,13,16])),'הכמויות')+
        '<p>קו הבקרה צריך למדוד בדיוק 100 מ״מ.</p>'+svg(180,9,line(1,4,101,4)+line(1,1,1,7)+line(101,1,101,7),'בדיקת קנה מידה'),'גזירה')
    add('מראת הכפל · מעטפה 1','''<p>גזרו את הריבוע החיצוני כולל הכותרות. קפלו על האלכסון מהפינה של × עד הפינה של 100. הצמידו לחלון מואר. אם קשה לראות, פתחו והשוו תאים במרחק זהה משני צדי הקפל.</p>'''+svg(180,180,at(2,2,mul()),'לוח כפל לקיפול')+
        '<p>קוראים משמאל לימין. מצאו את 12 בשורה 3 בעמודה 4 ואת בן זוגו בשורה 4 בעמודה 3.</p>','נייר דק')
    for d in DS:
        add(f'חוקר {d} · מעטפה 2',f'''<p>כתבו על השקף למעלה את מספר החוקר. העתיקו את ארבעת צלבי היישור. התחילו ב־<bdi>{d} × 2 = {2*d}</bdi> והוסיפו {d} בכל צעד.</p>
        <div class="board">{grid(d)}</div><div class="under">מלאו בטוש שחור רק בתוך המסגרת הקטנה שלכם. בכל כפולה מלאו עיגול אחד, גם בריבוע. עצרו לפני שעוברים 100.<br>שם החוקר ____________ &nbsp; בדקתי ____________</div>''')
    for letters in [False,True]:
        add('לוח האותיות · מעטפה 5' if letters else 'לוח ההרכבה · מעטפה 3',
            '<p>הניחו על משטח בהיר. התאימו את ארבעת הצלבים בכל שכבה. הצמידו באטבים בשוליים. הכותרת נשארת למעלה.</p><div class="board">'+grid(letter=letters)+'</div><div class="under">'+
            ('התחילו בשורה העליונה משמאל לימין. דלגו על × ועל כל תא שיש בו אפילו נקודה אחת.' if letters else 'המספר הקטן מסמן את מקומו של החוקר. די בנקודה שחורה אחת לפסילת התא. משבצת 1 מחוץ למשחק.')+'</div>')
    add('בקרת עמיתים · מעטפה 2','''<p>מסרו לבודק אחר. בכל שורה של הטבלה מופיעים נתוני שקף אחד. עשר העמודות האחרונות הן מספר <b>המשבצות המסומנות</b> בכל שורה של הלוח, מלמעלה למטה. בשורה 1 המספרים 1 עד 10, בשורה 2 המספרים 11 עד 20 וכן הלאה.</p>'''+control()+'''
    <h2>בודקים גם את המיקום</h2><p>התחילו במשבצת הראשונה והשוו את המרווח בין משבצות מסומנות למספר החוקר. ודאו שבכל משבצת מסומנת יש נקודה אחת בלבד בשקף הזה. סמנו אישור בדף החוקר.</p>
    <div class="box">חסרה נקודה? השלימו ובדקו שוב. סימנתם במקום שגוי? החליפו את השקף ביריעה רזרבית ועבדו שוב על אותו דף. הרחיקו את השקף השגוי מהערמה.</div>''')
    return ''.join(pages)


def students():
    pages=[]
    def add(k,title,body,hint='',end=''):
        i=len(pages)+1
        tag=f'מעטפה {k} מתוך 5' if k else 'פתיחה'
        tail=f'''<div class="hint"><b>רמז</b> · {hint}</div><div class="gate"><a href="{URL}{k}"><img alt="סרטון" src="qr-{k}.png"></a><div>אפשר לסרוק להדגמה שקטה אחרי ניסיון עצמאי.<br><b>{end}</b></div></div>''' if k else ''
        pages.append(f'<section><header><b>{tag}</b>הנפה · חדר 05</header><h1>{title}</h1>{body}{tail}<footer>הנפה · {tag} <bdi>{i} / 7</bdi></footer></section>')
    add(0,'הנפה · הסוד של אלכסנדריה',pots()+'''
    <h2>סיפור דמיוני בספרייה עתיקה</h2>
    <p>אלכסנדריה, המאה השלישית לפני הספירה. ארטוסתנס השאיר מגילה באחד מכדי הארכיון. בעוד שעה יפליג השליח עם הכדים, ורק אתם יכולים לברר היכן המגילה.</p>
    <blockquote>״מאה אותיות לפניכם. רק עשרים וחמש מהן שייכות להודעה שלי. כדי למצוא אותן תצטרכו ללמוד אילו מלבנים אפשר לבנות.״</blockquote>
    <h2>המשימה</h2><p>הכינו נפה שקופה, פענחו את ההודעה ובחרו בכד הנכון. הצוות הראשון שימסור את ההודעה המדויקת ואת סימן הכד ינצח.</p>
    <div class="box">פתחו רק את מעטפה 1. שמרו את כל הדפים. בכל שלב החליפו תפקידים בין מי שמכין, מי שבודק ומי שרושם. מראים למורה את התוצר לפני פתיחת המעטפה הבאה. הסרטונים הם רשות.</div>
    <p>שם הצוות ____________________ &nbsp; שעת הזינוק __________</p>''')
    add(1,NAMES[0],'''
    <p>בארכיון מצאנו שתי רשומות למשלוח של 12 אריחים. בראשונה מצוירות שתי שורות של שישה ובשנייה שש שורות של שניים. הסופר חושש שרשם אותו משלוח פעמיים.</p>'''+
    svg(180,41,at(21,14,tiles(6,2))+txt(90,24,'↻',15)+at(131,2,tiles(2,6)),'סיבוב המלבן')+'''
    <ol><li>גזרו את האריחים בדף פעילות 1. סדרו 12 מהם כמו בציור השמאלי וסובבו רבע סיבוב. זו אותה חבילה. מעכשיו כל מלבן נספר פעם אחת, גם אם סובבנו אותו.</li>
    <li>לכל כרטיס נסו לסדר את כל האריחים במלבן של שתי שורות לפחות ושני טורים לפחות, בלי חורים. רשמו את כל הגדלים שמצאתם עם הצלע הקצרה תחילה. אם אין מלבן מתאים, סמנו קו.</li></ol>'''+
    table('כמות|גודל א|גודל ב|כמה מלבנים שונים',[(n,) for n in [8,11,12,13,16]],3)+'''
    <p>מספר גדול מאחת שאפשר לסדר כך נקרא <b>פריק</b>. אם אפשר רק בשורה אחת או בטור אחד, הוא <b>ראשוני</b> (prime). את 1 משאירים בחוץ.</p>
    <div class="check">גזרו את לוח הכפל בדף פעילות 2 וקפלו על האלכסון. הצמידו מול אור. שני התאים של 3 כפול 4 ושל 4 כפול 3 נפגשים. השאירו את הלוח מקופל.</div>''',
    'ב־16 אפשר לנסות גם ארבע שורות. ריבוע הוא גם מלבן.',
    'הציגו לוח מקופל וטבלת מלבנים מלאה. באישור המורה פתחו את מעטפה 2.')
    add(2,'נקודה אחת לכל חוקר', """
    <p>הסופר מחפש את המספרים הראשוניים. כדי להוציא מספר מהרשימה מספיק למצוא מלבן אחד ששתי צלעותיו גדולות מאחת. עכשיו נחפש את המלבנים במקביל. לכל חוקר יש רוחב קבוע ושקף משלו.</p>
    <h2>חוקר 4 מחפש מלבנים ברוחב 4</h2>
    <p>ארבעה אריחים בשורה אחת אינם הוכחה. גם מספר ראשוני אפשר לסדר בשורה אחת. לכן חוקר 4 מתחיל בשתי שורות של ארבעה ומוסיף בכל צעד שורה נוספת.</p>"""+
    svg(180,43,''.join(at(14+60*j,2,tiles(4,j+2,8)+txt(16,40,f'4 × {j+2} = {4*(j+2)}',5)) for j in range(3)),'מוסיפים שורה')+"""
    <div class="check"><b>כל חוקר מסמן רק את עצמו.</b> חוקר 4 מסמן פעם אחת ב־8, פעם אחת ב־12, פעם אחת ב־16 וכך הלאה עד 100. גם כשהצלעות שוות הסימון נשאר נקודה אחת.</div>
    <h2>מה קורה במשבצת 20?</h2>
    <p>חוקר 4 מצא מלבן של 4 על 5. חוקר 5 מצא מלבן של 5 על 4. בקיפול ראינו שזו אותה חבילה, אבל כל חוקר מדווח על הרוחב שלו. לכן שניהם מסמנים, כל אחד על השקף שלו ובמקום שלו. גם חוקרים 2 ו־10 יסמנו את 20.</p>
    <p>בשלב הזה יש רק שתי אפשרויות. תא עם נקודה כלשהי נפסל. תא ריק נשאר מועמד. כמות הנקודות אינה קובעת.</p>""",
    'חוקר 5 משאיר את 5 פנוי בשקף שלו. הסימון הראשון שלו הוא ב־10.',
    'חלקו את דפי הפעילות 3 עד 11, דף לכל חוקר. המשיכו לדף 4 באותה מעטפה.')
    add(2,'מכינים את השקפים', '''
    <p>כל חוקר מקבל מקום משלו בתוך כל משבצת. כך אפשר לראות את כל הדיווחים כשהשקפים מונחים זה על זה. בדף שלכם המקום מסומן במסגרת עם עיגול אחד.</p>
    <h2>דוגמה מוגדלת · השקף של חוקר 4</h2><figure>'''+example()+'''</figure>
    <ol><li>לכל דף קחו יריעה שקופה אחת. הניחו אותה על הלוח והצמידו באטבים. כתבו על השקף את מספר החוקר מעל הלוח והעתיקו את ארבעת הצלבים.</li>
    <li>התחילו בכפולה הרשומה בראש הדף. מצאו את המשבצת לפי המספר הגדול למעלה. בטוש שחור דק מלאו <b>עיגול אחד בלבד</b> בתוך המסגרת הקטנה.</li>
    <li>הוסיפו בכל פעם את מספר החוקר. בכל משבצת שאליה הגעתם עכשיו מלאו <b>עיגול אחד</b>. עצרו לפני שעוברים 100. עובדים משמאל לימין בכל שורה.</li>
    <li>הניחו לייבוש והחליפו עם חבר צוות. בדקו לפי דף בקרה 14, כולל המרחק בין הסימונים. הקפידו שהמספר שבראש השקף מתאים לדף.</li></ol>
    <div class="check">יש לצוות 9 שקפים לעבודה ועוד 9 להחלפה. אם סימנתם במקום שגוי, הוציאו את השקף, קחו יריעה נקייה וחזרו על אותו חוקר. שמרו את דפי הנייר נקיים.</div>''',
    'המספר הקטן האפור שייך לחוקר אחר. מסמנים רק בתוך העיגול שלכם.',
    'הציגו תשעה שקפים בדוקים, אחד לכל חוקר מ־2 עד 10. באישור המורה פתחו את מעטפה 3.')
    add(3,NAMES[2],"""
    <p>יש לנו תשעה שקפים. הניחו אותם על לוח 12, כותרת למעלה, ישרו את ארבעת הצלבים והדקו באטבים. התא הראשון מחוק מראש.</p>
    <h2>איך יודעים שהסינון מלא?</h2>
    <p>דמיינו מלבן ששתי צלעותיו לפחות 11. אפילו הקטן ביותר דורש 121 אריחים. לכן בכל מלבן מתאים עד 100 לפחות צלע אחת נמצאת אצל חוקרים 2 עד 10. הגבול הוא 10 כי <bdi>10 × 10 = 100</bdi>. זהו השורש הריבועי של 100.</p>
    <p>לדוגמה, 22 כבר נפסל בזכות חוקר 2. אפילו אם חוקר 11 היה מגיע, הוא רק היה מוסיף נקודה לתא שכבר נפסל.</p>
    <p>השליח יכול לשאת רק ארבע יריעות. הפעם די לדעת אם יש בתא נקודה כלשהי. כל תא שסומן בתשע היריעות חייב להישאר מסומן גם בארבע שתבחרו.</p>
    <div class="box">נסו להרים את שקף 4. כל מספר שסומן בו מתחלק גם ב־2. למשל, 20 נשאר מסומן בזכות הזוג 2 ו־10. מספר הנקודות השתנה, אבל התא עדיין מסומן.</div>
    <ol><li>החזירו את לוח 12 מתחת לשקפים. הסירו יריעה אחת בכל פעם. אם נחשף תא ריק חדש, החזירו את היריעה. המשיכו עד שנותרו ארבע.</li>
    <li>בדקו שוב על ידי החזרת היריעות שהוצאתם בזו אחר זו. אף אחת מהן לא אמורה להוסיף תא חדש. שימו אותן בצד.</li>
    <li>רשמו את מספרי ארבע היריעות שבחרתם בסדר עולה משמאל לימין. ספרו תאים ריקים מ־2 ועד 100 בלבד.</li></ol>
    <p class="fields" dir="ltr">[ &nbsp; ] &nbsp; [ &nbsp; ] &nbsp; [ &nbsp; ] &nbsp; [ &nbsp; ]</p>
    <p>מספר התאים הריקים ____________</p>""",
    'אם יש בתא נקודה אחת בלבד בכל הערמה, חייבים לשמור את היריעה שנושאת אותה.',
    'הציגו את ארבע היריעות, הקוד וספירת התאים הריקים. באישור המורה פתחו את מעטפה 4.')
    add(4,NAMES[3],"""
    <p><b>הניחו את השקפים בצד עד מעטפה 5.</b> מנעול הארכיון דורש את מספרי החותמות שיש להן מספר אי־זוגי של מחלקים. כאן צריך למצוא את <b>כל</b> המחלקים, כולל 1 והמספר עצמו.</p>
    <p>ל־22 ראינו רק נקודה אחת. עכשיו רושמים את שני הזוגות <bdi>1 × 22</bdi> וגם <bdi>2 × 11</bdi>. יש ארבעה מחלקים שונים, גם אם אין שקף של 11.</p>
    <h2>איך מוצאים את כל הזוגות פעם אחת?</h2>
    <p>חזרו לקפל בלוח הכפל. 3 על 4 ו־4 על 3 הם אותו מלבן. רשמו תמיד את הצלע הקצרה תחילה. נסו 1, 2, 3 וכך הלאה כל עוד הריבוע של הצלע אינו גדול ממספר החותמת. מעבר לכך הצלע השנייה כבר קצרה יותר והזוג נבדק בכיוון ההפוך.</p>
    <div class="check">לדוגמה, ב־16 הזוגות הם <bdi>1 × 16, 2 × 8, 4 × 4</bdi>. את 4 סופרים רק פעם אחת. יחד יש חמישה מחלקים. רק בריבוע מושלם מחלק פוגש את עצמו ולכן הספירה אי־זוגית.</div>
    <p>חלקו את החותמות בין חברי הצוות. רשמו את כל הזוגות בכל שורה, ספרו מחלקים שונים והקיפו את החותמות שבהן הספירה אי־זוגית.</p>"""+
    table('חותמת|זוגות גורמים|מחלקים שונים',[(n,) for n in SEALS],2,'seals')+
    '<p>קוד החותמות בסדר עולה __________ &nbsp; __________ &nbsp; __________</p>',
    'ב־28 התחילו ב־1 כפול 28. נסו גם 2, 3, 4 ו־5. שש בריבוע כבר גדול מ־28.',
    'הציגו זוגות, ספירות וקוד. באישור המורה פתחו את מעטפה 5 וקחו שוב את ארבע היריעות שבחרתם.')
    spaces=' '.join('<bdi>'+('□'*len(w))+'</bdi>' for w in MSG.split())
    add(5,NAMES[4],'''
    <p>השליח כבר בנמל. ארבע היריעות שבחרתם מסתירות את סודו של ארטוסתנס. כל משבצת שנשארה בלי נקודות מייצגת מספר ראשוני. לא מצאנו לו אפילו זוג אחד של גורמים הגדולים מאחת, וכבר בדקנו את כל האפשרויות.</p>
    <h2>מחליפים את המספרים באותיות</h2>
    <ol><li>החליפו את לוח ההרכבה בדף 13. הניחו עליו רק את ארבע היריעות שבחרתם, באותו כיוון ובצלבים חופפים.</li>
    <li>עברו מהפינה השמאלית העליונה <b>משמאל לימין</b>, שורה אחר שורה מלמעלה למטה. דלגו על × ועל כל תא שיש בו נקודה.</li>
    <li>כתבו את האותיות שמצאתם בעברית <b>מימין לשמאל</b>, לפי אורכי המילים. הקיפו את הכד המבוקש.</li></ol>
    <p class="fields" style="word-spacing:3mm">'''+spaces+'''</p><p>______________________________________________________</p>
    <figure>'''+pots()+'''</figure>''',
    'בדקו שהאות הראשונה מגיעה ממשבצת 2. אם חסרה אות, ודאו שהשקפים לא זזו.',
    'מסרו למורה הודעה בת 25 אותיות ובחירה בכד אחד. פענוח נכון משחרר את המגילה ומסיים את המרוץ.')
    return ''.join(pages)


def write_kit():
    (ROOM/'pdf').mkdir(parents=True,exist_ok=True)
    for i in range(1,6):
        qrcode.make(URL+str(i)).save(ROOM/f'qr-{i}.png')
    template=(ROOT/'rooms/sargel/animation.html').read_text()
    (ROOM/'animation.html').write_text(re.sub('const titles = .*?;',f'const titles = {NAMES};',
                                              template.replace('סרגל החישוב','הנפה')))
    for name,title,fn in [('students','דפי הצוות',students),('bristol','דפי הפעילות',bristol)]:
        (ROOM/f'{name}.html').write_text(page(title,fn()))


def print_kit(browser):
    page=browser.new_page(device_scale_factor=3)
    page.route('http://nafa.test/**',lambda r:r.fulfill(path=ROOM/r.request.url.split('/')[-1]))
    page.emulate_media(media='print')
    for name in ['students','bristol']:
        page.goto('http://nafa.test/'+name+'.html')
        print(name,page.locator('section').evaluate_all('''els=>els.map(e=>{
          const f=e.querySelector('footer');
          return Math.round((f?f.getBoundingClientRect().top:e.getBoundingClientRect().bottom)-
             (f?f.previousElementSibling:e.lastElementChild).getBoundingClientRect().bottom)
        })'''),flush=True)
        page.pdf(path=str(ROOM/f'pdf/nafa-{name}.pdf'),prefer_css_page_size=True,print_background=True)
    return page


def movies(p):
    # The upper close-up uses the very same SVG parts as the printed board.
    from functools import lru_cache
    import base64
    @lru_cache(maxsize=130)
    def render(markup):
        data=p.evaluate("""async markup=>{
          let img=new Image();img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(markup);
          await img.decode();let c=document.createElement('canvas');c.width=660;c.height=380;
          let ctx=c.getContext('2d');ctx.fillStyle='white';ctx.fillRect(0,0,660,380);
          ctx.drawImage(img,0,0,660,380);return c.toDataURL().split(',')[1]}""",svg(165,95,markup))
        return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')
    lessons=[
        ['סדרו מלבן של שנים עשר','סובבו אותו רבע סיבוב','החליפו שורה ועמודה','הקיפול מצמיד את שני התאים'],
        ['ארבע כפול שתיים · מתחילים בשמונה','מוסיפים ארבע ומסמנים פעם אחת','גם בריבוע מסמנים פעם אחת','כל חוקר מסמן במקום שלו'],
        ['אתרו תא מסומן','הרימו שקף אחד','חפשו סימון שנשאר','בדקו כך את כל הלוח'],
        ['מניחים את השקפים בצד','מתחילים בזוג שכולל אחת','רושמים כל זוג פעם אחת','את ארבע סופרים פעם אחת'],
        ['דוגמה בלבד · מתחילים משמאל','מדלגים על תא מסומן','מעתיקים רק מתא ריק','כותבים מימין לשמאל']]
    doc=fitz.open(ROOM/'pdf/nafa-bristol.pdf')
    font=ImageFont.truetype('DejaVuSans-Bold.ttf',32)
    for k,caps in enumerate(lessons,1):
        pg=doc[[1,4,11,1,12][k-1]]
        # Crop the actual paper. For the last scene use an isolated strip of decoys.
        clip=fitz.Rect(42,158,553,320) if k!=5 else fitz.Rect(245,413,398,465)
        pix=pg.get_pixmap(matrix=fitz.Matrix(4,4),clip=clip)
        sheet=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        sheet.thumbnail((650,254))
        output=ROOM/f'step-{k}.mp4'
        ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1000',
                             '-r','15','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','16',
                             '-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdin=subprocess.PIPE)
        for i,cap in enumerate(caps):
            for f in range(60):
                t=min(1,f/40)
                s=''
                if k==1:
                    if i<2:
                        s=at(82,47,f'<g transform="rotate({90*t*i})">'+at(-36,-12,tiles(6,2,12))+'</g>')
                    else:
                        s=at(49,4,mul(5,14))
                        x,y=(4,3) if i==2 else (3+t,4-t)
                        s+=rect(49+14*x,4+14*y,14,14,'none',PINK,1.3)
                elif k==2:
                    n=[8,12,16,20][i]
                    d=4
                    s=at(7,11,zoom(cell(n,d,show=[d] if t>.5 else []),4))
                    x,y=pos(d)
                    s+=line(112,12,7+4*x+35*(1-t),11+4*y,PINK,1.1)
                    s+=txt(122,70,f'{d} × {n//d} = {n}',10)
                elif k==3:
                    s=at(10,9,zoom(cell(40,show=[2,5,8,10]),4))
                    shift=0 if i==0 else 73*t if i==1 else 73
                    s+=at(10+shift,9,zoom(rect(0,0,18,18,'none',BLUE)+marks(4,40),4))
                    if i>=2:s+=rect(10,9,72,72,'none',PINK,1)
                elif k==4:
                    s=at(11,18,tiles(4,4,14))
                    for j,(a,b) in enumerate(pairs(16)):
                        if j<i:
                            s+=at(81+18*(1-t) if j==i-1 else 81,9+25*j,
                                  rect(0,0,64,20,CREAM)+txt(32,14,f'{a} × {b}',10))
                    if i==3:s+=txt(113,90,'1, 2, 4, 8, 16',7)
                else:
                    for j,c in enumerate('איב'):
                        s+=at(9+50*j,8,zoom(rect(0,0,18,18,CREAM)+txt(9,6,c,6)+(marks(5,40) if j==1 else ''),2.6))
                    s+=rect(9+50*min(2,max(0,i-1+t)),8,47,47,'none',PINK,1.2)
                    s+=txt(82,82,'אב' if i==3 else 'א',15)
                frame=Image.new('RGB',(720,1000),'white')
                frame.paste(render(s),(30,124))
                frame.paste(sheet,((720-sheet.width)//2,687-sheet.height//2))
                draw=ImageDraw.Draw(frame)
                draw.rectangle((0,0,720,94),fill=INK)
                draw.text((360,47),f'הנפה   /   מעטפה {k}',fill='white',font=font,anchor='mm',direction='rtl')
                draw.rectangle((0,844,720,984),fill=YELLOW)
                assert draw.textlength(cap,font=font)<700
                draw.text((360,914),cap,fill=INK,font=font,anchor='mm',direction='rtl')
                draw.rectangle((0,984,180*(i+(f+1)/60),1000),fill=PINK)
                ff.stdin.write(frame.tobytes())
        ff.stdin.close()
        assert ff.wait()==0
        render.cache_clear()
        print(output,flush=True)


def figures():
    def save(name,art):
        (ROOT/f'book/img/05-{name}.svg').write_text(art.replace('<svg ','<svg style="width:100%;height:auto;display:block" ',1))
    save('turn',svg(140,56,at(15,9,tiles(4,3,12))+txt(70,32,'↻',11)+at(88,4,tiles(3,4,12)),'סיבוב מלבן'))
    save('fold',svg(110,90,at(11,1,mul(7,11)+rect(44,33,11,11,'none',INK,1.3)+rect(33,44,11,11,'none',INK,1.3)),'לוח כפל'))
    s=''
    for i in range(6):
        s+=rect(i*27+1,2,26,30,SKY if i<2 else YELLOW if i==2 else CREAM)
        s+=txt(i*27+14,13,f'4 × {i+2}',5)+txt(i*27+14,26,4*(i+2),7)
    save('owner',svg(164,34,s+line(54.5,0,54.5,34,INK,1),'שורת ארבע'))
    save('dots',example())
    for name,n,sets in [('collect',20,[[2],[2,4],[2,4,5],[2,4,5,10]]),('loss',16,[[2,4,8],[2,8]])]:
        save(name,svg(len(sets)*21,20,''.join(at(i*21+1,1,cell(n,show=a)) for i,a in enumerate(sets)),str(n)))
    save('root',svg(110,70,at(22,2,tiles(10,10)+''.join(rect(i*6,60,6,6,YELLOW) for i in range(11))+
                           ''.join(rect(60,i*6,6,6,YELLOW) for i in range(10)))+txt(52,35,100,10),'מאה ועוד עשרים ואחת'))
    save('pots',pots())
    save('work',svg(164,72,''.join(rect(i*18+3,59-len(hits(d)),13,len(hits(d)),SKY)+
         txt(i*18+9,56-len(hits(d)),len(hits(d)),5)+txt(i*18+9,67,d,5) for i,d in enumerate(DS)),'עומס החוקרים'))
    x=y=4
    s=''
    for n in range(1,82):
        s+=at(x*9,y*9,rect(.4,.4,8.2,8.2,CREAM if n in P else 'white',INK,1 if n in P else .12)+txt(4.5,6,n,4))
        if x==y and x>=4:x+=1
        elif x>y and x+y>8:y-=1
        elif x>y and x+y<=8:x-=1
        elif x<=y and x+y<8:y+=1
        else:x+=1
    save('spiral',svg(158,83,at(39,1,s),'ספירלת אולם'))


def teacher():
    def fig(name):
        return f'<!--fig:05-{name}--><!--/fig-->'
    videos=''.join(f'<a href="animation.html?step={k}">{k} · {title}</a>' for k,title in enumerate(NAMES,1))
    key=table('חותמת|זוגות|מספר מחלקים',[(n,' · '.join(f'{a}×{b}' for a,b in pairs(n)),len(set(itertools.chain(*pairs(n))))) for n in SEALS])
    body=f'''<main><a href="../../">כל חדרי הבריחה</a> / 05
    <header>{fig('pots')}<div><b>מדריך הפעלה · ראשוניים, מחלקים וריבועים</b><h1>הנפה</h1>
    <p>שלושה כדים מחכים בנמל אלכסנדריה. כדי לזהות את הכד שבו הוחבאה המגילה, התלמידים יקפלו לוח כפל ויבנו נפה מתשע יריעות שקופות.</p>
    <b>כיתות ז׳ עד ט׳ · 3 עד 5 בצוות · כשעה בהערכה ראשונית</b></div></header>
    <nav><a href="pdf/nafa-students.pdf">דפי צוות · PDF</a><a href="pdf/nafa-bristol.pdf">לוחות וגזירה · PDF</a>
    <a href="slides.html">מצגת לכיתה</a><a href="../../book/#ch-05-nafa">פרק המורה</a>
    <a href="../../book/pdf/escape-rooms-book.pdf">הספר בשחור לבן</a></nav>
    <h2>לפני שמתחילים</h2>
    <p><b>לכל צוות הכינו 18 שקפים. 9 לעבודה ועוד 9 לגיבוי.</b> אפשר לגזור את השוליים של תשעה שמרדפים שקופים חלקים ולהפריד כל אחד לשתי יריעות. צריך טושים שחורים דקים המתאימים לפלסטיק, אטבים, מספריים ועיפרון. נסו סימון, ייבוש וקריאה מראש. אין צורך להדפיס על שקפים.</p>
    <p>הדפיסו בצד אחד על A4 בגודל 100%. שבעה <a href="students.html">דפי צוות</a> ו־14 <a href="bristol.html">דפי פעילות</a>. רק פעילות 1 על בריסטול, 2 על נייר דק לקיפול והיתר על נייר לבן. בדקו את קו 100 המ״מ. הלוחות ברוחב 18 ס״מ. שמרו שוליים לצלבים.</p>
    <p>אם יש שגיאת סימון, הרחיקו את השקף הפסול ושחזרו רק את יריעת החוקר המתאים. אם הערמה כהה, בדקו שלשות וסמנו כל תא שנפסל. לפענוח אפשר לסמן על עותק נוסף של לוח 12 את כל התאים שנפסלו, יריעה אחת בכל פעם.</p>
    <h2>שתי משימות עם כללים שונים</h2>{fig('dots')}
    <p><b>ניפוי בשקפים.</b> כל חוקר מתחיל בכפולה השנייה ומוסיף נקודה אחת לכל כפולה. חוקר 4 מסמן 8, 12, 16 וכן הלאה. ב־20 חוקר 5 מוסיף נקודה במקום של 5. די בסימון אחד כדי לפסול תא.</p>
    <p><b>חותמות על נייר.</b> הרחיקו את השקפים. מצאו את כל זוגות הגורמים כולל 1 והמספר עצמו. ב־22 הופיעה נקודה אחת בלבד, אך יש ארבעה מחלקים. רשמו כל זוג פעם אחת וספרו כל מחלק שונה פעם אחת.</p>
    {fig('fold')}<p>למה מספיק לחפש עד השורש? בקיפול רואים ששתי הצלעות מחליפות תפקידים. אם ממשיכים אחרי השורש, הצלע השנייה קצרה יותר. בזוג שווה שנמצא על הקפל יש מחלק יחיד.</p>
    <h2>חלוקה לחמש מעטפות</h2>
    <p>תנו דף צוות 1 בנפרד. הקרינו את שקופית הפתיחה בלבד. השאר מיועד לשיחה אחרי המרוץ. אשרו מעבר לפי תוצרים בלבד.</p>
    <ol><li><b>המלבן הכפול · 10 דקות.</b> צוות 2, פעילות 1 ו־2. ודאו שהטבלה מלאה והלוח מקופל. רמז למתקשים הוא לסובב מלבן שכבר בנו.</li>
    <li><b>חוקרים · 20 דקות.</b> צוות 3 ו־4, פעילות 3 עד 11 ודף בקרה 14. תשע יריעות ועוד תשע רזרביות. בצוות של שלושה, אחד יכין את שקף 2, השני את 3 ו־4 והשלישי את 5 עד 10. בודק אחר מאשר כל שקף לפי שורות ומרווחים.</li>
    <li><b>השליח · 8 דקות.</b> צוות 5 ולוח 12. אשרו ארבע יריעות, קוד וספירת תאים ריקים. בדקו איזה תא נחשף בהסרת כל יריעה.</li>
    <li><b>חותמות · 10 דקות.</b> צוות 6 ולוח הקיפול מהפתיחה. שמרו את השקפים בצד. דרשו טבלה של זוגות, מספר מחלקים שונים בכל שורה וקוד חותמות.</li>
    <li><b>מגילה · 7 דקות.</b> צוות 7 ולוח 13. קוראים תאים משמאל וכותבים עברית מימין. הניצחון דורש מסר מדויק וכד מסומן בדף.</li></ol>
    <h2>הדגמות שקטות לפי מעטפה</h2><div class="films">{videos}</div>
    <details><summary>למורה בלבד · מפתח מלא ובקרת שקפים</summary>
    <p>1 · עבור 8 מתקבל 2×4, עבור 11 ו־13 אין, עבור 12 מתקבלים 2×6 וגם 3×4 ועבור 16 מתקבלים 2×8 וגם 4×4.</p>
    <p>2 · עשר העמודות האחרונות מונות תאים מסומנים בכל שורה של לוח החוקר. גללו לצדדים לפי הצורך.</p><div style="overflow:auto">{control()}</div>
    <p>3 · קוד 2357. נותרו 25 תאים ריקים אחרי החרגת 1.</p><p dir="ltr">{', '.join(map(str,P))}</p>
    <p>4 · חותמות 25, 36, 49 בסדר עולה.</p><div style="overflow:auto">{key}</div>
    <p>5 · ״{MSG}״. הכד האמצעי.</p></details>
    <h2>אחרי המרוץ</h2>{fig('loss')}
    <p>מה השתנה כשחוקר 4 לקח את היריעה שלו? 16 עדיין פריק. כמה מחלקים יש לו אם מחזירים גם את 1 ואת 16 עצמו? נסו שוב עם 22 והראו מי חסר בשקפים.</p>
    <a href="../../book/#sources-05-nafa">מקורות וקריאה נוספת</a></main>'''
    (ROOM/'index.html').write_text(page('מדריך הפעלה',body,'teacher.css'))
    slides=[
    ('הסוד של אלכסנדריה','pots','השליח בדרך לנמל. מאה אותיות, שלושה כדים ומגילה אחת. פתחו את מעטפה 1.','קראו את סיפור הפתיחה. עצרו כאן עד סוף המשחק.'),
    ('שתי הזמנות לאותה קופסה','turn','שלוש שורות של ארבע עוגיות. ארבע שורות של שלוש.','סובבו את אחד המלבנים.','כמה גדלים של קופסאות דרושים?'),
    ('המראה של לוח הכפל','fold','בכל תא מחכה מכפלה. קפלו את הלוח מהכותרת לפינה הנגדית.','הבחינו בין זוג הפוך לזוג אחר שנותן אותה מכפלה.','האם כל התאים שבהם כתוב 12 נפגשים?'),
    ('היכן מתחיל הסימון?', 'dots','חוקר 4 בונה מלבן ברוחב ארבע. כל שורה נוספת מוסיפה ארבעה אריחים.','שורה אחת אפשר לבנות גם למספר ראשוני.','למה משאירים את 4 פנוי בשקף הזה?'),
    ('מה מדווח כל חוקר?', 'collect','חוקרים שונים מסמנים באותו תא, כל אחד במקום משלו.','חפשו את המחלקים של 20 על הלוח.','כמה דיווחים מספיקים כדי לפסול את התא?'),
    ('מעבר לגבול','root','הגדילו ריבוע של עשר על עשר בשורה ובטור.','ספרו גם את הפינה.','מתי נצטרך את חוקר 11?'),
    ('עבודה במקביל','work','כל עמודה מונה תאים של חוקר אחד.','נסו לחלק עבודה לפי כמות התאים.','איך תחלקו את העבודה לשלושה אנשים?'),
    ('מה אפשר להשאיר בבית?','loss','אותו מספר. משמאל הספירה המלאה. מימין הורדנו יריעה.','שאלו איזה מידע שרד את הצמצום.','האם עדיין אפשר לדעת שהמספר פריק?'),
    ('עכשיו סופרים מחלקים','owner','השקפים בצד. בזוג 4 ו־4 אותו מחלק מופיע פעמיים. ברשימה שלנו הוא נספר פעם אחת.','בקשו לרשום את כל המחלקים של 16 כולל 1 והמספר עצמו.','באילו מלבנים הצלעות שוות?'),
    ('לוח שהפך לספירלה','spiral','מתחילים במרכז ומתקדמים ימינה ואז למעלה. הראשוניים מוקפים בקו עבה.','חפשו אלכסונים ואז נסו למצוא להם יוצאי דופן.','האם כל קו שזיהיתם נמשך תמיד?'),
    ('מי היה ארטוסתנס?','pots','הוא עמד בראש הספרייה באלכסנדריה. כדי להעריך את היקף כדור הארץ השווה צללים בשני מקומות.','הכדים הם חלק מהסיפור שהמצאנו. הסבירו את הנחת הקרניים המקבילות.','איזה מידע אפשר לקבל מצל?')]
    s='<div class="deck" data-title="הנפה · אלכסנדריה">'
    for i,(title,name,body,note,*q) in enumerate(slides):
        question=f'<div class="q">{q[0]}</div>' if q else ''
        s+=f'''<section class="slide"><div class="kicker">{"שיחה אחרי המרוץ" if i else "חדר 05 · פתיחה"}</div><h2>{title}</h2>
<div class="two"><p>{body}</p><div class="art">{fig(name)}</div></div>{question}
<aside class="notes">{note}</aside></section>'''
    s+='''<section class="slide"><h2>מקורות להמשך</h2><ul><li>MacTutor · חייו של ארטוסתנס ומדידת היקף הארץ</li><li>Wolfram MathWorld · הנפה, ראשוניים, ריבועים וספירלת אולם</li><li>CP-Algorithms · חיסכון בזיכרון ונפה מקוטעת</li></ul>
<p><a href="../../book/#sources-05-nafa">לכל המקורות בפרק המורה</a></p><aside class="notes">אפשר לחזור לניסוי הדלתות המופיע בפרק.</aside></section></div>
<div class="help">חצים לדפדוף · N להערות · F למסך מלא</div><script src="../../assets/deck.js"></script>'''
    (ROOM/'slides.html').write_text(page('מצגת לכיתה',s,'../../assets/deck.css'))


def verify():
    mm=72/25.4
    for part,steps in [('students',[0,1,2,2,3,4,5]),('bristol',[0]*14)]:
        doc=fitz.open(ROOM/f'pdf/nafa-{part}.pdf')
        assert len(doc)==len(steps)
        for pg,k in zip(doc,steps):
            assert abs(pg.rect.width/mm-210)<1 and abs(pg.rect.height/mm-297)<1
            pix=pg.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY)
            pic=Image.frombytes('L',(pix.width,pix.height),pix.samples)
            x,y,r,b=pic.point(lambda v:255 if v<220 else 0).getbbox()
            assert min(x,y,pic.width-r,pic.height-b)>18
            if k:assert [z.text for z in zxingcpp.read_barcodes(pic)]==[URL+str(k)]
    def read(pg):
        result={}
        for x,y,r,b,v,*_ in pg.get_text('words'):
            j,i=round(((x+r)/2/mm-24)/18),round((y/mm-56.3)/18)
            if 0<=i<10 and 0<=j<10 and abs(y/mm-56.3-i*18)<.8:
                assert abs((x+r)/2/mm-24-j*18)<.65
                result[10*i+j+1]=v
        assert len(result)==100,len(result)
        return result
    assert list(read(doc[11]).values())==list(map(str,NS))
    letters=read(doc[12])
    rows=[int(w[4]) for w in doc[13].get_text('words') if w[4].isdigit()]
    idx=next(i for i in range(len(rows)) if rows[i:i+3]==[2,4,100])
    masks={}
    for d in DS:
        printed=read(doc[d])
        assert all(int(v)==n for n,v in printed.items())
        boxes=[a['rect'] for a in doc[d].get_drawings() if abs(a['rect'].width/mm-5.7)<.1 and abs(a['rect'].height/mm-3.9)<.1]
        assert len(boxes)==99
        for n,box in enumerate(boxes,2):
            x,y=pos(d)
            assert abs((box.x0+box.x1)/2/mm-15-x-18*((n-1)%10))<.55
            assert abs((box.y0+box.y1)/2/mm-56-y-18*((n-1)//10))<.55
        k,first,last,count,stride,*per_row=rows[idx:idx+15]
        idx+=15
        assert k==d and first==2*d
        nums=[int(v) for v in printed.values() if int(v)>=first and int(v)%d==0]
        assert nums[-1]==last and len(nums)==count and stride==d
        assert [sum((v-1)//10==i for v in nums) for i in range(10)]==per_row
        masks[d]=set(nums)
    for n in range(2,101):
        assert {k for k in DS if n in masks[k]}=={k for k in DS if k<n and n%k==0}
        factors=[a for pair in pairs(n) for a in pair]
        assert set(factors)=={a for a in NS if n%a==0}
        assert len(set(factors))%2==int(math.isqrt(n)**2==n)
    assert [n for n in SEALS if len({v for pair in pairs(n) for v in pair})%2]==[25,36,49]
    cover=set.union(*masks.values())
    possible=[a for a in itertools.combinations(DS,4) if set.union(*(masks[d] for d in a))==cover]
    assert possible==[(2,3,5,7)]
    message=''.join(letters[n] for n in range(2,101) if n not in cover)
    assert message==MSG.replace(' ',''),message
    for k in range(1,6):
        result=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,nb_frames','-of','csv=p=0',ROOM/f'step-{k}.mp4'])
        assert result.strip()==b'h264,240'
    print('21 A4 pages, 6 QR, 891 printed positions, 126 combinations, 5 silent MP4 verified',message)


if __name__=='__main__':
    if '--check' not in sys.argv:
        write_kit()
        figures()
        teacher()
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
            p=print_kit(browser)
            if '--print-only' not in sys.argv:
                movies(p)
            browser.close()
        subprocess.run([sys.executable,str(ROOT/'scripts/build_book.py')],check=True)
    verify()
