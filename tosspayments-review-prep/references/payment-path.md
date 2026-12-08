# 결제경로 (payment path) file

A PowerPoint file of screen captures that walks the reviewer from the main page to the card payment window. Card-company review does not start without it, and it must be sent as **PPT, not PDF**, because Toss Payments edits it to fit each card company.

Toss Payments has one guide per case. Read the one attached to the user's email before building; the list below follows the general website guide (dated 2024-07-01).

| Case | Guide to follow |
|------|-----------------|
| Website | 홈페이지 결제경로 제작 가이드 |
| App | APP 결제경로 제작 가이드 |
| Point or balance top-up (충전업종) | 홈페이지 결제경로 제작 가이드_충전업종용 |
| Subscription billing (정기결제) | 홈페이지 결제경로 제작 가이드_정기결제용 |
| 브랜드페이 only | …_브랜드페이 (website or app) |

All of them are linked from the [FAQ](https://www.notion.so/tosspublic/FAQ-78932357c9c34620bb8e1f311b2b14cc#f991cbf17b944775abaea767f5fbbb02). This skill's script builds the general website and app order; for the other cases, add the extra captures their guide names.

## Slide order

| # | Step key | Slide | Must show |
|---|----------|-------|-----------|
| 1 | (cover) | 가맹점 정보 | 상호명, 사업자번호, URL, test ID/PW (left out when guests can buy) |
| 2 | `footer` | 하단정보 캡처 | Footer with 상호명, 대표자명, 사업자등록번호, 통신판매업신고번호, 사업장주소, 유선전화번호, matching the 사업자등록증 |
| 3 | `refund` | 환불규정 캡처 | Tangible: exchange, return and delivery information. Intangible: the refund clause |
| 4 | `login` | 로그인 / 회원가입 캡처 | The login or sign-up path. When guests can buy, the guide allows leaving this out, but a capture of the 비회원 구매 button is better |
| 5 | `purchase` | 상품 선택 / 구매과정 캡처 | Every screen from the shop to the order: category → product → options → cart → order form with the payment method and pay button |
| 6 | `card` | 카드 결제경로 캡처 | The payment window with the card list and terms agreement |

A step may use several slides. `purchase` usually takes three or more.

## Rules for every capture

1. **The address bar shows the domain.** Hide the bookmark bar. A page-only screenshot (browser devtools, a headless browser, most automation tools) has no address bar and will be rejected. The addresses themselves must not contain `test`, `dev` or `staging`; some card companies reject those, so capture on the production domain.
2. **The PC clock is in the frame.** Card companies use the clock to check the order of the captures and that nothing was edited. Capture the whole screen, and capture the steps in order in one sitting.
3. The product's name, image, description and price, then the order page and the payment window, are all visible across the slides.
4. Use the test account that goes on the cover, and capture the login step with it.
5. A test payment window is accepted.
6. With 안심키인 and no payment window, the `card` step can be left out (`"keyin": true` in the manifest).
7. **BC카드**: reviewers need the screen just before payment, so capture through BC카드's own authentication screens (ISP/페이북 and 일반결제 paths).
8. **Subscription billing**: capture through the card-number entry form for recurring payment.

Stop at the last screen the guide asks for. **Never complete a payment while capturing**, and never type a real card number; on a site wired with live keys a completed payment is a real charge.

## Taking the captures

The user takes them, following a shot list you write from the table above with the site's real page names and URLs. On macOS, `Cmd+Shift+3` captures the whole screen with the menu-bar clock.

Only when the user asks you to capture for them: put the browser window in front with the bookmark bar hidden, then run `screencapture -x <file>.png` after each navigation. It needs the screen-recording permission and captures everything on the screen, so tell the user to close private windows first. Leave the login step to the user so that test credentials are typed by them, not by you.

After the captures exist, look at each image yourself before building: the address bar shows the right domain, the clock is visible, times increase in slide order, and the required content of that step is in the frame.

## Building the PPTX

Write a manifest next to the captures:

```json
{
  "merchant": {
    "name": "사업자등록증의 상호명",
    "business_number": "000-00-00000",
    "url": "https://example.com"
  },
  "guest_checkout": false,
  "slides": [
    { "step": "footer", "image": "01-footer.png", "note": "메인 페이지 하단 사업자정보", "boxes": [[0.05, 0.78, 0.5, 0.18]] },
    { "step": "refund", "image": "02-refund.png", "note": "이용약관 제12조 환불" },
    { "step": "login", "image": "03-login.png" },
    { "step": "purchase", "image": "04-product.png", "note": "상품 선택" },
    { "step": "purchase", "image": "05-order.png", "note": "주문서: 결제수단 선택, 결제하기" },
    { "step": "card", "image": "06-card.png", "note": "카드 결제창" }
  ]
}
```

- `image` is relative to the manifest. `note` is the caption under the heading. `boxes` are optional red outlines, each `[x, y, width, height]` as fractions of the image (origin top-left), marking the part the reviewer should look at.
- `guest_checkout: true` makes the `login` step optional and writes "비회원 구매 가능" on the cover. `keyin: true` makes the `card` step optional. Both are JSON booleans.
- Images are PNG or JPEG.
- **Test account:** leave `test_id` and `test_pw` out of the manifest. The cover then shows `[직접 입력]` for both, and the user types them into the PPTX. If the user puts them in the manifest themselves, the script prints them on the cover.

```bash
uv run <skill-dir>/scripts/build_payment_path.py manifest.json 결제경로.pptx
```

`<skill-dir>` is this skill's directory (`~/.claude/skills/tosspayments-review-prep` after install). `uv` installs `python-pptx` for the run from the script's inline metadata.

The script stops with a list of problems when a required step has no capture, an image is missing, or the slides are out of order. Open the result once and check the slides before handing it over.
