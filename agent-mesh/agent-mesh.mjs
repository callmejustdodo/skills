#!/usr/bin/env node
// agent-mesh.mjs — 네 에이전트가 각자 일을 처리하고, 끝나면 다음 에이전트에게 핑을 보내는 터미널 ASCII 애니메이션.
// 의존성 없음 (Node 18+).
//
//   node agent-mesh.mjs                    실행 (q 종료 · space 일시정지 · +/- 속도)
//   node agent-mesh.mjs --speed 2          2배속으로 시작
//   node agent-mesh.mjs --seed 7           같은 흐름을 다시 보고 싶을 때
//   node agent-mesh.mjs --snapshot 8 --plain --size 100x34
//                                          8초 시점의 한 프레임만 출력 (확인용)

const USAGE = `usage: node agent-mesh.mjs [--speed N] [--seed N] [--snapshot SEC] [--size COLSxROWS] [--plain]`;

const argv = process.argv.slice(2);
const opt = { speed: 1, seed: Date.now() % 100000, snapshot: null, plain: false, size: null, help: false };
for (let i = 0; i < argv.length; i++) {
  const k = argv[i];
  if (k === '--speed') opt.speed = Number(argv[++i]) || 1;
  else if (k === '--seed') opt.seed = Number(argv[++i]) | 0;
  else if (k === '--snapshot') opt.snapshot = Number(argv[++i]) || 0;
  else if (k === '--size') opt.size = (argv[++i] || '').split('x').map(Number);
  else if (k === '--plain') opt.plain = true;
  else if (k === '-h' || k === '--help') opt.help = true;
}

// ── 색 ────────────────────────────────────────────────────────────
const MODE = opt.plain || process.env.NO_COLOR ? 'none'
  : /truecolor|24bit/i.test(process.env.COLORTERM || '') || process.env.TERM_PROGRAM === 'iTerm.app' ? 'rgb' : '256';

// 모노톤: 모든 색은 회색 단계. 에이전트는 이름과 형상으로 구분한다.
const BG = [10, 10, 10], PANEL = [19, 19, 19];
const WHITE = [236, 236, 236], GRAY = [122, 122, 122], DIM = [62, 62, 62];
const INK = [208, 208, 208], BRIGHT = [255, 255, 255], ALERT = [176, 176, 176];

const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * Math.max(0, Math.min(1, t))));

function to256(c) {
  const cube = [0, 95, 135, 175, 215, 255];
  const q = (v) => cube.reduce((best, cv, i) => (Math.abs(cv - v) < Math.abs(cube[best] - v) ? i : best), 0);
  const [r, g, b] = c.map(q);
  const gi = Math.max(0, Math.min(23, Math.round((c[0] + c[1] + c[2]) / 3 - 8) / 10 | 0));
  const gv = 8 + gi * 10;
  const dist = (a) => (a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2 + (a[2] - c[2]) ** 2;
  return dist([gv, gv, gv]) < dist([cube[r], cube[g], cube[b]]) ? 232 + gi : 16 + 36 * r + 6 * g + b;
}

const styles = new Map();
function S(fg, o = {}) {
  if (MODE === 'none') return '';
  const bg = o.bg || BG;
  const key = `${fg}|${bg}|${o.bold ? 1 : 0}${o.italic ? 1 : 0}`;
  let s = styles.get(key);
  if (s === undefined) {
    const c = (rgb, base) => (MODE === 'rgb' ? `${base};2;${rgb.join(';')}` : `${base};5;${to256(rgb)}`);
    s = `\x1b[0${o.bold ? ';1' : ''}${o.italic ? ';3' : ''};${c(fg, 38)};${c(bg, 48)}m`;
    styles.set(key, s);
  }
  return s;
}
const P = (fg, o = {}) => S(fg, { ...o, bg: PANEL }); // 카드 안쪽 배경
const RESET = MODE === 'none' ? '' : '\x1b[0m';

// ── 글자 폭 (한글·CJK는 2칸) ──────────────────────────────────────
function cw(cp) {
  if (cp < 32 || (cp >= 0x300 && cp <= 0x36f)) return 0;
  if ((cp >= 0x1100 && cp <= 0x115f) || (cp >= 0x2e80 && cp <= 0xa4cf) || (cp >= 0xac00 && cp <= 0xd7a3) ||
      (cp >= 0xf900 && cp <= 0xfaff) || (cp >= 0xfe30 && cp <= 0xfe4f) || (cp >= 0xff00 && cp <= 0xff60) ||
      (cp >= 0xffe0 && cp <= 0xffe6) || (cp >= 0x1f300 && cp <= 0x1faff)) return 2;
  return 1;
}
const width = (s) => { let w = 0; for (const ch of s) w += cw(ch.codePointAt(0)); return w; };
function fit(s, w) {
  if (w <= 0) return '';
  if (width(s) <= w) return s;
  let out = '', used = 0;
  for (const ch of s) {
    const n = cw(ch.codePointAt(0));
    if (used + n > w - 1) break;
    out += ch; used += n;
  }
  return out + '…';
}

// ── 화면 버퍼 ─────────────────────────────────────────────────────
class Screen {
  constructor(w, h) { this.w = w; this.h = h; this.ch = new Array(w * h); this.st = new Array(w * h); this.clear(); }
  clear() { this.ch.fill(' '); this.st.fill(S(WHITE)); }
  put(x, y, text, st) {
    for (const c of text) {
      const n = cw(c.codePointAt(0));
      if (n === 0) continue;
      if (y >= 0 && y < this.h && x >= 0 && x + n <= this.w) {
        const i = y * this.w + x;
        this.ch[i] = c; this.st[i] = st;
        if (n === 2) { this.ch[i + 1] = ''; this.st[i + 1] = st; } // 넓은 글자의 오른쪽 반
      }
      x += n;
    }
    return x;
  }
  rows() {
    const out = [];
    for (let y = 0; y < this.h; y++) {
      const lim = y === this.h - 1 ? this.w - 1 : this.w; // 마지막 칸을 비워 스크롤을 막는다
      let s = '', cur = null, skip = false;
      for (let x = 0; x < lim; x++) {
        const i = y * this.w + x;
        let c = this.ch[i];
        if (c === '') {
          if (skip) { skip = false; continue; }
          c = ' '; // 짝을 잃은 오른쪽 반
        } else {
          skip = false;
          if (cw(c.codePointAt(0)) === 2) {
            if (x + 1 < lim && this.ch[i + 1] === '') skip = true;
            else c = ' '; // 오른쪽 반이 덮여 쓰인 넓은 글자
          }
        }
        if (this.st[i] !== cur) { cur = this.st[i]; s += cur; }
        s += c;
      }
      out.push(s + RESET);
    }
    return out;
  }
}

// ── 에이전트 프로필 ───────────────────────────────────────────────
// 얼굴 대신 각자의 형상(form)이 카드 왼쪽에서 천천히 돈다.
const AGENTS = [
  { id: 'NOVA', role: 'ARCHITECT', title: 'Systems Architect', lv: 42, motto: '"Structure first."', color: INK, form: 'octahedron' },
  { id: 'BOLT', role: 'BUILDER', title: 'Full-stack Builder', lv: 37, motto: '"Commits over talk."', color: INK, form: 'tesseract' },
  { id: 'ECHO', role: 'REVIEWER', title: 'Code Reviewer', lv: 51, motto: '"Trust, but verify."', color: INK, form: 'ripple' },
  { id: 'VEGA', role: 'OPERATOR', title: 'Release Operator', lv: 33, motto: '"Zero downtime."', color: INK, form: 'gyre' },
];
// 제목과 허브에 쓰는 은은한 명암 물결
const grad = (t) => mix([96, 96, 96], [250, 250, 250], 0.5 + 0.5 * Math.sin(t * Math.PI * 2));

// ── 형상: 점자 한 글자를 2×4 도트로 써서 회전하는 도형을 그린다 ──────────
// 카드가 넓으면 11×7칸(22×28 도트), 좁으면 9×5칸(18×20 도트).
// 점자 도트는 거의 정사각형이라 비율 보정이 필요 없다.
const BRAILLE = [[0x01, 0x08], [0x02, 0x10], [0x04, 0x20], [0x40, 0x80]]; // [도트 행][도트 열]

const rotX = ([x, y, z], a) => [x, y * Math.cos(a) - z * Math.sin(a), y * Math.sin(a) + z * Math.cos(a)];
const rotY = ([x, y, z], a) => [x * Math.cos(a) + z * Math.sin(a), y, -x * Math.sin(a) + z * Math.cos(a)];

const OCTA = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
const OCTA_EDGES = [];
for (let i = 0; i < 6; i++) for (let j = i + 1; j < 6; j++) if (i >> 1 !== j >> 1) OCTA_EDGES.push([i, j]);

const TESS = Array.from({ length: 16 }, (_, i) => [0, 1, 2, 3].map((b) => ((i >> b) & 1 ? 1 : -1)));
const TESS_EDGES = [];
for (let i = 0; i < 16; i++) for (let b = 0; b < 4; b++) if ((i ^ (1 << b)) > i) TESS_EDGES.push([i, i ^ (1 << b)]);

// 원을 N개의 꼭짓점과 이어진 변으로 만들어 pts/edges에 덧붙인다
function ring(pts, edges, N, at) {
  const base = pts.length;
  for (let i = 0; i < N; i++) {
    pts.push(at((i / N) * Math.PI * 2));
    edges.push([base + i, base + ((i + 1) % N)]);
  }
}

const FORMS = {
  // NOVA: 기울어진 채 도는 정팔면체
  octahedron: (t) => ({ pts: OCTA.map((p) => rotX(rotY(p, t), 0.55 + 0.3 * Math.sin(t * 0.7))), edges: OCTA_EDGES }),
  // BOLT: 4차원 초입방체(테서랙트)를 3차원으로 내려 투영
  tesseract: (t) => ({
    // XW 평면 회전 하나만 써서 안쪽 입방체가 바깥으로 뒤집혀 나오는 고전적인 움직임을 만든다
    pts: TESS.map(([x, y, z, w]) => {
      const x4 = x * Math.cos(t) - w * Math.sin(t), w4 = x * Math.sin(t) + w * Math.cos(t);
      const f = 1.25 / (2.4 - w4);
      return rotX(rotY([x4 * f, y * f, z * f], 0.6 + t * 0.25), 0.45);
    }),
    edges: TESS_EDGES,
  }),
  // ECHO: 비스듬한 수면 위로 끝없이 퍼져 나가는 파문과, 그 위에 떠 있는 점
  ripple: (t) => {
    const pts = [], edges = [];
    for (let k = 0; k < 3; k++) {
      const r = 0.15 + 0.9 * ((t * 0.35 + k / 3) % 1);
      // 네 번째 값은 밝기: 멀리 퍼질수록 희미해진다
      ring(pts, edges, 36, (th) => [...rotX([Math.cos(th) * r, -0.3, Math.sin(th) * r], 0.85), 1.15 - r]);
    }
    pts.push([...rotX([0, 0.5 + 0.08 * Math.sin(t * 2), 0], 0.85), 1]);
    edges.push([pts.length - 1, pts.length - 1]);
    return { pts, edges };
  },
  // VEGA: 서로 다른 속도로 도는 세 개의 고리와 가운데 핵
  gyre: (t) => {
    const pts = [], edges = [];
    for (let k = 0; k < 3; k++) {
      ring(pts, edges, 28, (th) => rotY(rotX([Math.cos(th) * 0.95, Math.sin(th) * 0.95, 0], t * (0.8 + k * 0.35) + k * 1.1), k * 2.1 + t * 0.3));
    }
    pts.push([0, 0, 1]);
    edges.push([pts.length - 1, pts.length - 1]);
    return { pts, edges };
  },
};

// ── 일감 ──────────────────────────────────────────────────────────
const FEATURES = ['login', 'payments', 'dark mode', 'invite links', '2FA', 'live chat', 'file upload', 'dashboard', 'CSV export', 'search', 'notifications', 'onboarding'];
const KIND = { design: 'Design', build: 'Build', fix: 'Fix', review: 'Review', deploy: 'Ship' };
const STEPS = {
  design: ['gathering requirements', 'modeling the domain', 'drafting API contract', 'weighing trade-offs', 'writing the spec'],
  build: ['scaffolding', 'writing handlers', 'unit tests', 'edge cases', 'refactoring'],
  fix: ['addressing review notes', 'adding tests', 're-verifying'],
  review: ['reading the diff', 'security pass', 'running tests', 'writing comments'],
  deploy: ['building image', 'staging rollout', 'canary 10%', 'health checks', 'production rollout'],
};
const DUR = { design: [4, 6], build: [5, 7.5], fix: [2.5, 3.5], review: [3, 4.5], deploy: [3.5, 5] };
const FLASH = 0.7;        // 핑을 받은 카드가 번쩍이는 시간 (초)
const PACKET_SPEED = 26;  // 핑이 1초에 지나가는 칸 수

function mulberry32(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rand = mulberry32(opt.seed);
const between = (lo, hi) => lo + rand() * (hi - lo);

// ── 시뮬레이션 ────────────────────────────────────────────────────
const agents = AGENTS.map((d, slot) => ({
  ...d, slot, state: 'idle', job: null, el: 0, dur: 1, doneT: 0, inbox: [],
  done: 0, sent: 0, recv: 0, flash: 0, flashFrom: null, flashTone: null, talk: 0, hist: [],
  phase: between(0, 6),
}));
const [NOVA, BOLT, ECHO, VEGA] = agents;
let packets = [], simT = 0, nextFeature = 0, release = 0;
const logs = [];
const stats = { tasks: 0, pings: 0 };

function begin(a, job, progress = 0) {
  a.job = job; a.state = 'work';
  a.dur = between(...DUR[job.kind]); a.el = a.dur * progress;
}

function send(from, to, msg, job, tone) {
  packets.push({ from, to, job, tone, pos: 0 });
  from.sent++; from.talk = 0.5; stats.pings++;
  if (msg) logs.push({ t: simT, from, to, msg, tone });
}

function handoff(a) {
  const { feature: f, kind, rework } = a.job;
  if (kind === 'design') {
    send(a, BOLT, `${f}: design ready · please build`, { feature: f, kind: 'build', rework: 0 });
  } else if (kind === 'build' || kind === 'fix') {
    send(a, ECHO, kind === 'fix' ? `${f}: fixes in · re-review please` : `${f}: built · review please`, { feature: f, kind: 'review', rework });
  } else if (kind === 'review') {
    if (rework === 0 && rand() < 0.3) {
      send(a, BOLT, `${f}: changes requested · ${2 + Math.floor(rand() * 4)} comments`, { feature: f, kind: 'fix', rework: 1 }, 'warn');
    } else {
      send(a, VEGA, `${f}: approved · clear to ship`, { feature: f, kind: 'deploy', rework: 0 });
    }
  } else {
    // 배포가 끝나면 모두에게 알린다
    for (const t of agents) if (t !== a) send(a, t, null, null, 'ship');
    logs.push({ t: simT, from: a, to: 'ALL', msg: `${f} v1.${++release}.0 shipped`, tone: 'ship' });
  }
  if (logs.length > 60) logs.splice(0, logs.length - 60);
}

const queued = (a) => a.inbox.length + packets.filter((p) => p.to === a && p.job).length;

function tryStart(a) {
  let job = a.inbox.shift();
  // NOVA는 BOLT 앞에 쌓인 일이 없을 때만 다음 기능을 설계한다
  if (!job && a === NOVA && queued(BOLT) === 0) {
    job = { feature: FEATURES[nextFeature++ % FEATURES.length], kind: 'design', rework: 0 };
  }
  if (job) begin(a, job);
}

function step(dt) {
  simT += dt;
  for (const a of agents) {
    a.flash = Math.max(0, a.flash - dt);
    a.talk = Math.max(0, a.talk - dt);
    // 형상의 회전: 일할 때 보통, 끝낸 순간 빠르게, 쉴 때 느리게, 핑을 받으면 휙 돈다
    a.phase += dt * ((a.state === 'work' ? 0.9 : a.state === 'done' ? 2.2 : 0.25) + 3 * a.flash);

    if (a.state === 'work') {
      a.el += dt;
      if (a.el >= a.dur) {
        a.el = a.dur; a.state = 'done'; a.doneT = 0.8;
        a.done++; stats.tasks++;
        a.hist.push(a.dur);
        if (a.hist.length > 8) a.hist.shift();
      }
    } else if (a.state === 'done') {
      a.doneT -= dt;
      if (a.doneT <= 0) { handoff(a); a.state = 'idle'; a.job = null; }
    }
    if (a.state === 'idle') tryStart(a);
  }
  for (const p of packets) {
    p.pos += dt * PACKET_SPEED;
    if (p.pos >= (L ? route(p.from, p.to).length : 24) - 1) {
      p.arrived = true;
      p.to.recv++; p.to.flash = FLASH; p.to.flashFrom = p.from; p.to.flashTone = p.tone;
      if (p.job) p.to.inbox.push(p.job);
    }
  }
  packets = packets.filter((p) => !p.arrived);
}

function advance(dt) {
  while (dt > 0) { const h = Math.min(dt, 0.05); step(h); dt -= h; }
}

// 시작하자마자 넷 다 바쁘도록 진행 중인 일을 하나씩 쥐여준다
begin(VEGA, { feature: 'onboarding', kind: 'deploy', rework: 0 }, 0.55);
begin(ECHO, { feature: 'notifications', kind: 'review', rework: 1 }, 0.35);
begin(BOLT, { feature: 'search', kind: 'build', rework: 0 }, 0.2);
begin(NOVA, { feature: FEATURES[nextFeature++], kind: 'design', rework: 0 });
logs.push({ t: 0, from: null, msg: 'mesh online · 4 agents connected' });

// ── 레이아웃 ──────────────────────────────────────────────────────
// NOVA(좌상) → BOLT(우상) → ECHO(우하) → VEGA(좌하) 시계 방향으로 일이 흐른다.
// 카드 사이의 십자 모양 선이 핑이 지나가는 길이다.
let L = null;
function layout(C, R) {
  const compact = R < 31;
  const cardH = compact ? 7 : 9, headH = compact ? 1 : 2, vGap = 3;
  const cardW = Math.min(44, Math.floor((C - 14) / 2));
  const yT = headH + 1, yB = yT + cardH + vGap;
  if (cardW < 33 || yB + cardH + 1 > R) return null;
  const gap = Math.min(24, C - 2 * cardW - 2);
  const totalW = 2 * cardW + gap, x0 = Math.floor((C - totalW) / 2), xR = x0 + cardW + gap;
  const midT = yT + (cardH >> 1), midB = yB + (cardH >> 1);
  const slots = [
    { x: x0, y: yT, side: 'L', row: 'T' },
    { x: xR, y: yT, side: 'R', row: 'T' },
    { x: xR, y: yB, side: 'R', row: 'B' },
    { x: x0, y: yB, side: 'L', row: 'B' },
  ];
  for (const s of slots) s.port = [s.side === 'L' ? x0 + cardW - 1 : xR, s.row === 'T' ? midT : midB];
  const below = yB + cardH;
  const logY = below + (R - below - 1 >= 8 ? 1 : 0);
  const big = !compact && cardW >= 40; // 형상을 크게 그리고 글은 모두 오른쪽 칸에
  return { compact, big, fw: big ? 11 : 9, fh: big ? 7 : 5,
           cardW, cardH, x0, totalW, midT, midB, slots, logY, logH: R - 1 - logY,
           hubX: x0 + cardW + (gap >> 1), hubY: yT + cardH + (vGap >> 1) };
}

function arm(s) { // 카드의 포트에서 가운데 세로선까지
  const y = s.port[1], cells = [];
  if (s.side === 'L') for (let x = s.port[0] + 1; x < L.hubX; x++) cells.push([x, y]);
  else for (let x = s.port[0] - 1; x > L.hubX; x--) cells.push([x, y]);
  return cells;
}
const junction = (row) => [L.hubX, row === 'T' ? L.midT : L.midB];
function spine(fromRow) {
  const cells = [];
  if (fromRow === 'T') for (let y = L.midT + 1; y < L.midB; y++) cells.push([L.hubX, y]);
  else for (let y = L.midB - 1; y > L.midT; y--) cells.push([L.hubX, y]);
  return cells;
}
function route(a, b) {
  const sa = L.slots[a.slot], sb = L.slots[b.slot];
  const path = [...arm(sa), junction(sa.row)];
  if (sa.row !== sb.row) path.push(...spine(sa.row), junction(sb.row));
  return path.concat(arm(sb).reverse());
}

function perimeter(x, y, w, h) {
  const p = [];
  for (let i = 0; i < w; i++) p.push([x + i, y]);
  for (let j = 1; j < h; j++) p.push([x + w - 1, y + j]);
  for (let i = w - 2; i >= 0; i--) p.push([x + i, y + h - 1]);
  for (let j = h - 2; j >= 1; j--) p.push([x, y + j]);
  return p;
}

// ── 그리기 ────────────────────────────────────────────────────────
let speed = opt.speed, paused = false;
const START = opt.snapshot == null ? Date.now() : new Date(2026, 0, 1, 9, 0, 0).getTime();
const pad2 = (v) => String(v).padStart(2, '0');
const clock = (t) => { const d = new Date(START + t * 1000); return `${pad2(d.getHours())}:${pad2(d.getMinutes())}:${pad2(d.getSeconds())}`; };
const mmss = (t) => `${pad2(Math.floor(t / 60))}:${pad2(Math.floor(t % 60))}`;
const toneColor = (tone) => (tone === 'ship' ? BRIGHT : tone === 'warn' ? ALERT : WHITE);
const SPIN = '⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏';
const EIGHTHS = ' ▏▎▍▌▋▊▉';

function drawHeader(scr) {
  const x0 = L.x0, x1 = L.x0 + L.totalW;
  const segs = [['✓ ', GRAY], [String(stats.tasks), WHITE], [' done  ', GRAY], ['⇄ ', GRAY], [String(stats.pings), WHITE],
                [' pings  ', GRAY], ['⏱ ', GRAY], [mmss(simT), WHITE]];
  if (speed !== 1) segs.push([`  x${speed}`, GRAY]);
  if (paused) segs.push(['  ⏸ PAUSED', ALERT]);
  let rx = x1 - segs.reduce((n, [t]) => n + width(t), 0);
  const statsX = rx;
  for (const [t, c] of segs) rx = scr.put(rx, 0, t, S(c, { bold: c !== GRAY }));

  let cx = scr.put(x0, 0, '◢◤ ', S(DIM));
  const title = 'AGENT MESH';
  [...title].forEach((ch, i) => {
    cx = scr.put(cx, 0, ch, S(grad((i / title.length) * 0.6 + simT * 0.12), { bold: true }));
    cx = scr.put(cx, 0, ' ', S(WHITE));
  });
  cx = scr.put(cx, 0, '◥◣', S(DIM));
  const sub = '4 agents · live';
  if (cx + 2 + width(sub) < statsX - 1) scr.put(cx + 2, 0, sub, S(GRAY));

  if (!L.compact) { // 제목 아래를 훑고 지나가는 빛
    const n = L.totalW, head = ((simT * 30) % (n + 20)) - 10;
    for (let i = 0; i < n; i++) {
      const d = Math.abs(i - head);
      scr.put(x0 + i, 1, '─', S(d < 10 ? mix(grad(i / n), DIM, d / 10) : DIM));
    }
  }
}

function drawBar(scr, x, y, w, prog, a) {
  const bw = w - 5, fill = prog * bw;
  const shine = (simT * 14) % (fill + 8);
  for (let i = 0; i < bw; i++) {
    const f = Math.max(0, Math.min(1, fill - i));
    let ch = '░', c = mix(DIM, PANEL, 0.35);
    if (f >= 1 || Math.floor(f * 8) > 0) {
      ch = f >= 1 ? '█' : EIGHTHS[Math.floor(f * 8)];
      c = a.state === 'done' ? BRIGHT : mix(mix(a.color, PANEL, 0.5), a.color, i / Math.max(1, fill));
      if (a.state === 'work' && Math.abs(i - shine) < 1.5) c = mix(c, WHITE, 0.45);
    }
    scr.put(x + i, y, ch, P(c));
  }
  scr.put(x + bw + 1, y, `${String(Math.round(prog * 100)).padStart(3)}%`, P(a.state === 'done' ? BRIGHT : WHITE, { bold: true }));
}

function drawForm(scr, a, ox, oy) {
  const EW = L.fw, EH = L.fh, DW = EW * 2, DH = EH * 4;
  const zbuf = new Float32Array(DW * DH).fill(-9), gbuf = new Float32Array(DW * DH);
  const plot = (x, y, z, g = 1) => {
    x = Math.round(x); y = Math.round(y);
    if (x < 0 || y < 0 || x >= DW || y >= DH) return;
    const i = y * DW + x;
    if (z > zbuf[i]) { zbuf[i] = z; gbuf[i] = g; }
  };
  const line = (p, q) => {
    const n = Math.ceil(Math.max(Math.abs(q[0] - p[0]), Math.abs(q[1] - p[1]))) || 1;
    for (let k = 0; k <= n; k++) {
      const t = k / n, at = (i) => p[i] + (q[i] - p[i]) * t;
      plot(at(0), at(1), at(2), at(3));
    }
  };

  // 쉴 때는 작게 웅크리고, 끝낸 순간 맥박치고, 핑을 받으면 부푼다
  const beat = a.state === 'done' ? 0.08 * Math.sin((0.8 - a.doneT) * 12) : 0;
  const scale = (a.state === 'idle' ? 0.8 : 1) + beat + 0.2 * (a.flash / FLASH);
  const cx = (DW - 1) / 2, cy = (DH - 1) / 2;
  const reach = 3.2 * (Math.min(DW, DH) / 2 - 0.5); // 단위 도형이 칸을 꽉 채우는 투영 배율
  const project = ([x, y, z, g = 1]) => { const k = (scale * reach) / (3.4 - z); return [cx + x * k, cy - y * k, z, g]; };

  const { pts, edges } = FORMS[a.form](a.phase);
  const pp = pts.map(project);
  for (const [i, j] of edges) line(pp[i], pp[j]);
  if (a.talk > 0) { // 핑을 보낸 직후 퍼져 나가는 파문
    const r = 3 + (1 - a.talk / 0.5) * (Math.max(DW, DH) / 2);
    for (let k = 0; k < 56; k++) { const th = (k / 56) * Math.PI * 2; plot(cx + Math.cos(th) * r, cy + Math.sin(th) * r, 2); }
  }

  // 도트를 점자 글자로 접고, 칸마다 가장 앞에 있는 도트의 깊이로 밝기를 정한다
  for (let ry = 0; ry < EH; ry++) {
    for (let rx = 0; rx < EW; rx++) {
      let bits = 0, z = -9, g = 1;
      for (let r = 0; r < 4; r++) {
        for (let c = 0; c < 2; c++) {
          const i = (ry * 4 + r) * DW + rx * 2 + c;
          if (zbuf[i] > -9) {
            bits |= BRAILLE[r][c];
            if (zbuf[i] > z) { z = zbuf[i]; g = gbuf[i]; }
          }
        }
      }
      if (!bits) continue;
      let col = z >= 2 ? mix(a.color, WHITE, 0.55)
        : mix(mix(a.color, PANEL, 0.45), mix(a.color, WHITE, 0.45), (z + 1.1) / 2.2);
      col = mix(col, PANEL, (1 - g) * 0.85);
      if (a.state === 'idle') col = mix(col, PANEL, 0.3);
      if (a.flash > 0) col = mix(col, toneColor(a.flashTone), (a.flash / FLASH) * 0.8);
      scr.put(ox + rx, oy + ry, String.fromCharCode(0x2800 + bits), P(col));
    }
  }
}

function drawCard(scr, a) {
  const s = L.slots[a.slot], { x, y } = s, w = L.cardW, h = L.cardH;
  for (let r = 1; r < h - 1; r++) scr.put(x + 1, y + r, ' '.repeat(w - 2), P(WHITE));

  // 테두리: 일하는 동안 둘레를 따라 빛이 돌고, 핑을 받으면 번쩍인다
  const base = mix(a.color, PANEL, 0.6);
  const per = perimeter(x, y, w, h), n = per.length, head = (simT * 20) % n;
  per.forEach(([px, py], k) => {
    let c = base;
    if (a.state === 'work') { const d = (head - k + n) % n; if (d < 10) c = mix(mix(a.color, WHITE, 0.35), base, d / 10); }
    else if (a.state === 'done') c = a.color;
    if (a.flash > 0) c = mix(c, toneColor(a.flashTone), a.flash / FLASH);
    let ch = py === y ? (px === x ? '╭' : px === x + w - 1 ? '╮' : '─')
      : py === y + h - 1 ? (px === x ? '╰' : px === x + w - 1 ? '╯' : '─') : '│';
    if (px === s.port[0] && py === s.port[1]) ch = s.side === 'L' ? '├' : '┤';
    scr.put(px, py, ch, P(c));
  });
  scr.put(x + 2, y, ` ${a.id} `, P(a.flash > 0 ? WHITE : a.color, { bold: true }));
  const role = ` ${a.role} `;
  scr.put(x + w - 2 - role.length, y, role, P(mix(a.color, PANEL, 0.3)));

  drawForm(scr, a, x + 2, y + 1);

  // 프로필과 지금 하는 일
  const tx = x + L.fw + 4, tw = w - L.fw - 6;
  let r = y + 1;
  let cx = scr.put(tx, r, `LV.${a.lv}`, P(a.color, { bold: true }));
  scr.put(cx + 1, r, fit(a.title, tx + tw - cx - 1), P(mix(WHITE, PANEL, 0.2)));
  r++;
  if (!L.compact) { scr.put(tx, r, fit(a.motto, tw), P(mix(WHITE, PANEL, 0.5), { italic: true })); r++; }
  if (a.job) {
    const done = a.state === 'done', prog = done ? 1 : a.el / a.dur;
    scr.put(tx, r, done ? '✓' : SPIN[Math.floor(simT * 12) % SPIN.length], P(done ? BRIGHT : a.color, { bold: true }));
    scr.put(tx + 2, r, fit(`${KIND[a.job.kind]} ${a.job.feature}`, tw - 2), P(WHITE, { bold: true }));
    r++;
    const steps = STEPS[a.job.kind];
    const sub = done ? 'done!' :steps[Math.min(steps.length - 1, Math.floor(prog * steps.length))] + '.'.repeat(1 + (Math.floor(simT * 3) % 3));
    scr.put(tx, r, '└', P(GRAY));
    scr.put(tx + 2, r, fit(sub, tw - 2), P(done ? BRIGHT : mix(WHITE, PANEL, 0.35)));
    r++;
    drawBar(scr, tx, r, tw, prog, a);
  } else {
    scr.put(tx, r, '◌', P(GRAY));
    scr.put(tx + 2, r, 'no task', P(GRAY));
    r++;
    scr.put(tx, r, '└', P(DIM));
    scr.put(tx + 2, r, fit(a === NOVA ? "waiting on BOLT's queue" : 'waiting for a ping', tw - 2), P(GRAY));
    r++;
    drawBar(scr, tx, r, tw, 0, a);
  }

  // 상태 줄 (형상이 작으면 그 아래 카드 전체 폭을 쓴다)
  const inCol = L.compact || L.big;
  const sx = inCol ? tx : x + 2, sw = inCol ? tw : w - 4, sy = L.compact ? y + 5 : y + 6;
  if (a.flash > 0) { // 색이 없으니 무슨 핑인지 글자로 알린다
    const kind = a.flashTone === 'ship' ? 'SHIP' : a.flashTone === 'warn' ? 'REWORK' : 'PING';
    cx = scr.put(sx, sy, `◀ ${kind}`, P(BRIGHT, { bold: true }));
    cx = scr.put(cx, sy, ' from ', P(GRAY));
    cx = scr.put(cx, sy, a.flashFrom.id, P(a.flashFrom.color, { bold: true }));
  } else if (a.state === 'work') {
    cx = scr.put(sx, sy, '● ', P(a.color));
    cx = scr.put(cx, sy, 'working', P(a.color, { bold: true }));
    if (!L.compact) cx = scr.put(cx, sy, `  ${a.el.toFixed(1)}s`, P(GRAY));
  } else if (a.state === 'done') {
    cx = scr.put(sx, sy, L.compact ? '✓ done' : '✓ done → pinging', P(BRIGHT, { bold: true }));
  } else {
    cx = scr.put(sx, sy, '◌ idle', P(GRAY));
  }
  const q = a.inbox.length;
  const boxes = '▮'.repeat(Math.min(q, 3)) + '▯'.repeat(Math.max(0, 3 - q)) + (q > 3 ? `+${q - 3}` : '');
  const label = L.compact ? '' : 'inbox ';
  const rx = sx + sw - width(label + boxes);
  if (rx > cx) {
    scr.put(rx, sy, label, P(GRAY));
    scr.put(rx + label.length, sy, boxes, P(q ? a.color : DIM));
  }

  // 누적 기록과 작업 속도 스파크라인
  if (!L.compact) {
    const cy = y + 7;
    cx = sx;
    for (const [icon, val] of [['✓', a.done], ['↗', a.sent], ['↙', a.recv]]) {
      cx = scr.put(cx, cy, `${icon} `, P(GRAY));
      cx = scr.put(cx, cy, String(val), P(WHITE, { bold: true })) + 2;
    }
    const room = sx + sw - cx;
    let spark = a.hist.map((d) => '▁▂▃▄▅▆▇█'[Math.min(7, Math.floor(d))]).join('');
    if (spark.length + 5 > room) spark = spark.slice(-Math.max(0, room - 5));
    if (spark) {
      const px = sx + sw - spark.length;
      scr.put(px - 5, cy, 'pace ', P(DIM));
      scr.put(px, cy, spark, P(mix(a.color, PANEL, 0.2)));
    }
  }
}

function drawMesh(scr) {
  const lane = mix(GRAY, BG, 0.45);
  for (const s of L.slots) for (const [x, y] of arm(s)) scr.put(x, y, '─', S(lane));
  for (const [x, y] of spine('T')) scr.put(x, y, '│', S(lane));
  scr.put(L.hubX, L.midT, '┬', S(lane));
  scr.put(L.hubX, L.midB, '┴', S(lane));
  const live = packets.length, pulse = 0.5 + 0.5 * Math.sin(simT * 5);
  scr.put(L.hubX, L.hubY, '◆', S(live ? mix(WHITE, grad(simT * 0.3), pulse * 0.5) : mix(DIM, GRAY, pulse), { bold: live > 0 }));
  scr.put(L.hubX - 6, L.hubY, 'MESH', S(DIM));
  scr.put(L.hubX + 2, L.hubY, live ? `${live} in-flight` : 'quiet', S(live ? GRAY : DIM));
}

function drawPackets(scr) {
  const TRAIL = ['●', '•', '∙', '·'];
  for (const p of packets) {
    const path = route(p.from, p.to), head = Math.min(path.length - 1, Math.floor(p.pos));
    const c0 = p.tone ? toneColor(p.tone) : p.from.color;
    for (let k = TRAIL.length - 1; k >= 0; k--) {
      if (head - k < 0) continue;
      const [x, y] = path[head - k];
      const ch = k === 0 && p.tone === 'warn' ? '◆' : TRAIL[k]; // 수정 요청은 모양으로 구분
      scr.put(x, y, ch, S(k === 0 ? mix(c0, WHITE, 0.35) : mix(c0, BG, k * 0.2), { bold: k === 0 }));
    }
  }
}

function drawLog(scr) {
  const x = L.x0, y = L.logY, w = L.totalW, h = L.logH;
  const edge = mix(GRAY, BG, 0.5);
  scr.put(x, y, `╭${'─'.repeat(w - 2)}╮`, S(edge));
  for (let r = 1; r < h - 1; r++) { scr.put(x, y + r, '│', S(edge)); scr.put(x + w - 1, y + r, '│', S(edge)); }
  scr.put(x, y + h - 1, `╰${'─'.repeat(w - 2)}╯`, S(edge));
  scr.put(x + 2, y, ' PING LOG ', S(GRAY, { bold: true }));

  const rows = h - 2, items = logs.slice(-rows), end = x + w - 2;
  items.forEach((e, i) => {
    const fade = Math.min(0.65, (items.length - 1 - i) * 0.13);
    const ly = y + 1 + (rows - items.length) + i; // 최신 줄이 맨 아래
    let cx = scr.put(x + 2, ly, clock(e.t), S(mix(GRAY, BG, fade)));
    if (!e.from) { // 시스템 메시지
      cx = scr.put(cx + 2, ly, 'MESH', S(mix(GRAY, BG, fade), { bold: true }));
      scr.put(cx + 11, ly, fit(e.msg, end - cx - 11), S(mix(GRAY, BG, fade)));
      return;
    }
    cx = scr.put(cx + 2, ly, e.from.id, S(mix(e.from.color, BG, fade), { bold: true }));
    cx = scr.put(cx + 1, ly, '━━▶', S(mix(e.from.color, BG, fade + 0.25)));
    const to = e.to === 'ALL' ? ['ALL ', WHITE] : [e.to.id, e.to.color];
    cx = scr.put(cx + 1, ly, to[0], S(mix(to[1], BG, fade), { bold: true }));
    scr.put(cx + 2, ly, fit(e.msg, end - cx - 2), S(mix(e.tone ? toneColor(e.tone) : mix(WHITE, BG, 0.15), BG, fade)));
  });
}

function drawFooter(scr) {
  const y = scr.h - 1;
  let cx = L.x0;
  for (const [key, label] of [['q', ' quit   '], ['space', ' pause   '], ['+/-', ' speed']]) {
    cx = scr.put(cx, y, key, S(WHITE, { bold: true }));
    cx = scr.put(cx, y, label, S(DIM));
  }
  const seed = `seed ${opt.seed}`;
  scr.put(L.x0 + L.totalW - seed.length - 1, y, seed, S(DIM));
}

function draw(scr) {
  scr.clear();
  if (!L) {
    const msg = `Make the window at least 80×24 (now ${scr.w}×${scr.h})`;
    scr.put(Math.max(0, (scr.w - width(msg)) >> 1), scr.h >> 1, msg, S(ALERT, { bold: true }));
    return;
  }
  drawHeader(scr);
  for (const a of agents) drawCard(scr, a);
  drawMesh(scr);
  drawPackets(scr);
  if (L.logH >= 3) drawLog(scr);
  drawFooter(scr);
}

// ── 실행 ──────────────────────────────────────────────────────────
if (opt.help) {
  console.log(USAGE);
  process.exit(0);
}

if (opt.snapshot != null) {
  const [C, R] = opt.size || [100, 34];
  L = layout(C, R);
  advance(opt.snapshot);
  const scr = new Screen(C, R);
  draw(scr);
  process.stdout.write(scr.rows().join('\n') + '\n');
  process.exit(0);
}

const out = process.stdout;
if (!out.isTTY) {
  console.error('Run this in a terminal. To print one frame instead: node agent-mesh.mjs --snapshot 8 --plain');
  process.exit(1);
}

let scr, prev = [];
function fitScreen() {
  const [C, R] = opt.size || [out.columns || 80, out.rows || 24];
  L = layout(C, R);
  scr = new Screen(C, R);
  prev = [];
  out.write(`${S(WHITE)}\x1b[2J`);
}

function restore() {
  out.write('\x1b[0m\x1b[?7h\x1b[?25h\x1b[?1049l');
  if (process.stdin.isTTY) process.stdin.setRawMode(false);
}
function quit() {
  clearInterval(timer);
  restore();
  process.exit(0);
}

// 대체 화면 + 커서 숨김 + 자동 줄바꿈 끔 (터미널이 글자 폭을 다르게 세도 줄이 넘쳐 스크롤되지 않게)
out.write('\x1b[?1049h\x1b[?25l\x1b[?7l');
fitScreen();
out.on('resize', fitScreen);

let last = performance.now(), frame = 0;
const timer = setInterval(() => {
  const now = performance.now(), dt = Math.min(0.1, (now - last) / 1000);
  last = now;
  if (!paused) advance(dt * speed);
  draw(scr);
  const rows = scr.rows();
  if (++frame % 48 === 0) prev = []; // 2초마다 전체를 다시 그려 어긋난 줄을 바로잡는다
  let buf = '';
  rows.forEach((row, y) => { if (row !== prev[y]) buf += `\x1b[${y + 1};1H${row}`; });
  prev = rows;
  if (buf) out.write(buf);
}, 1000 / 24);

process.on('SIGINT', quit);
process.on('SIGTERM', quit);
process.on('uncaughtException', (e) => { restore(); console.error(e); process.exit(1); });

if (process.stdin.isTTY) {
  process.stdin.setRawMode(true);
  process.stdin.setEncoding('utf8');
  process.stdin.resume();
  process.stdin.on('data', (k) => {
    if (k === 'q' || k === 'Q' || k === '\u0003' || k === '\u001b') quit();
    else if (k === ' ') paused = !paused;
    else if (k === '+' || k === '=') speed = Math.min(4, speed + 0.5);
    else if (k === '-' || k === '_') speed = Math.max(0.5, speed - 0.5);
  });
}
