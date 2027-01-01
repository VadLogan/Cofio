/* The map "How it connects" on the docs page. docs-site.py puts this file into docs.html.
   It gets {places, parts, lines, flows} from docs/connections.md and finds a spot for every part itself. */
const DocsMap = (() => {
const S = 128, K = 1.1, WIDTH = 984;              // one ground step in px, size of a part, width of the page's column
const PANEL = [424, 245], ROW = 44;               // room for the panel (top right) and a row of the legend (bottom left)
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

/* ---------- layout: parts on a grid; x runs down to the right, y down to the left ---------- */
const key = (x, y) => (x + 512) * 1024 + y + 512;
const SIDES = [[1, 0], [0, 1], [-1, 0], [0, -1]];

// what the map looks like for these spots: its size, and whether the panel and the legend have a free corner
function frame(at, kinds) {
  const sx = at.map(([x, y]) => (x - y) * S), sy = at.map(([x, y]) => (x + y) * S / 2);
  const l = Math.min(...sx), r = Math.max(...sx), t = Math.min(...sy), b = Math.max(...sy);
  const width = Math.max(WIDTH, r - l + 300), height = Math.max(520, b - t + 240);   // the ground reaches one step past a part
  const x0 = (width - r - l) / 2, y0 = (height - 240 - (b - t)) / 2 + 125 - t;
  let panel = 0, legend = 0;
  for (let i = 0; i < at.length; i++) {
    const x = x0 + sx[i], y = y0 + sy[i];
    if (x + 76 > width - PANEL[0] && y - 108 < PANEL[1]) panel++;
    if (x - 76 < 216 && y + 62 > height - kinds * ROW - 20) legend++;
  }
  return { width, height, x0, y0, panel, legend, wide: (r - l) / S, tall: (b - t) / S * 2 };
}

// the way of each line along the ground, and how hard the whole picture is to read
function ways(at, lines) {
  const busy = new Set(at.map(p => key(...p))), edges = new Map(), cells = new Map();
  let total = 0;
  const walk = (pts, visit) => {
    for (let i = 1; i < pts.length; i++) {
      let [x, y] = pts[i - 1]; const [X, Y] = pts[i], dx = Math.sign(X - x), dy = Math.sign(Y - y);
      while (x !== X || y !== Y) { const e = key(Math.min(x, x + dx), Math.min(y, y + dy)) * 2 + (dx ? 1 : 0); x += dx; y += dy; visit(e, x, y, x === X && y === Y && i === pts.length - 1); }
    }
  };
  const out = lines.map(([a, b]) => {
    const [ax, ay] = at[a], [bx, by] = at[b];
    const tries = ax === bx || ay === by ? [[at[a], at[b]]] : [[at[a], [bx, ay], at[b]], [at[a], [ax, by], at[b]]];
    let best = null, low = Infinity;
    for (const pts of tries) {
      let c = pts.length > 2 ? 2.5 : 0;
      walk(pts, (e, x, y, end) => {
        c += 1 + (edges.has(e) ? 5 : 0);
        if (!end) c += (busy.has(key(x, y)) ? 14 : 0) + (cells.has(key(x, y)) ? 2 : 0) + (busy.has(key(x + 1, y + 1)) ? 1.5 : 0);
      });
      if (c < low) { low = c; best = pts; }
    }
    walk(best, (e, x, y, end) => { edges.set(e, 1); if (!end) cells.set(key(x, y), 1); });
    total += low + (bx + by < ax + ay ? .6 : 0) + (bx - by < ax - ay ? .2 : 0);
    return best;
  });
  return [out, total];
}

// every place is one piece of ground, and two places never touch
function fits(at, home, places) {
  const seen = new Map();
  for (let i = 0; i < at.length; i++) { const k = key(...at[i]); if (seen.has(k)) return false; seen.set(k, home[i]); }
  for (let i = 0; i < at.length; i++) if (home[i] >= 0) {
    const [x, y] = at[i];
    for (let dx = -1; dx < 2; dx++) for (let dy = -1; dy < 2; dy++) {
      const h = seen.get(key(x + dx, y + dy));
      if (h >= 0 && h !== home[i]) return false;
      if (h === home[i] && dx && dy && seen.get(key(x + dx, y)) !== h && seen.get(key(x, y + dy)) !== h) return false; // joined at a corner only
    }
  }
  for (let p = 0; p < places; p++) {
    const first = home.indexOf(p); if (first < 0) continue;
    const todo = [at[first]], done = new Set([key(...at[first])]);
    while (todo.length) { const [x, y] = todo.pop(); for (const [dx, dy] of SIDES) { const k = key(x + dx, y + dy); if (seen.get(k) === p && !done.has(k)) { done.add(k); todo.push([x + dx, y + dy]); } } }
    if (done.size !== home.filter(h => h === p).length) return false;
  }
  return true;
}

function layout(d) {
  const index = new Map(d.parts.map((p, i) => [p.name, i])), lines = d.lines.map(l => [index.get(l.from), index.get(l.to)]);
  const home = d.parts.map(p => d.places.findIndex(x => x.name === p.place)), n = home.length, kinds = new Set(d.parts.map(groupOf)).size;
  let seed = 7;
  const rnd = m => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 * m; };
  const cost = at => {
    const f = frame(at, kinds), mid = d.places.map((_, p) => { const own = at.filter((_, i) => home[i] === p); return own.reduce((s, [x, y]) => s + x - y, 0) / own.length; });
    return ways(at, lines)[1] + Math.max(0, f.wide - 5) * 12 + Math.max(0, f.tall - 7) * 3 + f.tall * .3 + (f.panel + f.legend) * 5
      + mid.reduce((s, m, i) => s + (i && m < mid[i - 1] ? 4 : 0), 0);
  };
  // start: each place a block, side by side; what others run stands behind them
  let x = 0; const start = [];
  d.places.forEach((_, p) => { const own = home.flatMap((h, i) => h === p ? [i] : []), w = Math.ceil(Math.sqrt(own.length)); own.forEach((i, j) => start[i] = [x + j % w, Math.floor(j / w)]); x += w + 1; });
  home.forEach((h, i) => { if (h < 0) start[i] = [x++ - d.places.length * 2, -2]; });
  // ponytail: simulated annealing with a fixed seed, so a new part can move the others. Add a "Spot" column if that gets in the way.
  let best = start, low = cost(start);
  const rounds = Math.min(30000, 4000 + n * 1600);
  for (let run = 0; run < 3; run++) {
    let now = start, c = cost(start);
    for (let i = 0; i < rounds; i++) {
      const heat = 7 * Math.pow(.02, i / rounds), a = Math.floor(rnd(n)), next = now.slice(), dice = rnd(1);
      const mates = home.flatMap((h, j) => h === home[a] && j !== a ? [j] : []);
      if (dice < .3 && mates.length) { const b = mates[Math.floor(rnd(mates.length))]; [next[a], next[b]] = [next[b], next[a]]; }
      else if (dice < .45 && home[a] >= 0) { const [dx, dy] = SIDES[Math.floor(rnd(4))]; home.forEach((h, j) => { if (h === home[a]) next[j] = [now[j][0] + dx, now[j][1] + dy]; }); }
      else {
        const near = home[a] >= 0 && mates.length ? mates[Math.floor(rnd(mates.length))] : Math.floor(rnd(n)), [dx, dy] = SIDES[Math.floor(rnd(4))];
        if (near === a) next[a] = [now[a][0] + dx, now[a][1] + dy]; else next[a] = [now[near][0] + dx, now[near][1] + dy];
      }
      if (!fits(next, home, d.places.length)) continue;
      const cn = cost(next);
      if (cn <= c || rnd(1) < Math.exp((c - cn) / heat)) { now = next; c = cn; if (c < low) { low = c; best = now; } }
    }
  }
  return { at: best, ways: ways(best, lines)[0], cost: low, ...frame(best, kinds) };
}

/* ---------- shapes: 2:1 view, ground in px, z is height ---------- */
const P = (x, y, z = 0) => `${x - y},${(x + y) / 2 - z}`, face = (pts, fill, more = '') => `<polygon points="${pts.join(' ')}" fill="${fill}"${more}/>`;
const box = (x0, x1, y0, y1, z0, z1, [top, left, right], more) => face([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], left, more) + face([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], right, more) + face([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], top, more);
const front = (x, y, z, art) => `<g transform="matrix(1 .5 0 1 ${P(x, y, z).replace(',', ' ')})">${art}</g>`;   // (0,0) is the upper left corner of the left face
const R = (x, y, w, h, fill, rx = 1) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}"/>`;
const L = (d, c, w = 2) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
const O = (x, y, r, fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`, loop = (x, y, r, c, w = 2) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${c}" stroke-width="${w}"/>`;
function drum(rx, h, [top, side, dark], foot = 0) {
  const r = rx - foot, ry = rx / 2, q = r / 2;
  return `<path d="M${-rx} ${-h}L${-r} 0A${r} ${q} 0 0 0 ${r} 0L${rx} ${-h}Z" fill="${side}"/><path d="M${rx * .28} ${ry * .96 - h}L${r * .28} ${q * .96}A${r} ${q} 0 0 0 ${r} 0L${rx} ${-h}Z" fill="${dark}"/><ellipse cy="${-h}" rx="${rx}" ry="${ry}" fill="${top}"/>`;
}
const W = '#ffffff', GREY = '#dfe3ec', MID = '#b9bdc9', DEEP = '#5a5e6b', BLUE = '#2559d6', DARK = '#6240c9', G = 'var(--glyph)';
const TEAL = ['#8ad6dd', '#2496a5', '#0b7280'], PLUM = ['#c9b8fa', '#8463e0', DARK], GOLD = ['#ffdf9c', '#f2a81d', '#c98200'], FRAME = ['var(--frame-top)', 'var(--frame)', 'var(--frame-side)'];
const band = z => `<path d="M-27 ${-z - 1}A27 13.5 0 0 0 27 ${-z - 1}V${1 - z}A27 13.5 0 0 1 -27 ${1 - z}Z" fill="${W}"/>`;
const screen = (half, art, foot = true) => (foot ? box(-half * .44, half * .44, -7, 9, 0, 2.5, [FRAME[0], FRAME[2], FRAME[1]]) : '') + box(-half, half, -2.5, 2.5, foot ? 4 : 0, 46, FRAME) + front(-half, 2.5, 46, R(2, 2, half * 2 - 4, foot ? 38 : 42, W, 1.5) + art);
const cube = art => box(-15, 15, -15, 15, 0, 32, TEAL) + front(-15, 15, 32, art);
const other = art => box(-15, 15, -15, 15, 0, 34, ['var(--out)', 'var(--out)', 'var(--out-side)'], ' stroke="var(--dash)" stroke-width="1.5" stroke-dasharray="3 2.5" stroke-linejoin="round"') + front(-15, 15, 34, art);
const spots = [[7, 10.5], [7, 21.5], [15, 7.5], [15, 16], [15, 24.5], [23, 16]];
const SHAPE = {
  browser: screen(21, R(2, 2, 38, 8, GREY, 1.5) + R(5, 4.2, 24, 3.6, W, 1.8) + R(32, 3.7, 4.6, 4.6, BLUE, 1.2) + R(6, 14, 20, 4, DEEP) + R(6, 21, 30, 2.6, MID) + R(6, 26, 27, 2.6, MID) + R(6, 31, 18, 2.6, MID)),
  window: screen(21, R(2, 2, 12, 38, GREY, 1.5) + O(5.2, 5.6, 1.2, '#cf3420') + O(8.4, 5.6, 1.2, '#f0a100') + O(11.6, 5.6, 1.2, '#1b8a4b') + R(4, 12, 8, 2.4, BLUE) + R(4, 17, 8, 2.4, '#9aa0ad') + R(4, 22, 8, 2.4, '#9aa0ad') + R(18, 7, 16, 4, DEEP) + R(18, 14, 19, 2.6, MID) + R(18, 19, 16, 2.6, MID) + R(18, 25, 19, 11, GREY)),
  phone: screen(11, R(5, 7, 12, 9, GREY) + R(5, 19, 12, 2.6, DEEP) + R(5, 24, 9, 2.6, MID) + R(5, 32, 12, 5, BLUE, 1.5), false),
  terminal: screen(21, R(2, 2, 38, 38, '#34363e', 1.5) + L('m8 11 6 5-6 5', '#8ad6dd', 3) + L('M18 22h10', W, 3)),
  chat: screen(21, R(2, 2, 38, 8, GREY, 1.5) + R(5, 4.2, 14, 3.6, DEEP, 1.8) + R(6, 14, 20, 8, GREY, 3) + R(16, 25, 20, 10, BLUE, 3)),
  gate: box(-18, -9, -7, 7, 0, 30, TEAL) + box(9, 18, -7, 7, 0, 30, TEAL) + box(-18, 18, -7, 7, 30, 41, TEAL) + front(-18, 7, 41, L('M9 5.5h16M21.5 2.5l4 3-4 3', W)),
  server: box(-15, 15, -15, 15, 0, 42, TEAL) + front(-15, 15, 42, [5, 16, 27].map(y => R(4, y, 22, 7.5, '#0b5964', 1.5) + O(22, y + 3.75, 1.5, W) + O(17.5, y + 3.75, 1.5, '#8ad6dd')).join('')),
  function: cube(L('M9.5 7.5h3L20.5 24.5h2.5M14.8 13.5 9 24.5', W, 3)),
  timer: cube(loop(15, 16, 9, W, 2.5) + L('M15 11v5.5l4 2', W, 2.5)),
  model: cube(L('M7 10.5 15 7.5M7 10.5 15 16M7 21.5 15 16M7 21.5 15 24.5M15 7.5 23 16M15 16h8M15 24.5 23 16', W, 1.4) + spots.map(([x, y]) => O(x, y, 2.6, W)).join('')),
  database: drum(27, 40, PLUM) + band(27) + band(14),
  cache: drum(27, 20, PLUM) + `<path d="M3 -29.5-8.5 -18.5h7.5L-4 -11.5 9 -22H1.5Z" fill="${DARK}"/>`,
  search: drum(27, 30, PLUM) + band(14) + `<g transform="matrix(1 .5 -1 .5 0 -30)">${loop(-2, -2, 6, DARK, 3)}${L('m3 3 6 6', DARK, 3.5)}</g>`,
  files: drum(29, 36, ['#efe9ff', '#8463e0', DARK], 8) + `<ellipse cy="-36" rx="24" ry="11.5" fill="#4a2fa3"/><path d="M-14 -37.5 1 -45 15 -37.5 0 -30Z" fill="${W}"/><path d="M-9 -35 5 -42 18 -35 4 -28.5Z" fill="${GREY}"/>` + L('M-22.3 -30.5A24 11.5 0 0 0 22.3 -30.5', '#c9b8fa'),
  queue: [-22, -9.5, 3, 15.5].map(x => box(x, x + 5, -14, 14, 0, 27, GOLD)).join(''),
  web: other(loop(15, 17, 9, G) + L('M6 17h18M15 8c-5 5.5-5 12.5 0 18M15 8c5 5.5 5 12.5 0 18', G, 1.6)),
  key: other(loop(15, 12, 4.6, G) + L('M6.5 26.5c0-5 3.5-7.5 8.5-7.5s8.5 2.5 8.5 7.5', G)),
  mail: other(`<rect x="5.5" y="10" width="19" height="14" rx="2" fill="none" stroke="${G}" stroke-width="2"/>` + L('m6.5 12 8.5 6.5 8.5-6.5', G)),
  card: other(`<rect x="5" y="10" width="20" height="14" rx="2" fill="none" stroke="${G}" stroke-width="2"/><path d="M5 14.5h20" stroke="${G}" stroke-width="3"/>` + L('M8.5 20h5', G, 1.8)),
  any: other(L('M9 24.5 21 9.5M13 9h8.5v8.5', G)),
};
// how high each shape is, so its name stands right above it
const TOP = { browser: 58, window: 58, terminal: 58, chat: 58, phone: 53, server: 57, function: 47, timer: 47, model: 47, gate: 53, database: 54, search: 44, cache: 34, files: 51, queue: 45 };
// kind in docs/connections.md -> its group in the legend, its shape, its shape when someone else runs it
const KIND = {
  website: ['app', 'browser', 'web'], extension: ['app', 'browser'], 'desktop app': ['app', 'window'], 'phone app': ['app', 'phone'], 'command line': ['app', 'terminal'], 'chat bot': ['app', 'chat'],
  'entry point': ['service', 'gate'], service: ['service', 'server'], function: ['service', 'function'], timer: ['service', 'timer'], 'ai model': ['service', 'model'],
  database: ['database', 'database'], cache: ['database', 'cache'], search: ['database', 'search'], files: ['files', 'files'], queue: ['queue', 'queue'],
  'sign-in': ['service', 'key', 'key'], payments: ['service', 'card', 'card'], messages: ['service', 'mail', 'mail'], other: ['service', 'server'],
};
const GROUP = { app: ['Apps', 'App', 'window'], service: ['Services', 'Service', 'server'], database: ['Databases', 'Database', 'database'], files: ['Files', 'Files', 'files'], queue: ['Queues', 'Queue', 'queue'], outside: ['Run by others', 'Run by others', 'any'] };
const kindOf = p => KIND[p.kind] || KIND.other;
function groupOf(p) { return p.place ? kindOf(p)[0] : 'outside'; }
const shapeOf = p => p.place ? kindOf(p)[1] : kindOf(p)[2] || 'any';
const pic = (shape, w, cls = '') => `<svg class="pic ${cls}" viewBox="-36 -56 72 76" width="${w}" height="${Math.round(w * 76 / 72)}" aria-hidden="true">${SHAPE[shape]}</svg>`;

/* ---------- drawing ---------- */
// corners of the ground that these cells cover, clockwise, pulled in a little
function outline(cells, inset = .07) {
  const next = new Map(), id = p => p.join();
  for (const [x, y] of cells) {
    const c = [[x - .5, y - .5], [x + .5, y - .5], [x + .5, y + .5], [x - .5, y + .5]];
    c.forEach((a, i) => { const b = c[(i + 1) % 4]; if (next.get(id(b))?.get(id(a))) next.get(id(b)).delete(id(a)); else { if (!next.has(id(a))) next.set(id(a), new Map()); next.get(id(a)).set(id(b), b); } });
  }
  const first = [...next].filter(([, to]) => to.size).map(([a]) => a.split(',').map(Number)).sort((a, b) => a[0] - b[0] || a[1] - b[1])[0], walk = [first];
  for (;;) { const q = next.get(id(walk.at(-1))).values().next().value; if (id(q) === id(first)) break; walk.push(q); }
  const m = walk.length, way = i => { const a = walk[(i + m) % m], b = walk[(i + 1) % m]; return [b[0] - a[0], b[1] - a[1]]; };
  return walk.flatMap(([x, y], i) => { const a = way(i - 1), b = way(i); return id(a) === id(b) ? [] : [[x - (a[1] + b[1]) * inset, y + (a[0] + b[0]) * inset]]; });
}

const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
function html(d) {
  const M = d.made ||= layout(d), px = ([x, y]) => [M.x0 + (x - y) * S, M.y0 + (x + y) * S / 2], pts = q => q.map(p => p.map(v => Math.round(v * 10) / 10).join()).join(' ');
  const spot = i => px(M.at[i]), home = d.parts.map(p => d.places.findIndex(x => x.name === p.place)), index = new Map(d.parts.map((p, i) => [p.name, i]));
  const busy = new Map(M.at.map((p, i) => [p.join(), home[i]]));
  const under = i => { const [x, y] = M.at[i]; return [[x - 1, y], [x, y - 1]].some(c => busy.has(c.join()) && busy.get(c.join()) !== home[i]); };   // a part that stands in front of another platform has its name below
  let ground = '', names = '', wires = '', badges = '', parts = '';
  const order = d.places.map((_, i) => i).sort((a, b) => Math.min(...M.at.filter((_, i) => home[i] === a).map(([x, y]) => x + y)) - Math.min(...M.at.filter((_, i) => home[i] === b).map(([x, y]) => x + y)));
  for (const s of order) {
    const { name, cloud } = d.places[s], t = 25, ring = outline(M.at.filter((_, i) => home[i] === s)), sides = [];
    ring.forEach(([x, y], i) => { const [X, Y] = ring[(i + 1) % ring.length], f = X < x ? 'left' : Y > y ? 'right' : ''; if (f) sides.push({ f, q: px([x, y]), r: px([X, Y]), depth: x + y + X + Y, long: Math.abs(X - x) + Math.abs(Y - y) }); });
    sides.sort((a, b) => a.depth - b.depth);
    // the name stands on the longest front edge, as far left as no part or label covers it; the front one of two equal edges
    const end = e => e.q[0] < e.r[0] ? e.q : e.r, wide = e => Math.abs(e.q[0] - e.r[0]), slope = e => e.f === 'left' ? .5 : -.5, reach = Math.min(130, name.length * 8 + 14);
    const hidden = (e, go) => [.1, .4, .7, 1].filter(k => { const along = go + 14 + reach * k, X = end(e)[0] + along, Y = end(e)[1] + 12 + along * slope(e); return M.at.some((_, i) => { const [a, b] = spot(i); return Math.abs(a - X) < 60 && Y > b - 106 && Y < b + (under(i) ? 62 : 24); }); }).length;
    const places = sides.flatMap(e => Array.from({ length: Math.max(1, Math.floor((wide(e) - reach - 14) / 10) + 1) }, (_, n) => ({ e, go: n * 10, worth: e.long - hidden(e, n * 10) * .6 + e.depth * .01 - n * .001 })));
    const { e, go } = places.reduce((a, b) => b.worth > a.worth ? b : a), from = [end(e)[0] + go, end(e)[1] + go * slope(e)];
    ground += `<g data-place="${s}">${sides.map(({ f, q, r }) => `<polygon points="${pts([q, r, [r[0], r[1] + t], [q[0], q[1] + t]])}" fill="var(--${cloud ? 'cloud' : 'edge'}-${f[0]})"/>`).join('')}<polygon points="${pts(ring.map(px))}" fill="var(--slab)"/></g>`;
    names += `<button type="button" class="place ${cloud ? 'cloud' : ''}" data-view="place:${s}" data-place="${s}" title="${esc(name)}" style="left:${from[0]}px;top:${from[1]}px;max-width:${wide(e) - go}px;transform:matrix(1,${slope(e)},0,1,0,0)">${esc(name)}</button>`;
  }
  M.ways.forEach((way, id) => {
    const q = way.map(px); let best = null, d1 = '', tip = '';
    for (let i = 0; i < q.length - 1; i++) {
      let [ax, ay] = q[i], [bx, by] = q[i + 1]; const ux = bx > ax ? 1 : -1, uy = by > ay ? .5 : -.5, last = i === q.length - 2;
      if (!i) { const g = uy > 0 ? 29 : 38; ax += ux * g; ay += uy * g; }
      if (last) { const g = uy > 0 ? 40 : 27; bx -= ux * g; by -= uy * g; tip = `<path d="M${bx} ${by}l${-ux * 12 - 2.5 * uy * 2} ${-uy * 12 + 5 * ux}l${5 * uy * 2} ${-10 * ux}z" class="tip"/>`; }
      d1 += `${i ? 'L' : `M${ax} ${ay}L`}${last ? `${bx - ux * 7} ${by - uy * 7}` : `${bx} ${by}`}`;
      if (!best || Math.abs(bx - ax) > best[2]) { const k = Math.abs(bx - ax) < 90 ? .64 : .5; best = [ax + (bx - ax) * k, ay + (by - ay) * k, Math.abs(bx - ax)]; }   // on a short line nearer the arrow, clear of the name at its start
    }
    wires += `<g class="wire" data-line="${id}"><path d="${d1}"/>${tip}</g>`;
    badges += `<span class="badge" data-badge="${id}" style="left:${best[0] - 12}px;top:${best[1] - 12}px" hidden></span>`;
  });
  const up = 56 * K, ph = Math.round(76 * K);
  M.at.map((_, i) => i).sort((a, b) => M.at[a][0] + M.at[a][1] - M.at[b][0] - M.at[b][1]).forEach(i => {
    const p = d.parts[i], [x, y] = spot(i), shape = shapeOf(p), top = (TOP[shape] || 49) * K;
    const below = under(i);
    const a = below ? up : Math.max(up, top + 43);
    parts += `<button type="button" class="part" data-view="part:${i}" data-part="${i}" style="left:${x - 88}px;top:${y - a}px;height:${a + ph - up + (below ? 35 : 0)}px"><svg class="shape" viewBox="-36 -56 72 76" width="${Math.round(72 * K)}" height="${ph}" style="top:${a - up}px" aria-hidden="true"><path class="spot" d="M0 -25 50 0 0 25 -50 0Z"/>${SHAPE[shape]}</svg><span class="name" style="${below ? 'bottom:0' : `top:${a - top - 43}px`}"><span><b>${esc(p.name)}</b><small>${esc(p.product)}</small></span></span></button>`;
  });
  const used = Object.keys(GROUP).filter(k => d.parts.some(p => groupOf(p) === k));
  const pill = (v, t) => `<button type="button" data-view="${v}">${esc(t)}</button>`;
  const talks = p => d.lines.filter(l => l.from === p.name).map(l => l.to).join(', ') || d.lines.filter(l => l.to === p.name).map(l => l.from).join(', ').replace(/^(?=.)/, 'Used by ');
  const own = d.parts.filter(p => p.place).length, others = d.parts.length - own;
  const all = [...d.parts].sort((a, b) => used.indexOf(groupOf(a)) - used.indexOf(groupOf(b)));
  return `<h1>How it connects</h1><p class="say">${plural(d.parts.length, 'part')}: ${own} of your own in ${plural(d.places.length, 'place')}${others ? `, ${others} run by others` : ''}.</p>
${d.flows.length ? `<div class="follow"><span id="follow">Follow what happens</span><div class="seg" role="group" aria-labelledby="follow">${pill('all', 'Everything')}${d.flows.map((f, i) => pill('flow:' + i, f.title)).join('')}</div></div>` : ''}
<div class="map ${M.panel ? '' : 'panel-in'} ${M.legend ? '' : 'legend-in'}"><div class="board"><div class="stage" tabindex="0" role="group" aria-label="Map of every part"><div class="world" style="width:${M.width}px;height:${M.height}px"><svg class="ground" width="${M.width}" height="${M.height}" aria-hidden="true">${ground}${wires}</svg>${names}${parts}${badges}</div></div>
<ul class="kinds" aria-label="Show one kind of part">${used.map(k => `<li><button type="button" data-view="kind:${k}">${pic(GROUP[k][2], 32)}<span>${GROUP[k][0]}</span><small>${d.parts.filter(p => groupOf(p) === k).length}</small></button></li>`).join('')}</ul></div>
<div class="info" aria-live="polite"></div></div>
<section><h2>Everything in it</h2><div class="scroll"><table class="t parts"><thead><tr><th>Part</th><th>What it is</th><th>What it does</th><th>Talks to</th><th>Code</th></tr></thead><tbody>${all.map(p => `<tr><th scope="row"><span>${pic(shapeOf(p), 32)}${esc(p.name)}</span></th><td>${esc(p.product)}<small>${GROUP[groupOf(p)][1]}</small></td><td>${esc(p.what)}</td><td>${esc(talks(p))}</td><td>${p.code ? `<code>${esc(p.code)}</code>` : ''}</td></tr>`).join('')}</tbody></table></div></section>`;
}

// light up one part, flow, kind or place; the rest steps back
function paint(el, d, view) {
  const [type, k] = view.split(':'), index = new Map(d.parts.map((p, i) => [p.name, i])), parts = new Set(), lines = new Set(), step = {};
  const line = i => { lines.add(i); parts.add(index.get(d.lines[i].from)); parts.add(index.get(d.lines[i].to)); };
  let info = null;
  const flow = type === 'flow' && d.flows[k], part = type === 'part' && d.parts[k];
  if (flow) {
    flow.steps.forEach((s, i) => s.lines.forEach(id => { (step[id] ||= []).push(i + 1); line(id); }));
    info = [flow.title, plural(flow.steps.length, 'step'), `<ol>${flow.steps.map((s, i) => `<li><span class="n">${i + 1}</span><span>${esc(s.text)}</span></li>`).join('')}</ol>`];
  } else if (part) {
    const near = d.lines.flatMap((l, i) => l.from === part.name || l.to === part.name ? [i] : []); parts.add(+k); near.forEach(line);
    info = [part.name, [part.product, part.place || 'Run by others'].filter(Boolean).join('. '), (part.what ? `<p>${esc(part.what)}</p>` : '') + `<ul>${near.map(i => d.lines[i]).map(l => `<li><span><b>${l.from === part.name ? `To ${esc(l.to)}` : `From ${esc(l.from)}`}:</b> ${esc(l.say)}</span><small>${esc(l.how)}</small></li>`).join('')}</ul>`];
  } else if (type === 'kind' && GROUP[k] || type === 'place' && d.places[k]) {
    d.parts.forEach((p, i) => { if (type === 'kind' ? groupOf(p) === k : p.place === d.places[k].name) parts.add(i); });
    if (type === 'place') d.lines.forEach((l, i) => { if (parts.has(index.get(l.from)) && parts.has(index.get(l.to))) lines.add(i); });
    info = [type === 'kind' ? GROUP[k][0] : d.places[k].name, plural(parts.size, 'part'), `<p>${esc([...new Set([...parts].map(i => d.parts[i].product || d.parts[i].name))].join(', '))}</p>`];
  }
  const all = !info, each = (s, f) => el.querySelectorAll(s).forEach(f);
  if (all) view = 'all';
  each('[data-view]', b => b.setAttribute('aria-pressed', b.dataset.view === view));
  each('[data-part]', b => b.classList.toggle('dim', !all && !parts.has(+b.dataset.part)));
  each('[data-place]', b => b.classList.toggle('dim', type === 'place' && !all && b.dataset.place !== k));
  each('[data-line]', g => { const on = lines.has(+g.dataset.line); g.classList.toggle('dim', !all && !on); g.classList.toggle('lit', on && !!(flow || part)); });
  each('[data-badge]', b => { const n = step[b.dataset.badge]; b.hidden = !n; b.textContent = n ? n.join(', ') : ''; });
  el.querySelector('.info').innerHTML = all ? '<p class="hint">Choose a part to see what it does and what it talks to.</p>'
    : `<section><header><div><h2>${esc(info[0])}</h2><span>${esc(info[1])}</span></div><button type="button" data-view="all" aria-label="Close"><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="m2 2 10 10M12 2 2 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></header>${info[2]}</section>`;
  return view;
}

function show(el, d, view, changed) {
  el.innerHTML = html(d);
  let now = paint(el, d, view);
  el.onclick = e => { const v = e.target.closest('[data-view]')?.dataset.view; if (v) changed(now = paint(el, d, v === now ? 'all' : v)); };
}
return { layout, show, pic, SHAPE, TOP, picOf: (p, w) => pic(shapeOf(p), w), runs: p => ['app', 'service'].includes(kindOf(p)[0]) };
})();
if (typeof module !== 'undefined') module.exports = DocsMap;
