/**
 * 1기 대기명단 → Google Sheets
 * 시트에서 [확장 프로그램] > [Apps Script]를 열고 이 파일 내용을 붙여넣은 뒤
 * [배포] > [새 배포] > 유형 "웹 앱", 실행 계정 "나", 액세스 "모든 사용자"로 배포하세요.
 * 받은 웹 앱 URL을 index.html의 WAITLIST_ENDPOINT에 넣으면 됩니다.
 */
const SHEET_NAME = '대기명단';
const FIELDS = ['name', 'phone', 'email', 'company', 'industry', 'task', 'consent', 'page', 'submittedAt'];
const HEADERS = ['접수 시각', '성함', '연락처', '이메일', '회사명', '업종', '맡기고 싶은 업무', '동의', '페이지', '브라우저 시각'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
    if (sheet.getLastRow() === 0) sheet.appendRow(HEADERS);

    const p = (e && e.parameter) || {};
    if (!p.name || !p.phone || p.consent !== '동의') {
      return json({ ok: false, error: 'missing required fields' });
    }
    sheet.appendRow([new Date()].concat(FIELDS.map(key => clean(p[key]))));
    return json({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

// 시트 수식으로 해석되지 않도록 =, +, -, @ 로 시작하는 값 앞에 ' 를 붙이고 길이를 제한합니다.
function clean(value) {
  const s = String(value || '').slice(0, 500);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function json(body) {
  return ContentService.createTextOutput(JSON.stringify(body)).setMimeType(ContentService.MimeType.JSON);
}
