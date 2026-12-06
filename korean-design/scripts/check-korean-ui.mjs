#!/usr/bin/env node
// Checks HTML/CSS/JSX files for the Korean UI mistakes the korean-design skill rules out.
//
//   node check-korean-ui.mjs <file-or-dir> [...]     exit 1 when an error is found
//   node check-korean-ui.mjs --json <file-or-dir>    machine-readable output
//
// Errors are rules with no good exception. Warnings need a human or agent to judge.
import { existsSync, readFileSync, readdirSync, statSync } from "node:fs";
import { extname, join } from "node:path";
import { pathToFileURL } from "node:url";

const EXTENSIONS = new Set([".html", ".htm", ".css", ".scss", ".js", ".mjs", ".ts", ".jsx", ".tsx", ".vue", ".svelte", ".astro"]);
const SKIP_DIRS = new Set(["node_modules", ".git", "dist", "build", ".next", "out"]);
const HANGUL = /[가-힣]/;
const KOREAN_FONT =
  /pretendard|apple sd gothic neo|noto sans kr|spoqa han sans|wanted sans|suit|malgun gothic|맑은 고딕|nanum|system-ui|-apple-system/i;
const PROPRIETARY_FONT = /toss product sans|karrot sans|당근 산스/i;
// A font declaration in CSS, CSS-in-JS, a CSS variable or a Tailwind theme (`sans: [...]`).
const FONT_DECLARATION = /(?:font-family|fontFamily|--font-[\w-]+|\bsans)["']?\s*:\s*([^;}{\n]+)/g;

// Each copy rule: a stiff or system-centred phrase and what to write instead.
const COPY_RULES = [
  [/하시겠습니까/, "묻는 말은 '~할까요?'로 써요"],
  [/(습니다|입니다|합니다|됩니다|드립니다|바랍니다)(?![가-힣])/, "합니다체 대신 해요체를 써요"],
  [/십시오/, "명령형 대신 '~해 주세요'를 써요"],
  [/되요(?![가-힣])|께요(?![가-힣])/, "맞춤법: '돼요', '~할게요'가 맞아요"],
  [/불가능|불가합니다|불가해요/, "'불가능' 대신 '~할 수 없어요'를 써요"],
  [/오류가 발생/, "무슨 일이 있었고 어떻게 하면 되는지 써요"],
  [/유효하지 않은|올바르지 않은/, "틀린 점 대신 맞는 입력을 알려 줘요"],
];

export function collectFiles(paths) {
  const files = [];
  const walk = (p) => {
    const stat = statSync(p);
    if (stat.isDirectory()) {
      for (const name of readdirSync(p)) {
        if (SKIP_DIRS.has(name)) continue;
        walk(join(p, name));
      }
    } else if (EXTENSIONS.has(extname(p).toLowerCase())) {
      files.push(p);
    }
  };
  paths.forEach(walk);
  return files;
}

const lineOf = (text, index) => text.slice(0, index).split("\n").length;

function eachMatch(text, pattern, fn) {
  const re = new RegExp(pattern.source, pattern.flags.includes("g") ? pattern.flags : pattern.flags + "g");
  for (let m = re.exec(text); m; m = re.exec(text)) fn(m);
}

// Checks one file's text. Returns findings without the file-set rules (see checkFiles).
export function checkText(text, file = "<input>") {
  const findings = [];
  const add = (level, rule, index, message) => findings.push({ file, line: lineOf(text, index), level, rule, message });

  // font-style, the font shorthand, @apply, or `italic` as a whole token inside a quoted class list.
  const ITALIC =
    /font-style\s*:\s*(italic|oblique)|font\s*:\s*(italic|oblique)|@apply[^;\n]*(?<![-\w])italic(?![-\w])|["'`](?:[^"'`\n]*\s)?italic(?:\s[^"'`\n]*)?["'`]/;
  eachMatch(text, ITALIC, (m) =>
    add("error", "no-italic", m.index, "한글에는 이탤릭이 없어요. 굵기나 색으로 강조해요."),
  );

  eachMatch(text, /text-align\s*:\s*justify|\btext-justify\b/, (m) =>
    add("error", "no-justify", m.index, "양쪽 정렬은 한글 어절 사이를 벌려요. 왼쪽 정렬을 써요."),
  );

  eachMatch(text, /word-break\s*:\s*break-all|\bbreak-all\b/, (m) =>
    add("error", "no-break-all", m.index, "break-all은 어절 중간에서 끊어요. keep-all과 overflow-wrap을 써요."),
  );

  eachMatch(text, FONT_DECLARATION, (m) => {
    if (PROPRIETARY_FONT.test(m[1]))
      add("error", "proprietary-font", m.index, "라이선스 없는 브랜드 전용 폰트예요. Pretendard를 써요.");
  });

  eachMatch(text, /letter-?spacing["']?\s*:\s*["']?(-?[\d.]+)(em|px)/i, (m) => {
    const value = Number(m[1]);
    const tooTight = m[2] === "em" ? value < -0.04 : value < -1.5;
    const tooLoose = m[2] === "em" ? value > 0.05 : value > 1;
    if (tooTight) add("warning", "letter-spacing", m.index, "자간이 너무 좁아요. 한글은 -0.03em 안쪽이 좋아요.");
    if (tooLoose) add("warning", "letter-spacing", m.index, "자간이 넓어요. 한글 본문은 0 근처로 둬요.");
  });

  eachMatch(text, /line-?height["']?\s*:\s*["']?([\d.]+)(em|%)?["']?\s*[;,}\n]/i, (m) => {
    const value = m[2] === "%" ? Number(m[1]) / 100 : Number(m[1]);
    if (value > 0 && value < 1.2) add("warning", "line-height", m.index, "행간이 좁아요. 한글은 제목 1.3 이상, 본문 1.5 안팎이에요.");
  });

  text.split("\n").forEach((raw, i) => {
    if (/^\s*(\/\/|\/\*|\*|<!--|#)/.test(raw)) return;
    const lineText = raw.replace(/\/\*.*?\*\/|<!--.*?-->|(^|\s)\/\/.*$/g, "");
    if (!HANGUL.test(lineText)) return;
    for (const [pattern, message] of COPY_RULES) {
      if (pattern.test(lineText)) findings.push({ file, line: i + 1, level: "warning", rule: "copy", message });
    }
  });

  return findings;
}

// Rules that hold across the whole set of files: a page with Hangul needs keep-all and a Korean font
// somewhere in what was checked (they usually live in one global stylesheet).
export function checkFiles(entries) {
  const findings = entries.flatMap(({ file, text }) => checkText(text, file));
  const all = entries.map((e) => e.text).join("\n");
  if (!HANGUL.test(all)) return findings;
  const first = entries.find((e) => HANGUL.test(e.text)).file;

  if (!/word-break\s*:\s*keep-all|\bbreak-keep\b|wordBreak\s*:\s*["']keep-all/.test(all))
    findings.push({ file: first, line: 1, level: "error", rule: "keep-all", message: "한글이 있는데 word-break: keep-all이 없어요." });

  const families = [...all.matchAll(FONT_DECLARATION)].map((m) => m[1]);
  if (!families.some((f) => KOREAN_FONT.test(f)))
    findings.push({ file: first, line: 1, level: "error", rule: "korean-font", message: "한글 폰트가 지정되지 않았어요. Pretendard 스택을 써요." });

  return findings;
}

function main(argv) {
  const json = argv.includes("--json");
  const paths = argv.filter((a) => !a.startsWith("--"));
  if (paths.length === 0) {
    console.error("usage: check-korean-ui.mjs [--json] <file-or-dir> [...]");
    return 2;
  }
  const missing = paths.filter((p) => !existsSync(p));
  if (missing.length > 0) {
    console.error(`no such file or directory: ${missing.join(", ")}`);
    return 2;
  }
  const files = collectFiles(paths);
  if (files.length === 0) {
    console.error("no HTML, CSS or component files found");
    return 2;
  }
  const findings = checkFiles(files.map((file) => ({ file, text: readFileSync(file, "utf8") })));
  const errors = findings.filter((f) => f.level === "error").length;

  if (json) {
    console.log(JSON.stringify({ files: files.length, errors, warnings: findings.length - errors, findings }, null, 2));
  } else {
    for (const f of findings) console.log(`${f.file}:${f.line}  ${f.level}  ${f.rule}  ${f.message}`);
    console.log(`\n${files.length} files, ${errors} errors, ${findings.length - errors} warnings`);
  }
  return errors > 0 ? 1 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.exit(main(process.argv.slice(2)));
}
