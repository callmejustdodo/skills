#!/usr/bin/env node
// 설치된 Chrome을 직접 띄워(DevTools 프로토콜) 스크린샷, 측정, 동작 확인을 한다. Claude Code와 Codex 어디서나 같다.
// Node 22 이상, 의존성 없음. Chrome 경로는 CHROME_BIN으로 바꿀 수 있다.
//
//   node browser.mjs shot <url> --out top.png [--width 1440] [--height 900] [--scroll 0,900] [--clip x,y,w,h] [--wait 3000]
//   node browser.mjs measure <url> [--width 1440]
//   node browser.mjs eval <url> --js "return document.title" [--width 390] [--wait 1500]
//
// shot     --scroll에 값이 여러 개면 파일 이름 뒤에 -y<값>을 붙여 여러 장 저장한다. --clip은 첫 화면 기준 CSS 픽셀.
// measure  제목과 본문 글꼴, 글자색, 화면 면적 기준 바탕색을 JSON으로 출력한다.
// eval     --js 코드를 async 함수 안에서 실행하고(return 값 출력), 콘솔 오류와 예외를 함께 보고한다.
//          오류가 하나라도 있으면 종료 코드 1.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, parse } from 'node:path';

const CANDIDATES = [
  process.env.CHROME_BIN,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
];

function parseArgs(argv) {
  const [cmd, url, ...rest] = argv;
  const opts = {};
  for (let i = 0; i < rest.length; i++) {
    if (rest[i].startsWith('--')) opts[rest[i].slice(2)] = rest[i + 1]?.startsWith('--') ? true : rest[++i];
  }
  return { cmd, url, opts };
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function launch(width, height) {
  const bin = CANDIDATES.find(c => c && existsSync(c));
  if (!bin) throw new Error('Chrome을 찾지 못했습니다. CHROME_BIN으로 경로를 지정하세요.');
  const profile = mkdtempSync(join(tmpdir(), 'lr-chrome-'));
  const proc = spawn(bin, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
    '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--disable-gpu',
    `--window-size=${width},${height}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const wsUrl = await new Promise((resolve, reject) => {
    let buf = '';
    const timer = setTimeout(() => reject(new Error('Chrome이 응답하지 않습니다.')), 20000);
    proc.stderr.on('data', d => {
      buf += d;
      const m = buf.match(/DevTools listening on (ws:\/\/\S+)/);
      if (m) { clearTimeout(timer); resolve(m[1]); }
    });
    proc.on('exit', () => reject(new Error('Chrome이 바로 종료됐습니다.')));
  });
  const ws = new WebSocket(wsUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0;
  const pending = new Map();
  const listeners = [];
  ws.onmessage = ev => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
    } else if (msg.method) listeners.forEach(fn => fn(msg));
  };
  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    const msgId = ++id;
    pending.set(msgId, { resolve, reject });
    ws.send(JSON.stringify({ id: msgId, method, params, sessionId }));
  });
  const close = () => {
    try { ws.close(); } catch {}
    proc.kill();
    setTimeout(() => { try { rmSync(profile, { recursive: true, force: true }); } catch {} }, 300);
  };
  return { send, on: fn => listeners.push(fn), close };
}

async function openPage(b, url, width, height, wait) {
  const { targetId } = await b.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await b.send('Target.attachToTarget', { targetId, flatten: true });
  const s = (m, p) => b.send(m, p, sessionId);
  const problems = [];
  b.on(msg => {
    if (msg.sessionId !== sessionId) return;
    if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') {
      problems.push('console.error: ' + msg.params.args.map(a => a.value ?? a.description ?? '').join(' '));
    } else if (msg.method === 'Runtime.exceptionThrown') {
      const d = msg.params.exceptionDetails;
      problems.push('exception: ' + (d.exception?.description || d.text));
    } else if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error') {
      problems.push(`log: ${msg.params.entry.text}${msg.params.entry.url ? ' ' + msg.params.entry.url : ''}`);
    }
  });
  await s('Page.enable'); await s('Runtime.enable'); await s('Log.enable');
  await s('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: width < 768 });
  const loaded = new Promise(r => b.on(msg => { if (msg.sessionId === sessionId && msg.method === 'Page.loadEventFired') r(); }));
  await s('Page.navigate', { url });
  // 로드 이벤트를 30초까지 기다린다. 이 타이머는 unref해 두어야 일이 끝난 뒤 프로세스가 바로 끝난다.
  await Promise.race([loaded, new Promise(r => setTimeout(r, 30000).unref())]);
  await sleep(wait);
  const evaluate = async expression => {
    const r = await s('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  return { s, evaluate, problems };
}

const MEASURE = `(() => {
  const pick = el => { if (!el) return null; const c = getComputedStyle(el);
    return { text: el.textContent.trim().slice(0, 60), family: c.fontFamily, size: c.fontSize, weight: c.fontWeight, color: c.color }; };
  const grounds = {};
  for (let y = 0; y < innerHeight; y += 30) for (let x = 0; x < innerWidth; x += 30) {
    let el = document.elementFromPoint(x, y), bg = 'rgba(0, 0, 0, 0)';
    while (el && (bg = getComputedStyle(el).backgroundColor) === 'rgba(0, 0, 0, 0)') el = el.parentElement;
    grounds[bg] = (grounds[bg] || 0) + 1;
  }
  const total = Object.values(grounds).reduce((a, b) => a + b, 0) || 1;
  const top = Object.entries(grounds).sort((a, b) => b[1] - a[1]).slice(0, 5)
    .map(([c, n]) => ({ color: c, share: Math.round(n / total * 1000) / 10 }));
  return { title: document.title, heading: pick(document.querySelector('h1') || document.querySelector('h2')),
    body: pick(document.querySelector('p')), grounds: top };
})()`;

async function main() {
  const { cmd, url, opts } = parseArgs(process.argv.slice(2));
  if (!['shot', 'measure', 'eval'].includes(cmd) || !url) {
    console.error('사용법: node browser.mjs shot|measure|eval <url> [옵션] (파일 맨 위 주석 참고)');
    process.exit(2);
  }
  const width = Number(opts.width || 1440), height = Number(opts.height || 900);
  const wait = Number(opts.wait || (cmd === 'eval' ? 1500 : 3000));
  const b = await launch(width, height);
  try {
    const page = await openPage(b, url, width, height, wait);
    if (cmd === 'shot') {
      if (!opts.out) throw new Error('--out이 필요합니다.');
      const scrolls = String(opts.scroll || '0').split(',').map(Number);
      const p = parse(opts.out);
      mkdirSync(dirname(opts.out) || '.', { recursive: true });
      for (const y of scrolls) {
        await page.evaluate(`window.scrollTo(0, ${y})`);
        await sleep(500);
        const params = { format: 'png' };
        if (opts.clip) {
          const [x, cy, w, h] = String(opts.clip).split(',').map(Number);
          params.clip = { x, y: cy + y, width: w, height: h, scale: 1 };
        }
        const { data } = await page.s('Page.captureScreenshot', params);
        const file = scrolls.length > 1 ? join(p.dir, `${p.name}-y${y}${p.ext || '.png'}`) : opts.out;
        writeFileSync(file, Buffer.from(data, 'base64'));
        console.log(`스크린샷: ${file} (${width}x${height}, y=${y})`);
      }
    } else if (cmd === 'measure') {
      console.log(JSON.stringify(await page.evaluate(MEASURE), null, 2));
    } else {
      if (!opts.js) throw new Error('--js가 필요합니다.');
      const value = await page.evaluate(`(async () => { ${opts.js} })()`);
      await sleep(300);
      console.log(JSON.stringify({ result: value ?? null, problems: page.problems }, null, 2));
      if (page.problems.length) process.exitCode = 1;
    }
  } finally {
    b.close();
  }
}

main().catch(err => { console.error('실패:', err.message); process.exit(1); });
