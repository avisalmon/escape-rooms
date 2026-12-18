"""Build the Shidur print kit and silent MP4s from the actual HTML worksheets."""
from pathlib import Path
import io
import shutil
import subprocess
import sys

import fitz
import qrcode
import zxingcpp
from PIL import Image, ImageDraw, ImageFont, ImageOps
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'rooms/shidur'
URL = 'https://avisalmon.github.io/escape-rooms/rooms/shidur/animation.html?step='
STREAM = '111011011110111011001100110111001110110111010001110111011101011100100001'


def build(browser):
    for i in range(1, 6):
        qrcode.make(URL + str(i)).save(ROOT / f'qr-{i}.png')
    pages = []
    for name, count in [('students', 6), ('bristol', 4)]:
        page = browser.new_page(device_scale_factor=3)
        pages.append(page)
        page.emulate_media(media='print')
        page.route('http://worksheet.test/*', lambda route: route.fulfill(path=ROOT / route.request.url.split('/')[-1]))
        page.goto(f'http://worksheet.test/{name}.html')
        pdf = ROOT / f'pdf/shidur-{name}.pdf'
        page.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True)
        doc = fitz.open(pdf)
        print(name, len(doc), page.locator('section').evaluate_all(
            'els=>els.map(e=>[e.offsetHeight,...Array.from(e.querySelectorAll(".qr,.gate"),a=>a.offsetTop+a.offsetHeight)])'))
        assert len(doc) == count
        for i, sheet in enumerate(doc):
            assert abs(sheet.rect.width - (595 if count == 6 else 842)) < 2
            if count == 6 and i:
                pix = sheet.get_pixmap(dpi=180, colorspace=fitz.csGRAY)
                codes = zxingcpp.read_barcodes(Image.frombytes('L', (pix.width,pix.height), pix.samples))
                assert [c.text for c in codes] == [URL + str(i)], i
    r = page.evaluate('ROOM')
    assert ''.join(map(str,r['stream'])) == STREAM
    bits = r['received']
    odd = lambda rows: [i for i,row in enumerate(rows) if sum(row)%2]
    assert odd(bits) == [3] and odd(zip(*bits)) == [5]
    bits[3][5] ^= 1
    assert not odd(bits) and not odd(zip(*bits))
    nums = [int(''.join(map(str,row[:7])),2) for row in bits[:8]]
    cipher = ''.join(r['HEB'][n-96] for n in nums)
    assert nums == r['codes'] and cipher == 'צקזלצטמכ'
    assert ''.join(r['WHEEL'][r['WHEEL'].index(c)-r['KEY']] for c in cipher) == 'כל הכבוד'
    widths = [page.locator(s).first.bounding_box()['width'] for s in ['.slot','#st1']]
    print(widths)
    assert max(abs(w-77.55*96/25.4) for w in widths)<1
    return pages


def movies(student, card):
    # Work in the printed layout. Keep the bounding boxes of the original
    # cells so the moving outlines follow changes to the worksheet CSS.
    def capture(page, selector, marks=()):
        node = page.locator(selector).first
        im = Image.open(io.BytesIO(node.screenshot())).convert('RGB')
        box = node.bounding_box()
        im.thumbnail((648, 630), Image.Resampling.LANCZOS)
        x, y = (720-im.width)//2, (920-im.height)//2
        regions = []
        for mark in marks:
            b = page.locator(mark).first.bounding_box()
            regions.append(tuple(round(offset+(b[k]-box[k]+delta)*size/box[dim])
                                 for delta_pair in [(0,0),(b['width'],b['height'])]
                                 for k,dim,size,offset,delta in zip(('x','y'),('width','height'),
                                     im.size,(x,y),delta_pair)))
        return im, (x,y), regions

    tape = capture(card,'#segments',['.seg:nth-child(%d) .bits'%i for i in range(1,4)])
    card.add_style_tag(content='#board{width:fit-content}')
    board = capture(card,'#board',['.slot'])
    parity = capture(student,'#parityDemo > div',[
        '#parityDemo > div > div:nth-child(2) .bits',
        '#parityDemo .bit:nth-child(3)', '#parityDemo > div > div:nth-child(2) .bit:nth-child(3)'])
    example = capture(student,'#binDemo > div',[
        '#binDemo .bit:nth-child(%d)'%i for i in (8,4,5,7)])
    table = capture(student,'#ascii',['#ascii .heb'])
    student.add_style_tag(content='#ascii{columns:1;width:35mm} #ascii>*:not(.heb),#ascii .heb:nth-last-child(-n+21){display:none}')
    detail = capture(student,'#ascii',['#ascii .heb span','#ascii .heb b'])
    outer = capture(card,'#outer svg')
    inner = capture(card,'#inner svg')[0].resize((460,460))
    mask = Image.new('L',inner.size)
    ImageDraw.Draw(mask).ellipse((5,5,455,455),fill=255)
    # Four beats per video. Use a practice key so the real one stays hidden.
    scenes = [
        [(tape,'חברו את החלקים לפי הסדר',0),(tape,'ספרו שמונה משמאל','count'),
         (board,'הדביקו בכתובת 0','paste'),(board,'מלאו עד כתובת 8','rows')],
        [(parity,'בדוגמה יש שורה עם שחור אחד',0),(parity,'מצאו גם טור אי־זוגי','column'),
         (parity,'הפכו את הביט במפגש','flip'),(parity,'בדקו שוב את כל הזוגות','fixed')],
        [(example,'דלגו על ביט הבדיקה',0),(example,'חפשו שחור מתחת למספר',1),
         (example,'הוסיפו רק ערכים של שחור','sum'),(example,'רשמו את הסכום בטבלה','result')],
        [(table,'חפשו בטבלה את הקוד',0),(detail,'לדוגמה, מצאו את 96',0),
         (detail,'קראו את האות לידו',1),(detail,'כתבו לפי הסדר מכתובת 0','letter')],
        [(outer,'חברו את המרכזים בסיכה','join'),(outer,'לדוגמה, נבחר מפתח 2','rotate'),
         (outer,'כוונו את א מול 2','focus'),(outer,'בחוץ ג, בפנים א','read')]]
    font = ImageFont.truetype('DejaVuSans-Bold.ttf',36)
    pink = '#ea1479'
    for step, beats in enumerate(scenes,1):
        out = ROOT / f'step-{step}.mp4'
        print(out,flush=True)
        proc = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo',
            '-pix_fmt','rgb24','-s','720x1000','-r','15','-i','-','-an','-c:v','libx264',
            '-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],
            stdin=subprocess.PIPE)
        for beat, ((im,pos,boxes),title,action) in enumerate(beats):
            for frame in range(60):
                t = min(1,frame/40)
                t = t*t*(3-2*t)
                canvas = Image.new('RGB',(720,1000),'white')
                d = ImageDraw.Draw(canvas)
                def label(y,text,color='#111'):
                    assert d.textlength(text,font=font)<708, text
                    d.text((360,y),text,font=font,fill=color,anchor='mm',direction="ltr" if text.startswith("8 +") else "rtl")
                def ring(rect, progress=1):
                    l,u,r,b = rect
                    pad = 5 + round(16*(1-progress))
                    d.rounded_rectangle((l-pad,u-pad,r+pad,b+pad),9,outline=pink,width=5)
                d.rectangle((0,0,720,96),fill='#111')
                label(48,f'שידור שבור   /   מעטפה {step}','white')
                canvas.paste(im,pos)
                if isinstance(action,int):
                    ring(boxes[action],t)
                elif action=='count':
                    l,u,r,b = boxes[0]
                    n = 1+int(7*t)
                    ring((l,u,l+(r-l)*n/26,b))
                    label(760,str(n))
                elif action in ('paste','rows'):
                    l,u,r,b = boxes[0]
                    a,c,e,f = tape[2][0]
                    strip = tape[0].crop((a-tape[1][0],c-tape[1][1],
                                         round(a+(e-a)*8/26)-tape[1][0],f-tape[1][1]))
                    canvas.paste(strip.resize((r-l,b-u)),(l,round(u-100*(1-t)) if action=='paste' else u))
                    if action=='rows':
                        dy = round(8*t*(b-u))
                        ring((l,u+dy,r,b+dy))
                elif action=='column':
                    l,u,r,b = boxes[1]
                    ring((l,u,r,u+(b-u)*(1+3*t)))
                elif action in ('flip','fixed'):
                    l,u,r,b = boxes[2]
                    if action=='fixed' or t>.5:
                        d.rectangle((l+3,u+3,r-3,b-3),fill='white')
                        d.rectangle((l+10,u+10,r-10,b-10),fill='black')
                        # Hide the old counts and crosses after the correction.
                        x,y=pos
                        d.rectangle((x,y,boxes[0][0]-2,y+im.height),fill='white')
                        d.rectangle((x,u+3*(b-u)+1,x+im.width,y+im.height),fill='white')
                    ring(boxes[2],t)
                elif action in ('sum','result'):
                    for rect in boxes[1:4 if action=='result' else 2+int(t*2)]:
                        ring(rect,t)
                    label(670,'8 + 4 + 1 = 13' if action=='result' else '8 + 4 + 1')
                elif action=='letter':
                    ring((boxes[1][0],boxes[0][1],boxes[0][2],boxes[0][3]),t)
                    label(795,'הקוד 96 מייצג את א')
                else:
                    angle = -720/23*(0 if action=='join' else t if action=='rotate' else 1)
                    canvas.paste(inner.rotate(angle,Image.Resampling.BICUBIC),
                                 (130,230+round(140*(1-t)) if action=='join' else 230),mask)
                    if action in ('focus','read'):
                        ring((430,185,549,334),t)
                d.rectangle((0,849,720,952),fill='#ffe800')
                label(900,title)
                d.rectangle((0,952,round(720*(beat+(frame+1)/60)/4),965),fill=pink)
                proc.stdin.write(canvas.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(out)


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        pages = build(browser)
        if '--print-only' not in sys.argv:
            movies(*pages)
        browser.close()
