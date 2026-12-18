"""Independent checks of the distributed PDF puzzles, QR targets and MP4s."""
import json
import math
from pathlib import Path
import re
import subprocess

import fitz
from PIL import Image
import zxingcpp

ROOT = Path(__file__).resolve().parents[1]
MM = 72 / 25.4


def check_print(room, pages, bristol_count):
    folder = ROOT / 'rooms' / room
    student, card = [fitz.open(folder / 'pdf' / f'{room}-{part}.pdf')
                     for part in ('students', 'bristol')]
    assert len(student) == len(pages) and len(card) == bristol_count
    for doc, dims in [(student, (210, 297)), (card, (297, 210))]:
        for p in doc:
            assert all(abs(pt / MM - n) < .5 for pt, n in zip(p.rect.br, dims))
            assert all(5 * MM < x < p.rect.width - 5 * MM
                       for w in p.get_text('words') for x in (w[0], w[2]))
    for p, step in zip(student, pages):
        if not step:
            continue
        pix = p.get_pixmap(dpi=180, colorspace=fitz.csGRAY)
        img = Image.frombytes('L', (pix.width, pix.height), pix.samples)
        expected = f'https://avisalmon.github.io/escape-rooms/rooms/{room}/animation.html?step={step}'
        assert [c.text for c in zxingcpp.read_barcodes(img)] == [expected]
        assert expected in [link.get('uri') for link in p.get_links()]
    for step in range(1, 6):
        streams = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-show_streams', '-of', 'json',
            str(folder / f'step-{step}.mp4')]))['streams']
        assert len(streams) == 1 and streams[0]['codec_name'] == 'h264'
        assert int(streams[0]['nb_frames']) == 240
    return student, card


def shidur():
    student, card = check_print('shidur', [0, 1, 2, 3, 4, 5], 4)
    # Sample printed ink at the centres of the 72 cells, ignoring the stencils.
    page = card[0]
    raster = page.get_pixmap(colorspace=fitz.csGRAY)
    cells = sorted((round(r.y0), round((r.x0+r.x1)/2), round((r.y0+r.y1)/2))
                   for d in page.get_drawings() if d['type'] == 's'
                   for r in [d['rect']] if 26 < r.width < 30 and 26 < r.height < 30)
    bits = [int(raster.pixel(x,y)[0] < 128) for _,x,y in cells[:72]]
    assert ''.join(map(str,bits)) == '111011011110111011001100110111001110110111010001110111011101011100100001'
    words = [bits[i:i+8] for i in range(0,72,8)]
    def failures(rows):
        return [i for i,row in enumerate(rows) if sum(row)%2]
    assert failures(words) == [3] and failures(zip(*words)) == [5]
    words[3][5] ^= 1
    assert not failures(words) and not failures(zip(*words))
    table = dict(re.findall(r'(\d+)\s*([א-ת])', student[4].get_text().split('עברית\n')[-1]))
    cipher = ''.join(table[str(int(''.join(map(str,w[:7])),2))] for w in words[:8])
    assert cipher == 'צקזלצטמכ'
    outer = re.findall(r'^([א-ת]|רווח)\n\d+$',card[1].get_text(),re.M)
    inner = card[2].get_text().splitlines()[:23]
    assert outer == inner and len(inner) == 23
    assert ''.join(inner[outer.index(c)-7] for c in cipher).replace('רווח',' ') == 'כל הכבוד'
    print('Shidur: printed tape, parity, character table and both wheels OK')


def sargel():
    student, card = check_print('sargel', [0,1,2,2,3,4,5,0],1)
    paths = [d['rect'] for d in card[0].get_drawings()]
    assert any(abs(p.width/MM-100)<.1 and p.height==0 for p in paths)
    marks = [n/100 for n in range(100,1001) if n%(2 if n<200 else 5 if n<400 else 10)==0]
    for low,high in [(70,110),(390,430)]:
        ticks = sorted(p.x0 for p in paths if p.width==0 and low<p.y0<high)
        assert len(ticks)==len(marks)
        assert max(abs((x-ticks[0])/MM - 250*math.log10(v)) for x,v in zip(ticks,marks)) < .1
    def solve(text):
        for a,op,b in re.findall(r'([\d.]+) ([×÷]) ([\d.]+)',text):
            yield float(a)*float(b) if op=='×' else float(a)/float(b)
    password = ''
    for n in [4,5]:
        questions,bank = student[n].get_text().split('תרגיל\n')[-1].split('הבנק\n')
        answers = [(float(x.replace(',','')),c) for x,c in re.findall(
            r'([\d.,]+)\s*([א-ת])',bank.split('רמז')[0])]
        for value in solve(questions):
            password += min(answers,key=lambda pair:abs(pair[0]-value))[1]
    assert password=='לוגריתם',password
    code = ''.join(str(round(v)) for v in solve(student[6].get_text()))
    assert code=='4729',code
    print('Sargel: calibration, both scales, printed banks and ignition OK')


if __name__ == '__main__':
    shidur()
    sargel()
    book = fitz.open(ROOT / 'book/pdf/escape-rooms-book.pdf')
    assert all(len(p.get_text().strip()) > 10 for p in book)
    print(len(book),'book pages, 11 QR links and 10 silent videos OK')
