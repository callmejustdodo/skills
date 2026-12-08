# Toss Payments review requirements

What the contract team and the card companies check, as a list you can audit a site against. Each item has an ID; cite it in the gap report.

**Sources and dates.** A contract-guidance email from `contract@tosspayments.com` (received 2026-10-09), the public [계약과정 FAQ](https://www.notion.so/tosspublic/FAQ-78932357c9c34620bb8e1f311b2b14cc) (read 2026-12-07), and the attached 결제경로 guide (dated 2024-07-01). Section G (통신판매업 신고) and section H (the Slack onboarding notice) come from other sources, named there. Toss Payments changes these. **The user's own email and its attachment win over this file**: when they differ, follow the email and tell the user what differed.

## A. Answers the contract team asks for (reply to the email)

| ID | Item | Notes |
|----|------|-------|
| A1 | URL where the paid product or service can be seen | Must be reachable by the reviewer |
| A2 | URL where the refund policy can be seen | Product page or terms of service |
| A3 | Description of the product or service | Settlement cycle depends on it; a guarantee insurance (보증보험) may be requested |
| A4 | Highest price of a single payment | In 원 |
| A5 | Test account ID/PW, when guests cannot buy | Social-login accounts (카카오, 구글 …) are not accepted |
| A6 | Longest delivery time, or longest service period from payment to the end of service | See section B |
| A7 | App download link, if there is an app | Not in a store yet: a web page introducing the app plus an **APK download link** (a link, not a file) |
| A8 | Direct integration of the payment module? (Y/N) | Through a hosting or solution company (카페24, 식스샵, 포트원, 아임웹, 가비아, SIR, 코드엠 …): name it. That is a different application route |

## B. Limits that block the contract

| ID | Limit | Result |
|----|-------|--------|
| B1 | Delivery time over 6 weeks | Cannot join |
| B2 | Service period over 12 months | Cannot join |
| B3 | Intangible service period over 6 months | Virtual account (가상계좌) cannot be used |
| B4 | Price not shown, only an inquiry or consultation form | Cannot join |

Service period (서비스 제공기간) is the longest time from the buyer's payment to the end of the service. It includes any pre-paid waiting or reservation time plus the time the service is delivered.

## C. Website checks (card-company review)

**Products**

| ID | Check |
|----|-------|
| C1 | At least one product that can be bought right now. Test products, 0원 products and sold-out products do not count |
| C2 | Every category has at least one product |
| C3 | The listed price equals the amount charged at payment. Placeholder prices typed in before review are a common rejection |
| C4 | Product images exist, load, and are not the same image repeated. A product without an image has a detailed description |
| C5 | The product's name, image, description and price are all visible on the way to payment |

**Sales policy** (on the product page or in the terms of service)

| ID | Check |
|----|-------|
| C6 | Tangible goods (유형재화): delivery time, and exchange and return policy |
| C7 | Intangible goods (무형재화): service period, and refund policy |
| C8 | The delivery time or service period is stated clearly where the buyer sees it. If the product description cannot carry it, state the longest service period below the product |
| C9 | Refund policy meets the minimum: refundable until 7 days after purchase or 7 days after supply began, whichever is later (goods that cannot be resold after damage or use are excepted); for services and content, the part not yet provided is refundable, calculated by day |

**Business information** (page footer; an app may show it elsewhere, but it must be shown)

| ID | Check |
|----|-------|
| C10 | 상호명, 대표자명, 사업자등록번호, 사업장 주소, 유선번호 are all present. 070, 0505, 전국대표번호, 080 and mobile numbers are accepted as the phone number |
| C11 | Every value matches the 사업자등록증 exactly. A mismatch is rejected |
| C12 | 통신판매업신고번호 is shown if the business has one. The 결제경로 guide lists it among the footer items, while the FAQ says the contract and review can go ahead without the number. If the business has none yet, say so in the reply instead of inventing one. See [section G](#g-통신판매업-신고-mail-order-business-report) |

**Payment window**

| ID | Check |
|----|-------|
| C13 | A Toss Payments payment window is integrated and opens from the product. The FAQ recommends the current 결제위젯 over the old payment window ([integration guide](https://docs.tosspayments.com/guides/v2/payment-widget/integration)); the old one is a recommendation to mention, not a failure |
| C14 | A test payment window is enough for review |
| C15 | The credit-card option is visible in the payment window |
| C16 | A guest can reach the product and the payment window, or a test account is supplied (A5) |
| C17 | No URL on the payment path contains `test`, `dev` or `staging`. Some card companies reject those (source: section H). A test payment window (test key) is fine; the page address is what counts |

## D. Documents

| Business type | Documents |
|---------------|-----------|
| Sole proprietor (개인사업자) | 사업자등록증 |
| Corporation (법인사업자) | 사업자등록증, 법인등기부등본, 주주명부, 법인인감증명서 |
| An agent applies | Add 대리인 위임장 (Toss Payments form) |

- 사업자등록증: the 제출용 copy, not 열람용. A 사업자등록증명 instead must be issued within 3 months.
- 법인등기부등본: issued within 3 months, 제출용, every page including the back. A branch submits the corporation's.
- 주주명부: issued within 3 months; lists each actual owner's name, date of birth, sex, nationality and share (%); stamped with the corporate seal that matches the 인감증명서.
- 인감증명서: issued within 3 months.
- The Slack onboarding notice (section H) is stricter: every document, the 사업자등록증 included, is a 제출용 copy issued within 3 months. Follow it when the user is on that route.
- 대리인 위임장 is not needed when the representative (대표) applies.

Documents are uploaded through the link in the edit-permission email from the contract team, not attached to the reply. Never ask the user to paste these documents or resident registration numbers into the chat.

## E. Timeline and rules during review

| ID | Rule |
|----|------|
| E1 | No reply for more than 1 month while the contract is incomplete cancels the application; it must be filed again |
| E2 | Contract-team replies take about 3 to 5 business days |
| E3 | Card-company review takes about 10 to 14 days (FAQ). The Slack onboarding notice in section H says 7 to 10 business days; give the user the range from their own source |
| E4 | During card-company review, do not change: footer business information and phone number, product categories, guest payment methods, or sale status (for example sold out). A change is rejected by each card company |
| E5 | A product going sold out, or the credit-card payment window disappearing, during review is also rejected. Keep the site as submitted |
| E6 | Progress: 상점관리자 (https://app.tosspayments.com) → 이용정보 → 결제·부가서비스 |

## F. Contacts

- Contract questions: reply to the contract email.
- Integration questions (not the contract team): techsupport@tosspayments.com, or 고객센터 1544-7772 (내선 2 → 4). Answers take 1 to 2 business days.
- Everything else: 고객센터 1544-7772.

## G. 통신판매업 신고 (mail-order business report)

Users often ask whether they must file this before applying. They do not.

| ID | Fact |
|----|------|
| G1 | **Not needed to apply.** The FAQ says the PG contract and the card-company review both go ahead with or without a 통신판매신고번호, including while the report is in progress |
| G2 | **The PG contract usually comes first.** The report needs a 구매안전서비스 이용확인증. A shop on its own domain gets it from a bank or its PG company, so the order is 사업자등록 → PG 가입 → 이용확인증 발급 → 통신판매업 신고 (정부24 or the 시·군·구 office) |
| G3 | **Who is exempt from reporting.** Under the 공정거래위원회 「통신판매업 신고 면제 기준에 대한 고시」: fewer than 50 mail-order transactions in the previous year, or a 간이과세자 under the 부가가치세법 |
| G4 | A corporation cannot be a 간이과세자, so only the transaction count applies to it. A new business has no previous-year transactions, so it falls under the count for its first year; passing 50 in a year brings the duty the next year |
| G5 | The exemption covers the report only. Showing business information, the refund rules and the other 전자상거래법 duties still apply |
| G6 | After reporting, the 통신판매업신고번호 goes on the sales pages (C12). Adding it to the footer changes an item that must stay fixed during card-company review (E4), so add it before the review starts or after it ends, or ask the contract team first. The report is free; a 등록면허세 is charged afterwards |

**Sources for this section** (read 2026-12-07): the FAQ for G1; Toss Payments' blog posts on [통신판매업신고](https://www.tosspayments.com/blog/articles/sales-registration) and the [구매안전서비스 이용확인증](https://www.tosspayments.com/blog/articles/semo-4) for G2 and G6; for G3 to G5, an FTC decision quoting the notice and secondary guides, not the notice's full text. The latest revision found is 공정거래위원회고시 제2022-4호 (in force 2022-04-05). This is not legal advice: before the user decides not to report, have them check the [notice on 국가법령정보센터](https://www.law.go.kr/admRulLsInfoP.do?admRulSeq=2100000191541) or ask the 시·군·구 office.

## H. Slack onboarding route (PG 구축 notice)

Some merchants do not start from the contract email. They are invited to a Toss Payments Slack channel (for example through a program or a sales contact) and get a "토스페이먼츠 PG 구축" notice that asks for the information below before the application link is sent. One representative per team applies; duplicate applications are to be avoided, and a team that does not meet the conditions cannot apply.

**What to hand over**

| ID | Item | Notes |
|----|------|-------|
| H1 | 사업자등록번호, and the contact person's name, phone number and email | |
| H2 | 업종 | |
| H3 | Description of the business model | What the buyer gets by paying (same content as A3) |
| H4 | Website: the five footer items, matching the 사업자등록증 | 상호명, 대표자명, 사업자등록번호, 사업장 주소, 유선번호 (C10, C11) |
| H5 | Website: payment window on a test key, and a test account ID/PW | No `test`, `dev` or `staging` in the payment-path URLs (C17). Do not change the site until card-company review ends; if a change is needed, tell Toss Payments first (E4) |
| H6 | Website: terms of service | Refund rules and the service or delivery period, among others (C6 to C9) |
| H7 | Expected sales, and the settlement limit (정산 한도) | The limit is set from the expected sales; collateral, usually a guarantee insurance (보증보험), may be required for it. With no answer it is set to 1천만 원. See the settlement notes below |
| H8 | 객단가: average and highest | A4 asks only for the highest |
| H9 | Payment methods wanted | 국내카드/간편결제, 해외카드/간편결제, 계좌이체 |
| H10 | Payment services wanted | 단건 결제, 빌링, 링크페이, 결제위젯, 키인, 브랜드페이, 오프라인 |
| H11 | Documents for the electronic application link | Section D, with every document a 제출용 copy issued within 3 months |

**Review steps on this route**

1. Toss Payments checks the information above.
2. Website check: footer, payment window, refund rules, business model.
3. Risk review: credit information, business model, settlement limit, 객단가, website.
4. Operations review: the electronic application link arrives by email; documents, website and business information are checked.
5. Card-company review, 7 to 10 business days.

The contract email in section A may still arrive at step 4; answer it the same way.

**Settlement limit, collateral and insurance** (from the notice's own Q&A)

| ID | Fact |
|----|------|
| H12 | **정산 한도** is the most the merchant can be paid out in one month from what buyers paid |
| H13 | A new merchant whose service or product is provided within 1 week of payment can get up to 1,000만 원 with no collateral. A higher limit may need collateral, depending on the business structure and the transactions |
| H14 | **정산 담보** covers refunds and settlement risk when goods are not delivered, the service is not provided, or the merchant closes. It is not set by sales alone: the time from payment to provision, how easily the product turns into cash (상품권, 포인트, 교환권), the business model (pre-payment, reservation, subscription, long-term pass), and the expected sales and payment pattern all count |
| H15 | Usual collateral by provision period: within 1 month, 25% of the limit; within 3 months, 50%; within 6 months, 100%; within 1 year, 200%. It may be set differently for a business model |
| H16 | **정산 보험** is a guarantee insurance policy handed in instead of depositing the collateral in cash. The premium is about 0.6% of the collateral amount and goes to the insurer, not to Toss Payments; it changes with the guaranteed amount, the insurance period, the insurer's rate and its review |

Use H15 and H16 to give the user a rough figure before they choose a limit, and say it is an estimate. Example: a 1,000만 원 limit with a service period within 3 months means about 500만 원 of collateral and a premium of about 3만 원. The notice does not say what period that premium covers. The provision period here is the same one section B limits, so a long service period raises the collateral as well as the risk of rejection.

Integration documents: [토스페이먼츠 개발자센터](https://docs.tosspayments.com/guides/v2/get-started).

**Source for this section**: the text of a "토스페이먼츠 PG 구축" notice, with its Q&A on settlement, that the user pasted on 2026-12-09. Its date and the program it belongs to were not given, and it was not checked against a Toss Payments page. The user's own notice wins over this section.
