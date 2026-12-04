/* Room data for "שידור שבור". Everything printed on the three parts
   (teacher page, student pages, bristol sheets) is computed from here,
   so the parts always agree with each other. */
(function () {
  const PLAIN = 'כל הכבוד';
  const KEY = 7;                       // Caesar shift on the wheel
  const ERROR = { row: 3, col: 5 };    // 0-based: row 4, bit worth 2
  const SEGMENTS = [26, 26, 20];       // serial tape printed in three pieces

  // The wheel: 22 letters and the space, 23 symbols in all.
  const WHEEL = [...'אבגדהוזחטיכלמנסעפצקרשת', ' '];
  // "Hebrew ASCII": Windows-1255 without the top bit. Finals included, in code order.
  const HEB = [...'אבגדהוזחטיךכלםמןנסעףפץצקרשת'];

  const codeOf = (ch) => (ch === ' ' ? 32 : 96 + HEB.indexOf(ch));
  const charOf = (n) => {
    if (n === 32) return ' ';
    if (n >= 96 && n <= 122) return HEB[n - 96];
    if (n >= 65 && n <= 90) return String.fromCharCode(n);
    if (n >= 48 && n <= 57) return String.fromCharCode(n);
    return null;
  };
  const toBits = (n) => [64, 32, 16, 8, 4, 2, 1].map((v) => (n & v ? 1 : 0));
  const sum = (a) => a.reduce((x, y) => x + y, 0);

  const cipher = [...PLAIN].map((ch) => WHEEL[(WHEEL.indexOf(ch) + KEY) % WHEEL.length]);
  const codes = cipher.map(codeOf);
  // Each word: 7 data bits (64 on the left) and an even-parity bit on the right.
  const words = codes.map((c) => { const b = toBits(c); return [...b, sum(b) % 2]; });
  const parityWord = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => sum(words.map((w) => w[i])) % 2);
  const correct = [...words, parityWord];

  const received = correct.map((w) => w.slice());
  received[ERROR.row][ERROR.col] ^= 1;
  const stream = received.flat();

  const wrongCode = parseInt(received[ERROR.row].slice(0, 7).join(''), 2);

  window.ROOM = {
    PLAIN, KEY, ERROR, SEGMENTS, WHEEL, HEB,
    codeOf, charOf, toBits,
    cipher, codes, words, parityWord, correct, received, stream,
    wrongCode, wrongChar: charOf(wrongCode),
    keyLetter: WHEEL[KEY],
  };

  // Small helpers used by the pages.
  window.bitRow = (bits, opts = {}) =>
    '<div class="bits' + (opts.cls ? ' ' + opts.cls : '') + '">' +
    bits.map((b, i) =>
      '<span class="bit b' + b + (opts.mark === i ? ' mark' : '') + (i === 7 && opts.parity ? ' par' : '') + '"></span>'
    ).join('') + '</div>';

  window.showChar = (ch) => (ch === ' ' ? '<span class="sp">רווח</span>' : ch);
})();
