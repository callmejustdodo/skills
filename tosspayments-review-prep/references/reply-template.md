# Reply template

Reply in the same thread as the contract email. Keep Toss Payments' own numbering so the contract team can check answers against their questions. Write in 합쇼체. Fill every `{…}` from the user's answers or from what you verified on the site; if a value is unknown, ask, do not guess.

```text
안녕하세요, {상호명} {담당자명}입니다.
요청하신 계약심사 필수 항목을 아래와 같이 회신드립니다.

- 상호명 : {상호명}
- 상점아이디(MID) : {MID}

[1] 계약심사 필수질문

1. 상품/서비스
① 결제 상품/서비스 확인 가능한 URL : {URL}
② 환불정책 확인 가능한 URL : {URL}
③ 결제 상품/서비스 상세 내용 : {무엇을, 누구에게, 어떤 방식으로 제공하는지 2~4문장}
④ 단건 결제기준 상품 금액 최고가 : {금액}원
{비회원 구매가 가능하면: "+ 비회원 구매가 가능합니다."}
{불가능하면: "+ 테스트계정 ID/PW : [직접 입력]"}

2. 배송기간 / 서비스 제공기간
{유형 상품이면: "① 최대 배송기간 : {기간}"}
{무형 서비스면: "① 서비스 최대 제공기간(결제일로부터 서비스 제공 종료까지) : {기간}"}
   해당 기간은 {기재 위치 URL}에 기재되어 있습니다.

3. 앱 다운로드 링크 : {링크 | "앱 서비스를 제공하지 않습니다."}

4. 결제모듈 직접 연동 여부 : {Y | N, 호스팅사: ___}

[2] 홈페이지 준비사항

1. 결제 가능한 상품 등록 : 완료 ({상품 URL})
2. 홈페이지 하단 사업자정보 기재 : 완료 (사업자등록증과 동일하게 기재)
3. 결제창 연동 : 완료 ({결제위젯 | 테스트 결제창})
4. 결제경로 파일 : PPT 파일로 첨부드립니다.

확인 후 추가로 필요한 사항이 있으면 말씀 부탁드립니다.
감사합니다.

{담당자명} 드림
```

## Slack onboarding route

For the "토스페이먼츠 PG 구축" notice ([requirements.md, section H](requirements.md#h-slack-onboarding-route-pg-구축-notice)). The user posts this themselves; there is no Gmail draft.

```text
안녕하세요, {상호명} {담당자명}입니다. PG 구축에 필요한 정보 전달드립니다.

1. 사업자등록번호 : {000-00-00000}
   담당자 : {이름} / {연락처} / {이메일}
2. 업종 : {업종}
3. BM 설명 : {결제를 통해 고객이 얻는 효익 2~4문장}
4. 홈페이지 : {URL}
   - 하단 사업자정보 5가지 : 사업자등록증과 동일하게 기재 완료
   - 결제창(테스트키) : 연동 완료 ({결제 경로 URL})
   - 테스트 계정 ID/PW : [직접 입력]
   - 이용약관(환불 규정, 서비스/배송 기간) : {URL}
5. 심사 정보
   - 예상 매출액 : {월 ___원}
   - 정산 한도 : {___원}
   - 객단가 : 평균 {___원} / 최고 {___원}
   - 결제수단 : {국내카드/간편결제, 해외카드/간편결제, 계좌이체 중 선택}
   - 결제서비스 : {단건 결제, 빌링, 링크페이, 결제위젯, 키인, 브랜드페이, 오프라인 중 선택}
6. 서류 : 전자신청 링크 수신 후 제출하겠습니다. ({개인 | 법인}사업자)
```

## Rules

- State only what is true today. An item that is not done is written as not done with the date it will be, or the reply waits until it is done. A "완료" the reviewer cannot confirm on the site costs a rejection and another 3 to 5 business days.
- The test account line stays `[직접 입력]` in the draft. The user types the ID and password into the Gmail draft themselves.
- Attach the 결제경로 `.pptx`, never a PDF.
- Business documents (사업자등록증 and so on) go through the upload link in the contract team's edit-permission email, not this reply.
- If the application may already be cancelled (more than 1 month without a reply), open with one sentence asking whether this application can continue or must be filed again, and keep the answers below it so nothing has to be resent.
