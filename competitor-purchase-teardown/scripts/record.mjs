// Record one purchase flow in a real, headed Chrome: video, HAR with response bodies, and a Playwright trace.
//
//   node record.mjs <service> <start-url> [--no-record] [--port 9333]
//
// - Each service gets its own browser profile, so a login survives between runs.
// - --no-record opens the same profile with no video or HAR (for a card-entry window the owner types into).
// - Stop it with stop.sh, never by closing the window: closing first leaves the video at 0 bytes.
// - drive.mjs attaches over CDP on --port to take screenshots, mark steps and read text.
//
// Env:
//   CP_ROOT          where records go (default ~/Documents/competitor-purchases)
//   CP_VIDEO_DIR     where videos move when the run ends (default: the first Google Drive for desktop
//                    folder found, <drive>/My Drive/competitor-purchases; videos stay local if none)
//   PLAYWRIGHT_FROM  a folder whose node_modules has playwright (default: current folder)
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const req = createRequire(path.join(process.env.PLAYWRIGHT_FROM || process.cwd(), 'package.json'));
let chromium;
try {
  ({ chromium } = req('playwright'));
} catch {
  console.error('playwright not found. Run `npm i playwright` in a folder and pass it as PLAYWRIGHT_FROM.');
  process.exit(1);
}

const [svc, url, ...rest] = process.argv.slice(2);
if (!svc || !url) {
  console.error('usage: node record.mjs <service> <url> [--no-record] [--port 9333]');
  process.exit(1);
}
const noRecord = rest.includes('--no-record');
const portIdx = rest.indexOf('--port');
const port = portIdx >= 0 ? Number(rest[portIdx + 1]) : 9333;

const base = process.env.CP_ROOT || path.join(os.homedir(), 'Documents/competitor-purchases');
const root = path.join(base, svc);
const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
const sessionDir = path.join(root, 'sessions', `${stamp}${noRecord ? '-norec' : ''}`);
fs.mkdirSync(path.join(sessionDir, 'shots'), { recursive: true });
fs.mkdirSync(path.join(root, 'profile'), { recursive: true });
fs.writeFileSync(path.join(root, 'current-session'), sessionDir);

const log = (line) => {
  const t = new Date().toISOString();
  fs.appendFileSync(path.join(sessionDir, 'timeline.log'), `${t}\t${line}\n`);
  console.log(`${t} ${line}`);
};

function videoTarget() {
  if (process.env.CP_VIDEO_DIR) return path.join(process.env.CP_VIDEO_DIR, svc, path.basename(sessionDir));
  const cloud = path.join(os.homedir(), 'Library/CloudStorage');
  if (!fs.existsSync(cloud)) return null;
  const drive = fs.readdirSync(cloud).find((d) => d.startsWith('GoogleDrive-'));
  if (!drive) return null;
  return path.join(cloud, drive, 'My Drive/competitor-purchases', svc, path.basename(sessionDir));
}

const opts = {
  headless: false,
  handleSIGINT: false, // if Playwright kills the browser first, the video comes out empty
  handleSIGTERM: false,
  handleSIGHUP: false,
  channel: 'chrome', // real Chrome: payment windows and easy-pay apps open more reliably than in Chromium
  viewport: { width: 1280, height: 860 },
  locale: 'ko-KR',
  timezoneId: 'Asia/Seoul',
  args: [`--remote-debugging-port=${port}`],
  ignoreDefaultArgs: ['--enable-automation'],
};
if (!noRecord) {
  opts.recordVideo = { dir: path.join(sessionDir, 'video'), size: { width: 1280, height: 860 } };
  opts.recordHar = { path: path.join(sessionDir, 'network.har'), content: 'embed', mode: 'full' };
}

const ctx = await chromium.launchPersistentContext(path.join(root, 'profile'), opts);
log(`START svc=${svc} record=${!noRecord} url=${url}`);
if (!noRecord) await ctx.tracing.start({ screenshots: true, snapshots: true });

const watch = (p) => p.on('framenavigated', (f) => { if (f === p.mainFrame()) log(`NAV ${f.url()}`); });
ctx.on('page', (p) => {
  log(`PAGE open ${p.url()}`);
  watch(p);
  p.on('close', () => log(`PAGE close ${p.url()}`));
});
ctx.pages().forEach(watch);

const page = ctx.pages()[0] ?? (await ctx.newPage());
await page.goto(url).catch((e) => log(`goto error ${e.message}`));

let closing = false;
async function finish(reason) {
  if (closing) return;
  closing = true;
  log(`STOP ${reason}`);
  if (!noRecord) await ctx.tracing.stop({ path: path.join(sessionDir, 'trace.zip') }).catch((e) => log(`trace error ${e.message}`));
  await ctx.close().catch(() => {});
  log('SAVED');
  const vdir = path.join(sessionDir, 'video');
  const target = fs.existsSync(vdir) ? videoTarget() : null;
  if (target) {
    try {
      fs.mkdirSync(target, { recursive: true });
      for (const f of fs.readdirSync(vdir)) fs.cpSync(path.join(vdir, f), path.join(target, f));
      fs.rmSync(vdir, { recursive: true });
      fs.writeFileSync(path.join(sessionDir, 'video-location.txt'), target + '\n');
      log(`VIDEO moved to ${target}`);
    } catch (e) {
      log(`VIDEO move failed, kept local: ${e.message}`);
    }
  }
  console.log(`saved: ${sessionDir}`);
  process.exit(0);
}
process.on('SIGINT', () => finish('SIGINT'));
process.on('SIGTERM', () => finish('SIGTERM'));
ctx.on('close', () => finish('context closed'));
setInterval(() => { if (!closing && ctx.pages().length === 0) finish('all pages closed'); }, 1000);
