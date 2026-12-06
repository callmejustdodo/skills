# Korean UX writing

Drawn from Toss's published writing principles (<https://toss.tech/article/8-writing-principles-of-toss>,
<https://toss.tech/article/how-to-write-error-message>) and 당근 SEED's voice and writing guide
(<https://seed-design.io>), which agree on almost everything. Where a project has its own voice guide, that
wins.

## Register: 해요체

Every sentence the product says ends in 해요체. It is polite and close, where 합니다체 sounds like a notice
from an institution.

| Instead of | Write |
|---|---|
| 저장되었습니다 | 저장했어요 |
| 삭제하시겠습니까? | 삭제할까요? |
| 입력해 주십시오 | 입력해 주세요 |
| 등록하실 수 있습니다 | 등록할 수 있어요 |
| 불가능합니다 | 할 수 없어요 |
| 확인 바랍니다 | 확인해 주세요 |

- Keep honorifics light. Drop `~시` where the sentence stays polite without it: "등록할 수 있어요", not
  "등록하실 수 있으세요"; 계시다 → 있다, 께 → 에게, and avoid `~시겠어요?`.
  Never honour an object ("결제 금액은 5,000원이세요" is wrong; "5,000원이에요").
- `~니다` is kept for legal text, terms, and automated or cautionary notices where distance is right.
  Passive voice is acceptable for things that happen to the user (a service ending, a session expiring).
- Do not mix registers on one screen.

## Sentences

- **Active, about the user.** Say what the user did or can do, not what the system processed.
  "후기를 보냈어요", not "후기 작성이 완료되었습니다". "계좌를 찾을 수 없어요", not "계좌가 조회되지 않습니다".
- **Positive.** Say what is possible before what is not, and prefer `~할 수 있어요` to `~해야 해요`. "본인 확인 후 이용할 수 있어요", not "본인 확인을
  하지 않으면 이용할 수 없어요".
- **Everyday words.** Replace 한자어 and system terms: 수령 → 받기, 송금 → 보내기 (when the product allows),
  미입력 → 입력하지 않은, 금일 → 오늘, 익일 → 내일, 상이 → 달라요, 해당 → 이. No abbreviations or slang
  (끌어올리기, not 끌올).
- **One purpose per sentence**, and as short as the meaning allows. Cut 해당, 관련, 진행, ~에 대한, ~를 통해.
  "결제를 진행해 주세요" → "결제해 주세요".
- **Arabic numerals** with units attached: 3개, 5분, 12,000원.
- **Exclamation marks** rarely; never two. No emoji in system messages unless the product's voice uses them.

## By element

**Titles** state the screen's one question or fact as a sentence, without a full stop:
"어떤 계좌로 보낼까요?", "인증번호를 입력해 주세요", "주문했어요".

**Buttons** name the action as a verb in the ~하기 form or a short noun: 보내기, 저장하기, 다음,
동의하고 시작하기, 다시 시도하기. No full stop, no "~해요". 2–8 characters where possible.

**Dialogs and sheets**: the title asks, the buttons answer in the title's own words.

| Instead of | Write |
|---|---|
| 정말 삭제하시겠습니까? [취소] [확인] | 이 글을 삭제할까요? [닫기] [삭제하기] |
| 로그아웃 하시겠습니까? [아니오] [예] | 로그아웃할까요? [닫기] [로그아웃] |

The primary action is on the right (or at the bottom when stacked). The dismissing button says 닫기 or
names staying ("계속 작성하기"), since 취소 is ambiguous when the action itself is a cancellation.

**Errors** state the situation, the reason and the fix in the user's terms, without blame or codes. Make the
fix one tap where you can (a 다시 시도하기 button, not an instruction). A toast is gone in 3 seconds, so an
error that needs explaining goes in a dialog or inline under the field.

| Instead of | Write |
|---|---|
| 오류가 발생했습니다. | 잠시 문제가 생겼어요. 다시 시도해 주세요. |
| 유효하지 않은 이메일 형식입니다. | 이메일 주소를 다시 확인해 주세요. |
| 비밀번호가 일치하지 않습니다. | 비밀번호가 맞지 않아요. 다시 입력해 주세요. |
| 네트워크 오류 | 인터넷 연결을 확인해 주세요. |
| 필수 입력 항목입니다. | 이름을 입력해 주세요. |

**Empty states** say what will appear here and offer the first action: "아직 주문한 내역이 없어요" plus
a button such as "상품 둘러보기". At most two lines.

**Toasts** report a finished action in one short line: "저장했어요", "링크를 복사했어요".

**Placeholders** show an example, not the label: `예) 홍길동`, `010-1234-5678`. The label stays above the
field.

**Loading** names what is happening when it takes more than a moment: "계좌를 확인하고 있어요".

## Punctuation and spacing

- No full stop on titles, buttons, labels, menu items, or large text (20px and above). Body sentences keep
  theirs.
- Follow standard 띄어쓰기; common slips: `할 수 있어요` (not 할수있어요), `해 주세요`, `안 돼요`,
  `~할게요` (not ~할께요), `돼요` (not 되요, and not the longer 되어요), `며칠` (not 몇일).
- Status labels are written closed up: 예약중, 판매완료, 배송중.
- Use `·` (가운뎃점) or a space to separate inline metadata: `서초동 · 5분 전`.
- Quotes are `'…'` or `“…”`; brackets for UI names are not needed when the name is in bold.

## Final pass

Read every string on the screen aloud as if saying it to a customer across a counter. Anything you would
not say that way gets rewritten.
