// Run: node --test korean-design/tests/check-korean-ui.test.mjs
import assert from "node:assert/strict";
import { test } from "node:test";
import { checkFiles, checkText } from "../scripts/check-korean-ui.mjs";

const rules = (findings, level) => findings.filter((f) => !level || f.level === level).map((f) => f.rule);

const GOOD_CSS = `body { font-family: "Pretendard Variable", Pretendard, -apple-system, sans-serif; word-break: keep-all; line-height: 1.5; }
h1 { letter-spacing: -0.02em; line-height: 1.35; }`;

test("a well-formed Korean page has no findings", () => {
  const findings = checkFiles([
    { file: "a.css", text: GOOD_CSS },
    { file: "a.html", text: "<h1>내 주변 소식을 한눈에 봐요</h1><button>시작하기</button>" },
  ]);
  assert.deepEqual(findings, []);
});

test("Hangul without keep-all or a Korean font is an error", () => {
  const findings = checkFiles([
    { file: "a.css", text: "body { font-family: Inter, sans-serif; }" },
    { file: "a.html", text: "<p>안녕하세요</p>" },
  ]);
  assert.deepEqual(rules(findings, "error").sort(), ["keep-all", "korean-font"]);
});

test("files without Hangul are not asked for keep-all", () => {
  const findings = checkFiles([{ file: "a.css", text: "body { font-family: Inter; }" }]);
  assert.deepEqual(findings, []);
});

test("Tailwind break-keep and a font variable count", () => {
  const findings = checkFiles([
    { file: "a.css", text: ':root { --font-sans: "Pretendard Variable", sans-serif; }' },
    { file: "a.tsx", text: '<p className="font-sans break-keep">결제를 완료했어요</p>' },
  ]);
  assert.deepEqual(rules(findings, "error"), []);
});

test("italic, justify, break-all and brand fonts are errors", () => {
  const css = `em { font-style: italic; }
p { text-align: justify; word-break: break-all; }
h1 { font-family: "Toss Product Sans", sans-serif; }`;
  assert.deepEqual(rules(checkText(css), "error").sort(), ["no-break-all", "no-italic", "no-justify", "proprietary-font"]);
});

test("fonts set in CSS-in-JS or a Tailwind theme count, and Tossface is allowed", () => {
  const page = { file: "a.tsx", text: '<p style={{ wordBreak: "keep-all" }}>안녕하세요</p>' };
  const cssInJs = { file: "theme.ts", text: 'export const base = { fontFamily: "Pretendard, Tossface, sans-serif" };' };
  const tailwind = { file: "tailwind.config.ts", text: 'fontFamily: { sans: ["Pretendard Variable", "sans-serif"] }' };
  assert.deepEqual(checkFiles([page, cssInJs]), []);
  assert.deepEqual(checkFiles([page, tailwind]), []);
});

test("italic is caught in cn(), @apply and the font shorthand", () => {
  for (const text of ['cn("text-sm", "italic")', ".a { @apply text-sm italic; }", ".a { font: italic 16px Pretendard; }"])
    assert.deepEqual(rules(checkText(text)), ["no-italic"], text);
});

test("line-height in em, % and JS is read; 1.2 display headings pass", () => {
  for (const text of ["h1 { line-height: 1.1em; }", "h1 { line-height: 100%; }", "const h = { lineHeight: 1.1 };"])
    assert.deepEqual(rules(checkText(text)), ["line-height"], text);
  assert.deepEqual(rules(checkText("h1 { line-height: 1.2; }\np { line-height: 24px; }")), []);
});

test("comments are not copy, and one line can carry two copy warnings", () => {
  assert.deepEqual(rules(checkText("const a = 1; /* 저장되었습니다 */\nconst b = 2; // 삭제하시겠습니까")), []);
  assert.equal(checkText("<p>삭제하시겠습니까? 저장되었습니다.</p>").length, 2);
  assert.deepEqual(rules(checkText("<p>입력해 주십시오</p><p>안 되요</p>")), ["copy", "copy"]);
});

test("Tailwind italic is caught and not-italic is not", () => {
  assert.deepEqual(rules(checkText('<p className="text-sm italic">강조</p>')), ["no-italic"]);
  assert.deepEqual(rules(checkText('<p className="text-sm not-italic">강조</p>')), []);
});

test("extreme letter-spacing and tight line-height are warnings", () => {
  const css = "h1 { letter-spacing: -0.08em; line-height: 1.1; }\nsmall { letter-spacing: 0.2em; }";
  const findings = checkText(css);
  assert.deepEqual(rules(findings, "warning").sort(), ["letter-spacing", "letter-spacing", "line-height"]);
  assert.deepEqual(rules(findings, "error"), []);
});

test("stiff copy is a warning with its line number", () => {
  const html = "<p>좋아요</p>\n<p>삭제하시겠습니까?</p>\n<p>저장되었습니다.</p>\n<p>오류가 발생했어요</p>";
  const findings = checkText(html).filter((f) => f.rule === "copy");
  assert.deepEqual(findings.map((f) => f.line), [2, 3, 4]);
  assert.ok(findings.every((f) => f.level === "warning"));
});

test("해요체 copy passes", () => {
  const html = "<p>삭제할까요?</p><p>저장했어요</p><p>다시 시도해 주세요</p><p>입니다만</p>";
  assert.deepEqual(rules(checkText(html)), []);
});
