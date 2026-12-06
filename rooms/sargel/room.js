/* Room data for "סרגל החישוב". Everything printed on the three parts
   (teacher page, student pages, bristol sheet) is computed from here,
   so the parts always agree with each other. Lengths are in millimetres. */
(function () {
  const LEN = 250;                       // length of the C and D scales, 1 to 10
  const pos = (v) => LEN * Math.log10(v); // distance of v from the 1

  // Stage 3: multiplication. Answers between 1 and 100. One falls off the end.
  const STAGE3 = [
    { a: 1.6, op: '×', b: 4.5, letter: 'ל' },
    { a: 2.4, op: '×', b: 3.5, letter: 'ו' },
    { a: 3.5, op: '×', b: 4.2, letter: 'ג' },
  ];
  // Stage 4: the decimal point, and division.
  const STAGE4 = [
    { a: 23, op: '×', b: 41, letter: 'ר' },
    { a: 0.38, op: '×', b: 17, letter: 'י' },
    { a: 9.1, op: '÷', b: 2.6, letter: 'ת' },
    { a: 750, op: '÷', b: 18, letter: 'ם' },
  ];
  // The answer banks. Each bank holds the true answers and decoys; the decoys
  // in stage 4 have the right digits and the wrong decimal point.
  const BANK3 = [
    [7.2, 'ל'], [8.4, 'ו'], [14.7, 'ג'], [1.47, 'ש'], [6.4, 'ק'],
    [9.6, 'ט'], [12.2, 'מ'], [4.8, 'ה'], [5.6, 'צ'], [16.8, 'ב'],
  ];
  const BANK4 = [
    [943, 'ר'], [94.3, 'א'], [9430, 'ס'], [6.46, 'י'], [64.6, 'פ'], [0.646, 'ז'],
    [3.5, 'ת'], [35, 'ע'], [0.35, 'ח'], [41.7, 'ם'], [4.17, 'נ'], [417, 'ד'],
  ];
  const PASSWORD = [...STAGE3, ...STAGE4].map((e) => e.letter).join('');

  // Stage 5: the ignition card. Each answer, rounded, is one digit of the code.
  const IGNITION = [
    { name: 'משך ההצתה', short: 'משך', unit: 'דקות', a: 3.1, op: '÷', b: 0.78,
      text: 'למנוע נשארו <b>3.1 טון</b> דלק להצתה הזאת, והוא שורף <b>0.78 טון בדקה</b>. כמה דקות תימשך ההצתה?' },
    { name: 'זווית ההטיה', short: 'זווית', unit: 'מעלות', a: 0.27, op: '×', b: 26,
      text: 'לפי המדריך, זווית ההטיה במעלות היא <b>0.27</b> כפול המרחק מהמסלול, ואנחנו <b>26</b> אלף ק״מ מהמסלול. מה הזווית?' },
    { name: 'דחף המנוע', short: 'דחף', unit: 'מגה ניוטון', a: 0.85, op: '×', b: 2.4,
      text: 'המנוע הפגוע נותן רק <b>0.85</b> מהדחף הרגיל שלו, והדחף הרגיל הוא <b>2.4</b> מגה ניוטון. כמה דחף יש לנו?' },
    { name: 'שעת ההצתה', short: 'שעה', unit: 'שעות מעכשיו', a: 46, op: '÷', b: 5.1,
      text: 'עד נקודת ההצתה נשארו <b>46</b> אלף ק״מ, והחללית טסה <b>5.1</b> אלף ק״מ בשעה. בעוד כמה שעות מציתים?' },
  ];
  const calc = (e) => (e.op === '×' ? e.a * e.b : e.a / e.b);
  IGNITION.forEach((e) => { e.value = calc(e); e.digit = Math.round(e.value); });
  [...STAGE3, ...STAGE4].forEach((e) => { e.value = calc(e); });
  const CODE = IGNITION.map((e) => e.digit).join('');

  // Ticks of the C and D scales: fine where there is room, coarse near 10.
  // kind: 0 major (whole numbers), 1 middle, 2 short-long, 3 short.
  const TICKS = [];
  for (let h = 100; h <= 1000; h++) {           // h = value in hundredths
    const v = h / 100;
    let kind = -1, label = null;
    if (h % 100 === 0) { kind = 0; label = String(v); }
    else if (h < 200 && h % 2 === 0) {
      kind = h % 10 === 0 ? (h === 150 ? 1 : 2) : 3;
      if (h % 10 === 0) label = v.toFixed(1);
    } else if (h > 200 && h < 400 && h % 5 === 0) {
      kind = h % 50 === 0 ? 1 : (h % 10 === 0 ? 2 : 3);
      if (h % 50 === 0) label = v.toFixed(1);
    } else if (h > 400 && h % 10 === 0) {
      kind = h % 50 === 0 ? 1 : 3;
    }
    if (kind >= 0) TICKS.push({ v, kind, label });
  }
  const TLEN = [7, 5, 4, 2.6];

  /* One scale as SVG (mm units). x0: where the 1 sits. y: the edge the ticks
     grow from. dir: +1 ticks grow down (D, on the body), -1 up (C, on the slide).
     opts.index: colour for the 1 and the 10. */
  const scaleSVG = (x0, y, dir, opts = {}) => {
    let s = '';
    const ink = opts.ink || '#111';
    TICKS.forEach((tk) => {
      const x = (x0 + pos(tk.v)).toFixed(2);
      const isIndex = tk.v === 1 || tk.v === 10;
      const col = isIndex && opts.index ? opts.index : ink;
      const L = TLEN[tk.kind] + (isIndex ? 2 : 0);
      s += '<line x1="' + x + '" y1="' + y + '" x2="' + x + '" y2="' + (y + dir * L).toFixed(2) +
        '" stroke="' + col + '" stroke-width="' + (tk.kind === 0 ? 0.32 : 0.2) + '"/>';
      if (tk.label) {
        const big = tk.kind === 0;
        const fs = big ? (isIndex ? 4.6 : 4.2) : 2.4;
        const ty = y + dir * (L + (dir > 0 ? (big ? 4.2 : 2.6) : 1));
        s += '<text x="' + x + '" y="' + ty.toFixed(2) + '" font-size="' + fs + '" text-anchor="middle"' +
          ' font-family="Rubik" font-weight="' + (big ? 800 : 500) + '" fill="' + col + '">' + tk.label + '</text>';
      }
    });
    return s;
  };

  // Numbers for printing: "0.38", "41.7", "1,024"; always shown left to right.
  const fmt = (x) => {
    const r = Math.abs(x) >= 100 ? Math.round(x) : Number(x.toPrecision(3));
    return r.toLocaleString('en-US', { maximumFractionDigits: 3 });
  };

  window.ROOM = {
    LEN, pos, STAGE3, STAGE4, BANK3, BANK4, PASSWORD, IGNITION, CODE, TICKS, scaleSVG, fmt, calc,
  };
})();
