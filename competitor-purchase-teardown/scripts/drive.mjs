// Attach to the window record.mjs opened and act on it, without closing it.
//
//   node drive.mjs <service> <command> [args...] [--port 9333] [--page N]
//     pages            list open tabs
//     shot <name>      full-page screenshot -> shots/<NN>-<name>.png
//     mark <step>      write a timed step to timeline.log (for the timing table)
//     text             the tab's visible text
//     eval <js>        run JS inside the page and print the JSON result
//     pw <body>        run Playwright code: the body of async (page, ctx) => { ... }
//
// Uses CP_ROOT and PLAYWRIGHT_FROM like record.mjs. The last tab is the default target.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const req = createRequire(path.join(process.env.PLAYWRIGHT_FROM || process.cwd(), 'package.json'));
const { chromium } = req('playwright');

const argv = process.argv.slice(2);
const take = (flag) => {
  const i = argv.indexOf(flag);
  if (i < 0) return undefined;
  const v = argv[i + 1];
  argv.splice(i, 2);
  return v;
};
const port = Number(take('--port') ?? 9333);
const pageIdx = take('--page');
const [svc, cmd, ...args] = argv;
const base = process.env.CP_ROOT || path.join(os.homedir(), 'Documents/competitor-purchases');
const sessionDir = fs.readFileSync(path.join(base, svc, 'current-session'), 'utf8').trim();
const log = (line) => fs.appendFileSync(path.join(sessionDir, 'timeline.log'), `${new Date().toISOString()}\t${line}\n`);

const browser = await chromium.connectOverCDP(`http://127.0.0.1:${port}`);
const ctx = browser.contexts()[0];
const pages = ctx.pages();
const page = pageIdx !== undefined ? pages[Number(pageIdx)] : pages[pages.length - 1];

try {
  switch (cmd) {
    case 'pages':
      pages.forEach((p, i) => console.log(i, p.url()));
      break;
    case 'shot': {
      const dir = path.join(sessionDir, 'shots');
      const n = String(fs.readdirSync(dir).length + 1).padStart(2, '0');
      const file = path.join(dir, `${n}-${args[0] ?? 'shot'}.png`);
      await page.screenshot({ path: file, fullPage: true });
      log(`SHOT ${path.basename(file)} ${page.url()}`);
      console.log(file);
      break;
    }
    case 'mark':
      log(`MARK ${args.join(' ')} ${page.url()}`);
      console.log('marked', args.join(' '));
      break;
    case 'text':
      console.log(await page.evaluate(() => document.body.innerText));
      break;
    case 'eval':
      console.log(JSON.stringify(await page.evaluate(args.join(' ')), null, 2));
      break;
    case 'pw': {
      const fn = new Function('page', 'ctx', `return (async () => { ${args.join(' ')} })();`);
      const out = await fn(page, ctx);
      if (out !== undefined) console.log(typeof out === 'string' ? out : JSON.stringify(out, null, 2));
      break;
    }
    default:
      console.error('commands: pages | shot | mark | text | eval | pw');
      process.exitCode = 1;
  }
} catch (e) {
  console.error('ERROR', e.message);
  process.exitCode = 1;
} finally {
  // Drop the connection only: browser.close() would close the window being recorded.
  await browser._connection?.close?.();
  process.exit(process.exitCode ?? 0);
}
