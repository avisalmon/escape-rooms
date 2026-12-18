"""Rebuild the slide-rule worksheets and animate the actual printed C/D strips."""
import io
import math
from pathlib import Path
import shutil
import subprocess
import sys

import fitz
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
import qrcode
import zxingcpp

ROOT = Path(__file__).resolve().parents[1] / 'rooms/sargel'
BASE = 'https://avisalmon.github.io/escape-rooms/rooms/sargel/animation.html?step='


def build(browser):
    for i in range(1, 6):
        qrcode.make(BASE + str(i)).save(ROOT / f'qr-{i}.png')
    pages = []
    for name, count in [('students', 8), ('bristol', 1)]:
        page = browser.new_page(device_scale_factor=3)
        pages.append(page)
        page.route('http://worksheet.test/*', lambda route: route.fulfill(path=ROOT / route.request.url.split('/')[-1]))
        page.emulate_media(media='print')
        page.goto(f'http://worksheet.test/{name}.html')
        file = ROOT / f'pdf/sargel-{name}.pdf'
        page.pdf(path=str(file), prefer_css_page_size=True, print_background=True)
        doc = fitz.open(file)
        heights = page.locator('section').evaluate_all('''els=>els.map(e=>[e.offsetHeight,
            ...Array.from(e.querySelectorAll(".gate,.foot"),a=>a.offsetTop+(a.matches(".gate")?a.offsetHeight:0))])''')
        print(name,len(doc),heights,flush=True)
        assert len(doc)==count
        for i,sheet in enumerate(doc):
            assert abs(sheet.rect.width-(595 if count==8 else 842))<2
            if count==8 and 1<=i<=6:
                assert heights[i][1] < heights[i][2]
                pix=sheet.get_pixmap(dpi=180, colorspace=fitz.csGRAY)
                codes=zxingcpp.read_barcodes(Image.frombytes('L',(pix.width,pix.height),pix.samples))
                assert [c.text for c in codes]==[BASE+str([1,2,2,3,4,5][i-1])],i
    r=page.evaluate('ROOM')
    letters=''
    for n in (3,4):
        for ex in r[f'STAGE{n}']:
            value=ex['a']*ex['b'] if ex['op']=='×' else ex['a']/ex['b']
            letters+=min(r[f'BANK{n}'],key=lambda pair:abs(pair[0]-value))[1]
    assert letters==r['PASSWORD']=='לוגריתם' and r['CODE']=='4729'
    return pages



def movies(student, card):
    def capture(page, selector):
        return Image.open(io.BytesIO(page.locator(selector).screenshot())).convert('RGB')

    sheet = capture(card, '#rule')
    side = capture(student, '#sideView')
    # Read both moving parts from their exact millimetre bounds in bristol.html.
    def crop(y,h):
        return sheet.crop((round(3.5*sheet.width/277), round(y*sheet.height/172),
                           round(273.5*sheet.width/277), round((y+h)*sheet.height/172)))
    body, tongue = crop(6,20), crop(110,17.5)
    side.thumbnail((620,420))
    kit=sheet.copy()
    kit.thumbnail((670,490))
    student.evaluate("""() => {
        const t=document.querySelector('#t5');
        t.querySelectorAll('tr:not(:first-child)').forEach(row=>row.remove());
        const row=t.insertRow();
        const cell=row.insertCell();
        cell.colSpan=8;
        cell.style.cssText='font-size:28px;padding:28px;text-align:right';
        cell.textContent='תרגול: 13 ליטר דלק, 3 ליטר בדקה. לכמה דקות יספיק הדלק?';
    }""")
    practice=capture(student,'#t5')
    practice.thumbnail((650,310))
    # Each beat animates C relative to D. Ratio = number under the C index.
    lessons=[
        ['גזרו גוף ולשון בקו המקווקו','קיפול ראשון לאחור','קפלו קדימה ליצירת חלון','החליקו ובדקו יישור בשני הקצוות'],
        ['התחילו כשהשנתות חופפות','הזיזו את 1 מול 2','מה עומד מתחת ל־3 בלשון?','מדדו על הגוף והשוו מרחקים'],
        ['נסו להציב 1 מול 4','היכן המספר 5 בלשון?','החליפו קצה והציבו 10 מול 4','קראו מתחת ל־5 ובדקו באומדן'],
        ['תרגול חילוק של שש בשלוש','הציבו 3 בלשון מול 6 בגוף','קראו מתחת ל־1 של הלשון','ומה אם נחלק שישים בשלוש?'],
        ['תרגול נפרד מכרטיס ההצתה','חלקו כמות בקצב לדקה','בדקו יחידות לפני העיגול','עגלו רק בסוף לספרה אחת']]
    font=ImageFont.truetype('DejaVuSans-Bold.ttf',34)
    pink='#d60768'
    for step,titles in enumerate(lessons,1):
        out=ROOT/f'step-{step}.mp4'
        print(out,flush=True)
        proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
            '-s','720x1000','-r','15','-i','-','-an','-c:v','libx264','-crf','16','-preset','veryfast',
            '-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
        for beat,title in enumerate(titles):
            for frame in range(60):
                t=min(1,frame/40)
                t=t*t*(3-2*t)
                im=Image.new('RGB',(720,1000),'white')
                d=ImageDraw.Draw(im)
                def label(y,msg,color='#111',direction='rtl'):
                    assert d.textlength(msg,font=font)<700,msg
                    d.text((360,y),msg,anchor='mm',font=font,fill=color,direction=direction)
                d.rectangle((0,0,720,96),fill='#111')
                label(48,f'סרגל החישוב   /   מעטפה {step}','white')
                if step==1 and beat<3:
                    pic=kit if beat==0 else side
                    x,y=(720-pic.width)//2,450-pic.height//2
                    im.paste(pic,(x,y))
                    if beat==0:
                        for top,bottom in [(6,88),(98,146.5)]:
                            d.rectangle((x+6,y+top*pic.height/172,x+7+(pic.width-14)*t,
                                         y+bottom*pic.height/172),outline=pink,width=4)
                    else:
                        cx=x+pic.width*48/116
                        cy=450+(26 if beat==1 else -26)*pic.width/116
                        radius=48-20*t
                        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=pink,width=5)
                elif step==5:
                    im.paste(practice,((720-practice.width)//2,220))
                    for j,msg in enumerate(['13 ÷ 3 ≈ 4.33','התוצאה בדקות','4.33 ≈ 4']):
                        if j<beat:
                            label(530+90*j+round(22*(1-t) if j==beat-1 else 0),msg,
                                  pink if j==beat-1 else '#111','rtl' if j==1 else 'ltr')
                else:
                    shift={1:[0,0,0,500*(1-t)],2:[0,math.log10(2)*t,math.log10(2),math.log10(2)*(1-t)],
                           3:[math.log10(4)*t,math.log10(4),math.log10(4)-t,math.log10(.4)],
                           4:[0,math.log10(2)*t,math.log10(2),math.log10(2)]}[step][beat]
                    # Magnify the reading region while keeping the exact scale ratio.
                    target={1:1,2:6,3:2,4:2}[step]
                    zoom=t if beat==2 and step in (2,4) or beat==3 and step==3 else 0
                    if step==4 and beat==3: zoom=1
                    if step==2 and beat==3: zoom=0
                    unit=2.4+3.4*zoom
                    start=60*(1-zoom)+(360-250*unit*math.log10(target))*zoom
                    seam=460
                    delta=shift if step==1 else shift*250*unit
                    for pic,dx,h,up in [(body,0,20,False),(tongue,delta,17.5,True)]:
                        size=(round(270*unit),round(h*unit))
                        im.paste(pic.resize(size,Image.Resampling.BILINEAR),
                                 (round(start-10*unit+dx),seam-size[1] if up else seam))
                    def pointer(v):
                        x=start+250*unit*math.log10(v)
                        d.line((x,seam-24*unit,x,seam+24*unit),fill=pink,width=3)
                    if step==1: pointer(1);pointer(10)
                    if step==2:
                        if beat==1: pointer(2)
                        if beat==2: pointer(6)
                        if beat==3:
                            for k in range(3):
                                x=start+250*unit*math.log10(2)*k
                                d.line((x,575,x+250*unit*math.log10(2)*t,575),fill=pink,width=6)
                                d.line((x,565,x,585),fill='black',width=4)
                            label(700,'1     2     4     8',direction='ltr')
                    if step==3:
                        pointer(2 if beat==3 else 4)
                        label(240,'4 × 5 = ?' if beat<3 else '4 × 5 = 20',direction='ltr')
                        if beat==1: d.line((540,345,540+160*t,345),fill=pink,width=6)
                    if step==4:
                        pointer(6 if beat<2 else 2)
                        label(240,['6 ÷ 3','6 ÷ 3','6 ÷ 3 = 2','60 ÷ 3 = ?'][beat],direction='ltr')
                d.rectangle((0,845,720,952),fill='#ffe800')
                label(900,title)
                d.rectangle((0,952,round(720*(beat+(frame+1)/60)/4),965),fill=pink)
                proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError(out)


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        pages=build(browser)
        if '--print-only' not in sys.argv:
            movies(*pages)
        browser.close()
