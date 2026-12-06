/* Room data for "החדר החשוך". Everything printed on the three parts
   (teacher page, student pages, bristol sheet) is computed from here,
   so the parts always agree with each other.
   World: metres. X to the east (right, for someone standing behind the camera
   and looking into the hall), Y up from the floor, Z straight ahead from the
   pinhole. Paper and drawings: millimetres. */
(function () {
  // ---- The museum camera: the witness ----
  const D = 200;          // pinhole to paper, mm
  const HOLE_Y = 1.2;     // height of the pinhole above the floor, m
  const FRAME = { w: 180, h: 140 };  // the paper inside the camera, mm

  // ---- The hall ----
  const HALL = { x0: -5, x1: 5, z1: 12, h: 3 };   // back wall at z1
  const CASE = { w: 0.8, h: 1.0, d: 0.5 };          // every display case is the same
  // Display cases. z is the distance straight ahead from the camera to the case's front.
  const CASES = [
    { n: 1, x: 0.8, z: 4 },
    { n: 2, x: -0.5, z: 5 },
    { n: 3, x: -2.2, z: 6 },     // the thief's case
    { n: 4, x: 2.2, z: 6 },      // the trap: same distance, other side
    { n: 5, x: 0.3, z: 10 },
    { n: 6, x: -4.2, z: 3 },     // outside the camera's view: on the plan only
  ];
  const DOOR = { x0: 3.0, x1: 4.0, h: 2.1 };        // in the back wall
  const SIGN = { x0: 3.05, x1: 3.95, y0: 2.22, y1: 2.62 };
  const THIEF = { x: -1.4, z: 6, h: 1.76 };
  const THIEF_CASE = 3, TRAP_CASE = 4;

  // Projection through the pinhole: u to the right, v up, as the light lands
  // on the paper (before any turning). Seen from behind the paper this image is
  // turned half a circle; seen from the front (the side that faced the hole)
  // it is upside down but left and right are as in the hall.
  const proj = (X, Y, Z) => ({ u: (X * D) / Z, v: ((Y - HOLE_Y) * D) / Z });
  const imgHeight = (H, Z) => (H * 1000 * D) / (Z * 1000);   // mm on the paper

  // Visible cases (inside the frame), in the order the lab marked them, left to right on the photo.
  const inView = (c) => Math.abs(proj(c.x, 0, c.z).u) + (CASE.w * D) / c.z / 2 <= FRAME.w / 2;
  const VISIBLE = CASES.filter(inView).sort((a, b) => a.x / a.z - b.x / b.z);
  const MARKS = ['א', 'ב', 'ג', 'ד', 'ה'];
  VISIBLE.forEach((c, i) => { c.mark = MARKS[i]; c.img = imgHeight(CASE.h, c.z); });
  const THIEF_IMG = imgHeight(THIEF.h, THIEF.z);

  // ---- Stage 2: straight lines. Two diagrams, side view and top view. ----
  // Diagram units are mm on the student page. dd: pinhole to screen in the drawing.
  const RAY = {
    dd: 40,
    side: {
      points: [
        { n: 1, d: 100, w: 50, name: 'קצה האנטנה' },
        { n: 2, d: 100, w: 12.5, name: 'הכפתור בחזה' },
        { n: 3, d: 100, w: -37.5, name: 'כף הרגל' },
      ],
      // letter at each landing height on the screen (mm above the axis, up positive)
      ladder: { '-25': 'ג', '-20': 'פ', '-15': 'ב', '-10': 'מ', '-5': 'י', '0': 'ד', '5': 'ס', '10': 'ל', '15': 'ת', '20': 'ש', '25': 'ק' },
    },
    top: {
      points: [
        { n: 4, d: 100, w: 25, name: 'המנורה האדומה' },
        { n: 5, d: 80, w: -40, name: 'המנורה הכחולה' },
      ],
      ladder: { '-25': 'צ', '-20': 'ר', '-15': 'א', '-10': 'ו', '-5': 'נ', '0': 'ע', '5': 'כ', '10': 'ט', '15': 'ה', '20': 'ח', '25': 'ז' },
    },
  };
  const land = (p) => -(p.w * RAY.dd) / p.d;   // straight line through the hole
  const letterAt = (lad, w) => lad[String(Math.round(w))];
  ['side', 'top'].forEach((k) => RAY[k].points.forEach((p) => {
    p.land = land(p);
    p.letter = letterAt(RAY[k].ladder, p.land);
    p.trap = letterAt(RAY[k].ladder, -p.land);   // what you read if you think the image stands upright
  }));
  const PASSWORD = [...RAY.side.points, ...RAY.top.points].map((p) => p.letter).join('');

  // ---- Stage 4: the suspects ----
  const SUSPECTS = [
    { name: 'עמית', role: 'השומר', h: 190, note: 'אומר שסיים משמרת בעשר בלילה.' },
    { name: 'נגה', role: 'האוצרת', h: 176, note: 'אומרת שישנה בבית.' },
    { name: 'יואב', role: 'המתנדב', h: 162, note: 'אומר שהיה בחוג צילום.' },
    { name: 'רותם', role: 'הטכנאית', h: 148, note: 'אומרת שתיקנה את המזגן בקומה השנייה.' },
  ];
  const THIEF_H = Math.round((THIEF_IMG / imgHeight(CASE.h, THIEF.z)) * 100);
  const CULPRIT = SUSPECTS.reduce((a, b) => (Math.abs(b.h - THIEF_H) < Math.abs(a.h - THIEF_H) ? b : a));

  // ---- Drawings ----
  const PINK = '#ff48b0', BLUE = '#0078bf', YEL = '#ffe800';
  const f = (x) => (+x).toFixed(2);
  const T = (x, y, s, fs, o = {}) =>
    '<text x="' + f(x) + '" y="' + f(y) + '" font-size="' + fs + '" text-anchor="' + (o.anchor || 'middle') + '"' +
    (o.weight ? ' font-weight="' + o.weight + '"' : '') + ' fill="' + (o.fill || '#111') + '"' +
    (o.ltr ? ' direction="ltr"' : ' direction="rtl"') + (o.tr ? ' transform="' + o.tr + '"' : '') + '>' + s + '</text>';
  const L = (x1, y1, x2, y2, c = '#111', w = 0.4, extra = '') =>
    '<line x1="' + f(x1) + '" y1="' + f(y1) + '" x2="' + f(x2) + '" y2="' + f(y2) + '" stroke="' + c + '" stroke-width="' + w + '" ' + extra + '/>';
  const P = (pts, fill, stroke = 'none', w = 0.3, extra = '') =>
    '<polygon points="' + pts.map((p) => f(p[0]) + ',' + f(p[1])).join(' ') + '" fill="' + fill + '" stroke="' + stroke + '" stroke-width="' + w + '" ' + extra + '/>';
  const circ = (x, y, r, fill, stroke = 'none', w = 0.3) =>
    '<circle cx="' + f(x) + '" cy="' + f(y) + '" r="' + r + '" fill="' + fill + '" stroke="' + stroke + '" stroke-width="' + w + '"/>';

  /* The paper from the camera. mode:
     'paper'   the paper as it came out, looked at from the side that faced the hole (what the students get)
     'turned'  the same paper turned half a circle (the trap)
     'hall'    the hall as a person standing at the camera sees it
     opts.marks: the lab's letters next to the cases. opts.answer: measuring lines. */
  function photoSVG(mode, opts = {}) {
    const W = FRAME.w, H = FRAME.h, cx = W / 2, cy = H / 2;
    const sx = mode === 'turned' ? -1 : 1;
    const sy = mode === 'paper' ? 1 : -1;          // on the paper world up is page down; turning it rights it
    const pt = (X, Y, Z) => { const p = proj(X, Y, Z); return [cx + sx * p.u, cy + sy * p.v]; };
    const quad = (X0, X1, Y0, Y1, Z) => [pt(X0, Y0, Z), pt(X1, Y0, Z), pt(X1, Y1, Z), pt(X0, Y1, Z)];
    let s = '<defs><clipPath id="fr-' + mode + '"><rect x="0" y="0" width="' + W + '" height="' + H + '"/></clipPath></defs>';
    s += '<g clip-path="url(#fr-' + mode + ')">';
    s += '<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="#d9d4ca"/>';
    // floor, ceiling, side walls, back wall (far to near)
    const Zn = 2.2, { x0, x1, z1, h } = HALL;
    s += P([pt(x0, 0, z1), pt(x1, 0, z1), pt(x1, 0, Zn), pt(x0, 0, Zn)], '#b9b2a4');
    s += P([pt(x0, h, z1), pt(x1, h, z1), pt(x1, h, Zn), pt(x0, h, Zn)], '#ece8e0');
    s += P([pt(x0, 0, z1), pt(x0, h, z1), pt(x0, h, Zn), pt(x0, 0, Zn)], '#cfc9bd');
    s += P([pt(x1, 0, z1), pt(x1, h, z1), pt(x1, h, Zn), pt(x1, 0, Zn)], '#cfc9bd');
    s += P(quad(x0, x1, 0, h, z1), '#e4dfd5', '#777', 0.25);
    // floor tiles: lines every metre
    for (let z = 3; z < z1; z++) { const a = pt(x0, 0, z), b = pt(x1, 0, z); s += L(a[0], a[1], b[0], b[1], '#a39b8c', 0.2); }
    // door and exit sign
    s += P(quad(DOOR.x0, DOOR.x1, 0, DOOR.h, z1), '#6d5a45', '#333', 0.3);
    s += P(quad(SIGN.x0, SIGN.x1, SIGN.y0, SIGN.y1, z1), '#1d8f4e', '#0d4a28', 0.25);
    const sc = pt((SIGN.x0 + SIGN.x1) / 2, (SIGN.y0 + SIGN.y1) / 2, z1);
    // the sign's own picture goes through the same turning as everything else
    const tr = 'translate(' + f(sc[0]) + ' ' + f(sc[1]) + ') scale(' + sx + ' ' + (-sy) + ')';
    s += '<g transform="' + tr + '">' + T(1.2, 1.1, 'יציאה', 3.1, { fill: '#fff', weight: 800 }) +
      P([[-6.6, 0], [-4.4, -1.6], [-4.4, -0.6], [-2.8, -0.6], [-2.8, 0.6], [-4.4, 0.6], [-4.4, 1.6]], '#fff') + '</g>';
    // a frame on the back wall
    s += P(quad(-2.6, -1.2, 1.3, 2.3, z1), '#f3efe6', '#555', 0.3) + P(quad(-2.45, -1.35, 1.45, 2.15, z1), '#9cb6c9');
    // the cases, far to near, and the thief with the case 3 group
    const drawCase = (c) => {
      const a = c.x - CASE.w / 2, b = c.x + CASE.w / 2;
      let q = P(quad(a, b, 0, 0.62, c.z), '#3b3b3b', '#111', 0.25);           // pedestal
      q += P(quad(a, b, 0.62, CASE.h, c.z), '#cfe6f2', '#333', 0.25);       // glass
      q += P(quad(c.x - 0.12, c.x + 0.12, 0.66, 0.86, c.z), c.n === THIEF_CASE ? '#cfe6f2' : '#b08d57', 'none'); // the item (gone from 3)
      return q;
    };
    const thief = () => {
      const { x, z } = THIEF, k = THIEF.h / 1.76;
      const Y = (y) => y * k;
      let q = '';
      q += P([pt(x - 0.16, 0, z), pt(x - 0.04, 0, z), pt(x - 0.04, Y(0.86), z), pt(x - 0.16, Y(0.86), z)], '#222');   // legs
      q += P([pt(x + 0.04, 0, z), pt(x + 0.16, 0, z), pt(x + 0.16, Y(0.86), z), pt(x + 0.04, Y(0.86), z)], '#222');
      q += P([pt(x - 0.22, Y(0.84), z), pt(x + 0.22, Y(0.84), z), pt(x + 0.2, Y(1.48), z), pt(x - 0.2, Y(1.48), z)], '#2b2b2b'); // body
      q += P([pt(x - 0.2, Y(1.4), z), pt(x - 0.2, Y(1.3), z), pt(x - 0.92, Y(0.95), z), pt(x - 0.92, Y(1.05), z)], '#2b2b2b'); // arm into the case
      const hc = pt(x, Y(1.62), z), r = (0.14 * D) / z;
      q += circ(hc[0], hc[1], f(r), '#2b2b2b');
      q += P([pt(x - 0.04, Y(1.48), z), pt(x + 0.04, Y(1.48), z), pt(x + 0.04, Y(1.52), z), pt(x - 0.04, Y(1.52), z)], '#2b2b2b');
      // top of the head is exactly THIEF.h
      return q;
    };
    [...CASES].sort((a, b) => b.z - a.z).forEach((c) => {
      if (c.n === THIEF_CASE) s += thief();
      s += drawCase(c);
    });
    s += '</g>';
    s += '<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="none" stroke="#111" stroke-width="0.6"/>';
    if (opts.marks) {
      VISIBLE.forEach((c) => {
                const lx = pt(c.x, 0, c.z)[0], ly = sy < 0 ? cy - proj(c.x, 0, c.z).v + 5.5 : cy + proj(c.x, 0, c.z).v - 5.5;
        s += circ(lx, ly, 2.6, '#fff', PINK, 0.4) + T(lx, ly + 1.15, c.mark, 3.2, { fill: PINK, weight: 800 });
      });
      const tp = pt(THIEF.x, 0, THIEF.z);
      const ty = sy < 0 ? tp[1] + 5.5 : tp[1] - 5.5;
      s += circ(tp[0], ty, 2.6, PINK) + T(tp[0], ty + 1.15, '?', 3.4, { fill: '#fff', weight: 800, ltr: true });
    }
    if (opts.answer) {
      const bar = (X, top, Z, col) => {
        const a = pt(X, 0, Z), b = pt(X, top, Z);
        return L(a[0], a[1], b[0], b[1], col, 0.8) + L(a[0] - 1.5, a[1], a[0] + 1.5, a[1], col, 0.6) + L(b[0] - 1.5, b[1], b[0] + 1.5, b[1], col, 0.6);
      };
      VISIBLE.forEach((c) => { s += bar(c.x + CASE.w / 2 + 0.12, CASE.h, c.z, BLUE); });
      s += bar(THIEF.x + 0.3, THIEF.h, THIEF.z, PINK);
    }
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 ' + (W + 2) + ' ' + (H + 2) + '" width="' + (W + 2) + 'mm" height="' + (H + 2) + 'mm" font-family="Rubik, sans-serif">' + s + '</svg>';
  }

  /* The museum plan, 1:100 (1 cm on paper = 1 m in the hall). */
  function planSVG(opts = {}) {
    const k = 10, mx = 22, W = (HALL.x1 - HALL.x0) * k + mx + 8, top = 8, H = HALL.z1 * k + top + 22;
    const X = (x) => mx + (x - HALL.x0) * k, Z = (z) => top + (HALL.z1 - z) * k;
    let s = '';
    s += '<rect x="' + X(HALL.x0) + '" y="' + Z(HALL.z1) + '" width="' + (HALL.x1 - HALL.x0) * k + '" height="' + HALL.z1 * k + '" fill="#fbf8f2" stroke="#111" stroke-width="1.2"/>';
    for (let z = 1; z < HALL.z1; z++) {
      s += L(X(HALL.x0), Z(z), X(HALL.x1), Z(z), '#c9c2b4', 0.25, 'stroke-dasharray="1 1"');
      s += T(X(HALL.x0) - 3, Z(z) + 1.2, z, 3.4, { fill: BLUE, weight: 800, ltr: true });
    }
    // view cone
    const half = FRAME.w / 2 / D;
    s += P([[X(0), Z(0)], [X(-half * HALL.z1), Z(HALL.z1)], [X(half * HALL.z1), Z(HALL.z1)]], 'rgba(255,232,0,.18)', 'none');
    s += L(X(0), Z(0), X(-half * HALL.z1), Z(HALL.z1), '#c9b400', 0.3, 'stroke-dasharray="2 1"') + L(X(0), Z(0), X(half * HALL.z1), Z(HALL.z1), '#c9b400', 0.3, 'stroke-dasharray="2 1"');
    // door and sign
    s += '<rect x="' + X(DOOR.x0) + '" y="' + (Z(HALL.z1) - 1) + '" width="' + (DOOR.x1 - DOOR.x0) * k + '" height="2" fill="#6d5a45"/>';
    s += T((X(DOOR.x0) + X(DOOR.x1)) / 2, Z(HALL.z1) + 5, 'דלת יציאה', 2.8, { weight: 800 });
    s += T((X(DOOR.x0) + X(DOOR.x1)) / 2, Z(HALL.z1) - 2.5, 'שלט "יציאה" מעל הדלת', 2.5, { fill: '#1d8f4e', weight: 800 });
    // cases
    CASES.forEach((c) => {
      const hi = opts.answer && c.n === THIEF_CASE;
      s += '<rect x="' + f(X(c.x - CASE.w / 2)) + '" y="' + f(Z(c.z + CASE.d)) + '" width="' + CASE.w * k + '" height="' + CASE.d * k + '" fill="' + (hi ? PINK : '#3b3b3b') + '" stroke="#111" stroke-width="0.3"/>';
      s += T(X(c.x), Z(c.z + CASE.d) - 1.5, c.n, 4, { weight: 800, ltr: true });
    });
    // camera
    s += '<rect x="' + (X(0) - 3) + '" y="' + (Z(0) - 0.5) + '" width="6" height="5" fill="#111"/>' + circ(X(0), Z(0) - 0.5, 0.8, YEL);
    s += T(X(0), Z(0) + 9, 'המצלמה', 3.2, { weight: 800 });
    s += T(X(HALL.x0) + 1, Z(0) + 9, 'מערב', 2.8, { anchor: 'end', fill: '#777' }) + T(X(HALL.x1) - 1, Z(0) + 9, 'מזרח', 2.8, { anchor: 'start', fill: '#777' });
    s += T(X(HALL.x0) - 3, Z(HALL.z1) - 2, 'מטרים', 2.6, { fill: BLUE, weight: 800 }) + T(X(HALL.x0) - 3, Z(HALL.z1) + 1.5, 'מהמצלמה', 2.6, { fill: BLUE, weight: 800 });
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + 'mm" height="' + H + 'mm" font-family="Rubik, sans-serif">' + s + '</svg>';
  }

  /* Stage 2 diagrams. kind 'side' or 'top'. opts.answer draws the rays. */
  function raySVG(kind, opts = {}) {
    const R = RAY[kind], W = 180, H = 118, y0 = 58, xs = 18, xh = xs + RAY.dd;
    const yy = (w) => y0 - w;               // up on the page is +w
    let s = '';
    // the camera box
    s += '<rect x="' + xs + '" y="' + (y0 - 32) + '" width="' + RAY.dd + '" height="64" fill="#2a2a2a" stroke="#111" stroke-width="0.6"/>';
    s += '<rect x="' + (xh - 1) + '" y="' + (y0 - 32) + '" width="2" height="31" fill="#111"/><rect x="' + (xh - 1) + '" y="' + (y0 + 1) + '" width="2" height="31" fill="#111"/>';
    s += '<rect x="' + (xs - 1.4) + '" y="' + (y0 - 32) + '" width="1.4" height="64" fill="#f4f1ea" stroke="#111" stroke-width="0.3"/>';
    s += circ(xh, y0, 0.9, YEL, '#111', 0.2);
    s += T(xh + 2, y0 + 39, 'החריר', 3, { anchor: 'end', weight: 800 }) + L(xh + 1, y0 + 36, xh, y0 + 2, '#111', 0.25);
    s += T(xs - 1, y0 + 39, 'המסך', 3, { weight: 800 });
    // the ladder on the screen
    Object.entries(R.ladder).forEach(([w, ch]) => {
      const y = yy(+w);
      s += L(xs - 1.4, y, xs + 2.4, y, '#fff', 0.35) + L(xs - 4, y, xs - 1.4, y, '#111', 0.35);
      s += T(xs - 7, y + 1.4, ch, 4, { weight: 800 });
    });
    // objects
    if (kind === 'side') {
      const x = xh + R.points[0].d, top = yy(50), foot = yy(-37.5);
      s += L(x, top, x, top + 9, '#111', 0.6) + circ(x, top, 1.4, PINK);
      s += '<rect x="' + (x - 7) + '" y="' + (top + 9) + '" width="14" height="13" rx="2" fill="#bfe3ff" stroke="#111" stroke-width="0.5"/>';
      s += circ(x - 2.5, top + 14, 1.1, '#111') + circ(x + 2.5, top + 14, 1.1, '#111');
      s += '<rect x="' + (x - 10) + '" y="' + (top + 23) + '" width="20" height="34" rx="2" fill="#ffe800" stroke="#111" stroke-width="0.5"/>';
      s += '<rect x="' + (x - 15) + '" y="' + (top + 25) + '" width="5" height="22" fill="#ffe800" stroke="#111" stroke-width="0.5"/><rect x="' + (x + 10) + '" y="' + (top + 25) + '" width="5" height="22" fill="#ffe800" stroke="#111" stroke-width="0.5"/>';
      s += '<rect x="' + (x - 8) + '" y="' + (top + 57) + '" width="6" height="' + (foot - top - 57) + '" fill="#888" stroke="#111" stroke-width="0.5"/><rect x="' + (x + 2) + '" y="' + (top + 57) + '" width="6" height="' + (foot - top - 57) + '" fill="#888" stroke="#111" stroke-width="0.5"/>';
      s += L(x - 22, foot, x + 22, foot, '#111', 0.6);
      s += T(x, foot + 7, 'הרובוט של המוזיאון', 3.2, { weight: 800 });
    } else {
      R.points.forEach((p) => {
        const x = xh + p.d, y = yy(p.w);
        s += circ(x, y, 4, p.n === 4 ? '#e8463c' : BLUE, '#111', 0.5) + circ(x, y, 1.6, '#fff');
        s += T(x + 6, y + 7.5, p.name, 3, { anchor: 'start', weight: 800 });
      });
    }
    // numbered points
    R.points.forEach((p) => {
      const x = xh + p.d, y = yy(p.w);
      s += circ(x, y, 1.1, PINK, '#111', 0.25);
      s += circ(x + 5.5, y - 4, 2.7, '#fff', PINK, 0.5) + T(x + 5.5, y - 2.8, p.n, 3.4, { fill: PINK, weight: 800, ltr: true });
      if (opts.answer) {
        s += L(x, y, xs, yy(p.land), PINK, 0.45);
      }
    });
    // axis
    s += L(xh, y0, W - 2, y0, '#999', 0.25, 'stroke-dasharray="1.5 1.5"');
    s += T(92, 6, kind === 'side' ? 'מבט מהצד' : 'מבט מלמעלה (בלי התקרה)', 3.4, { fill: BLUE, weight: 800 });
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + 'mm" height="' + H + 'mm" font-family="Rubik, sans-serif">' + s + '</svg>';
  }

  window.ROOM = {
    D, HOLE_Y, FRAME, HALL, CASE, CASES, VISIBLE, DOOR, THIEF, THIEF_CASE, TRAP_CASE, THIEF_IMG, THIEF_H,
    RAY, PASSWORD, SUSPECTS, CULPRIT, proj, imgHeight, photoSVG, planSVG, raySVG,
  };
})();
