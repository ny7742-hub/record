# 화이트샌즈 판매일보 웹앱

## 프로젝트 개요
화이트샌즈 매장 판매일보 등록용 단일 HTML 웹앱.

- **파일**: `index.html` 단일 파일 (+ 타팀 협업용 별도 페이지 `cowork.html` — 데이터·권한이 분리돼 있다, `docs/cowork.md`)
- **GitHub**: https://github.com/ny7742-hub/record
- **배포 URL**: https://ny7742-hub.github.io/record/
- **외부 라이브러리**: SheetJS CDN (`xlsx.full.min.js` v0.18.5)


## 기본 기능
- 상품명 + 칼라 통합 검색 (실시간)
- 칼라 칩 자동 표시 및 선택
- 키보드 방향키로 검색결과 탐색, Enter로 추가
- 선택 목록 최신순 정렬, 중복 추가 허용
- 종류별/전체 할인율 일괄 적용
- 판매 양식 엑셀 다운로드 (시트명: 매장판매양식)
- 상품 데이터 업데이트 기능 (xlsx 업로드 → localStorage + Firebase로 팀 전체 공유, 7일 이상 지나면 헤더에 업데이트 필요 경고 배지 표시)
  — 헤더의 `📤 상품데이터 업로드` 버튼은 **2026-09-29 영업2팀 요청으로 뺐다**(헤더의 `마지막 업데이트` 문구 `#updateInfo`도 같이 뺐다 — 날짜·7일 경고는 판매 탭 `#salesUpdateInfo`와 업로드 창에만 나온다). 상품데이터는 홈 `📤 PlayMD 자료 업로드`(`#auProdIn`)나 판매 탭 `상품리스트 업데이트`로 올린다.
- 매장코드 자동변환: 센텀→LSC, 동부산→LDB, 평촌→LPC, 김포→LKP
- **백화점몰(온라인) 매장은 오프라인 매장과 코드가 다르다**(2026-09-18 영업2팀): `(백)롯데본점 LTOA` · `(백)현대천호 HDOC` · `(백)롯데고양 LGY`.
  `STORE_MAP` 맨 앞에 넣어 `본점`이 오프라인 `LDA`로 먼저 걸리지 않게 하고, 키는 `(백)…`·코드만 둔다(`롯데본점`을 키로 넣으면 오프라인 이름과 겹친다).
  오프라인은 그대로 `본점 LDA` · `천호 HCH`.
  **수기발주 매장 목록(`ORDER_STORES`)에도 세 매장을 넣었다** — 수령인·연락처·주소는 아직 받지 못해 비워 두었다(발주서에 나가려면 채워야 한다).

## 상세 문서
기능별 상세는 아래 문서에 있다. **그 기능을 건드릴 때만 해당 문서를 연다** — 전부 읽지 말 것.

- [`docs/costco.md`](docs/costco.md) — 코스트코 발주(PDF 주문서 · DSS Export · 송장), 판매현황 표·세일, 직매입
- [`docs/orders.md`](docs/orders.md) — 사입출고등록, 아난티, 트래블메이트, CX팀 물류센터, 선물세트, 미출고 반영, 송장건수
- [`docs/stock.md`](docs/stock.md) — 창고재고 업로드·공유, 백화점몰·홈쇼핑몰·코스트코 재고확인, 재고이관 분석
- [`docs/sales.md`](docs/sales.md) — 홈 연매출·전체매출, 매장판매일보 업로드, 백화점 탭, 매장별 일별매출, 홈쇼핑 탭
- [`docs/margin.md`](docs/margin.md) — 행사 마진 계산서, 제안 상품 손익계산서, 코스트코·백화점 공문, 행사약정서 PDF
- [`docs/returns.md`](docs/returns.md) — 홈쇼핑·코스트코 반품등록(시트 불러오기 · 코드매칭 · 창고간이동)
- [`docs/auth.md`](docs/auth.md) — 회원 승인제(이메일 링크 로그인 · 승인 · Firebase 규칙)
- [`docs/ecount.md`](docs/ecount.md) — 🧮 이카운트 탭: 매장 발주 요청 → 본사 승인 → 창고이동 엑셀·도매발주서 · 창고 재고 등록 · 🧾 매장 판매등록(매장이 판매·반품·할인 입력 → `ws/ecStoreSales`) · 💰 매출 등록(판매일보 6채널 + 매장 판매등록 → 판매입력 엑셀)
- [`docs/floorplan.md`](docs/floorplan.md) — 🧊 3D 집기 탭: 집기 목록(그림·사이즈·수량) · 예상 팝업 자리 이미지 · 자동 배치 · 평면도/3D 끌어 옮기기 · 집기리스트 이미지
- [`docs/higgsfield.md`](docs/higgsfield.md) — 🎨 힉스필드 탭: 힉스필드 새 창 열기 · 코스트코 RRP 디자인 시안 모음(올리기·Ctrl+V · 채택 · 팀 공유 `ws/hgRrp`) · ✨ 문구·참고 이미지로 만들기(자동화 PC `higgs-gen.mjs`가 API로, `ws/hgGen`)
- [`docs/pdf.md`](docs/pdf.md) — 📄 PDF 탭: 합치기·나누기(순서·돌리기·빼기·묶음 저장) · 글자·서명·도장·펜·형광펜·가리기 쓰기 · 양식 칸 채우기(브라우저 안에서만, pdf-lib, 글자는 한글 글꼴 넣어 벡터)
- [`docs/meeting.md`](docs/meeting.md) — 🗓️ 주간회의 탭: 세일즈 매니지먼트 영업2팀 지난주·지난달·올해 매출(전년 대비) · 증감 사유 자동 작성 · 공유캘린더 업무 · 회의 메모(`ws/wkMtg`)
- [`docs/calendar.md`](docs/calendar.md) — 📆 캘린더 탭: 영업2팀 공유캘린더 시트 보기·고치기 → `ws/calReq` → 자동화 PC `cal-sheet.mjs` → 시트 웹 앱 `cal-sheet.gs`
- [`docs/cowork.md`](docs/cowork.md) — **별도 페이지** `cowork.html`: 디자인·생산·웹디자인·영업2팀 코스트코 상품개발 협업(단계·일정·시안·코멘트)

## ⚡ AUTO 탭
- **처음 화면**(`page-auto2`, 2026-11-13 영업2팀 · 2026-11-30 처음 화면 `_startTab` · 2026-12-10 탭 줄 순서는 🛍️ 홈이 맨 앞, AUTO는 그 다음, ⚙ 탭에서 숨기면 홈) · 로그인은 한 줄 칩(`_a2PlLine`, 안 된 곳 ❌ 칩 누르면 **늘 자동화 창**에 연다 — 자동화 창 모드 PC는 portalopen:, 다른 PC는 `ws/portalOpenReq` → saip-watch가 portal-open.vbs, 2026-12-11 새 탭으로 열지 않음: 일반 크롬 로그인은 자동화가 못 읽음) · 맨 위 고정(`#a2Top` sticky: 로그인 줄 → **📍 지금 상황판** `#a2Board`·`_a2BoardSync`, 로그인 칩은 안 된 곳 있을 때만 상황판에도: 칸마다 ❌멈춤·⏳진행 중·🙋내 차례·✅끝·⬜대기, 칸 테두리도 `data-a2s` 색, 요약 숫자(🙋 내 차례 N 등)를 누르면 그 상태 칸으로 `_a2BoardGoSt` — 단계 줄 `_a2ProgOf`에서 읽으니 새 칸도 저절로) · 로그인 줄 바로 아래 **🖥 PC 메모리 바**(`#a2Mem`·`_a2MemRender`, 2026-12-04 — 자동화 PC saip-watch `memReport`가 1분마다 `ws/pcMem`, 60% 미만 초록·80 노랑·90 주황·그 이상 빨강 깜빡임·15분 소식 없으면 회색, 많이 쓰는 프로그램 3개 + `✕ 닫기` → `ws/pcKillReq`, 시스템·node·claude 같은 닫을 수 없는 프로그램은 칩에서 뺌(`PC_KILL_BLOCK`=saip-watch `MEM_KILL_BLOCK`, 설명 풍선에는 남음 · saip-watch는 상위 10개 보냄), chrome·msedge는 자동화 창 빼고, 안 닫히면 다음 누름이 강제 · `🔍 크롬 탭` = 자동화 창 탭(제목·JS 메모리, 로그인 탭은 닫기 없음)·사람이 연 크롬 창(창 단위) 하나씩 닫기, 자동화 PC `chrome-tabs.mjs` → `ws/pcTabs`) · 메모리 바 맨 앞 **PC 끄기·켜기**(2026-12-11, `_a2PwHtml` — `ws/pcPowerReq` → saip-watch 절전, 잠든 동안 `automation/pc-sleep-loop.ps1`이 5분마다 깨어 켜기 요청 확인, 흐름은 `automation/pc-power.mjs` 맨 위) — 로그인 상태 6칸만(renderPortalLogin 끝에서 `#plSites`를 `#auto2PlSites`로 복사, 2칸 격자라 DSS26·DSS31 나란히) +
  홈쇼핑 칸(2026-11-19 3단계로 줄임): ① 파일 받기(OneDrive만 — 2026-11-30 메일 뺌) ② 중복 검사(PlayMD·이카운트·세매) ③ **세매 등록**(2026-12-01부터 AUTO 탭은 PlayMD 등록 안 함 — `A2_NO_PM`, 홈쇼핑·백화점몰·창고간이동·반품·코스트코 ⑥ 모두, `docs/sales.md` 맨 위) · 끝나면 요약 한 줄만(`whsRender`, 상세 `docs/sales.md`) ·
  `↗ 세매 열기`(새 탭) · `🚚 PlayMD 사입출고등록` = `saipAutoGo('hs')` · OneDrive 판매자료. PlayMD 자료 업로드는 넣지 않는다. 🤖 자동화 탭은 그대로 둔다.
  **칸 순서(2026-11-18): 로그인 상태(전체 폭) → 🏬 백화점 발주 → 🛒 코스트코 자동발주 → 🛍 홈쇼핑 판매등록(PlayMD → 세매 한 흐름, 백화점온라인몰과 같은 방식 `whsMainGo`) → 🏬 백화점몰 판매등록(옛 이름 백화점온라인몰 · PlayMD → 세매 한 칸, 세매 쪽은 홈쇼핑 칸을 본뜬 `wds*` — 홈쇼핑 칸을 고치면 같이 고칠 것, `docs/sales.md`) → 🏬 백화점몰 반품등록(2026-11-26, 세매만 — 반품리스트 「도매」 탭(입고일·해체일·상품명·수량·사유, 불량→BAD·그 밖 NH) → 📤 세매에 등록(`dr-ws-upload.mjs`) → 시트 정리(처리일·도매(완료) 이동·삭제, `dr-sheet-clean.mjs`·웹 앱 v5), `drRender`, `docs/returns.md`) → PlayMD 등록 단계표 4칸(`#auto2Reg`·`a2rRender`, 2칸씩: 창고간이동·매장출고·홈쇼핑 반품·코스트코 반품 — 원래 등록 함수 saipConfirmGo·saipCfSave·retPreviewGo·retAutoGo를 그대로 부름, `docs/orders.md`) → 세매(전체 폭)**.
  `🛒 코스트코 자동발주`(2026-11-17, `#auto2CcCard` — ccAutoRender 복사, ⑤ 회신 오면 미출고 확인 후 `✅ 승인` · 미출고 송장은 DSS에 안 올림 · ⑥ 사입출고+세매, 상세 `docs/costco.md`).
  그 아래 `🏬 백화점 도매 발주`(2026-11-17, `epRender`) — **2026-11-23부터 세매 [매장 판매 › 발주]의 미처리 건**(이카운트에서 뺌) → 도매발주서 → 김구남 센터장 메일(도매와 같은 형식) → 세매 '처리 완료'. 자동화 PC `automation/ecount-po.mjs`(상세 `docs/ecount.md` 끝).
  **진행 바**(2026-11-23 영업2팀 · 2026-12-09부터 막대 없이 글 — `_a2ProgHtml`: "⏳ 등록 진행 중 (2/3단계) ① … 끝 → ② … 진행 중"): 칸마다 제목 아래 한 줄(`.a2-prog`, `_a2ProgScan` — `#page-auto2`를 MutationObserver로 보고 다시 그림). 단계는 `_a2rRow`의 `data-a2st`·코스트코 `.cc-step`·백화점 도매 발주 숨은 표시에서 읽는다 — **새 칸도 단계를 `_a2rRow`로 그리면 바가 저절로 생긴다.** 단계 줄이 2개 이상인 칸은 `_a2StepTiles`(2026-12-07)가 맨 위에 코스트코 모양 단계 칸(상태·진행 글 `_a2TileSt` — 끝난 칸은 `100%`만, 2026-12-09 "완료표시 넘 많습니다"·그 단계 단추 — `↓ 자세히`는 2026-12-09 뺐다) · 끝난 단계(✅·➖) 아래 자세한 줄은 숨기고 단계 칸을 누르면 열고 닫는다(`_a2TileOpen`, 2026-12-09 — 입력칸 있는 줄은 그대로)을 저절로 얹는다 — 백화점몰 판매·반품, 등록 단계표 4칸. **단계는 순서대로**(2026-12-07): 앞 단계가 ✅·➖가 아니면 뒤 단계는 지난 기록이 있어도 ⬜ 대기(⏳·❌는 그대로) — `_a2SeqGate`(`_a2StepTiles`가 먼저 부름, 홈쇼핑은 whsRender, 코스트코는 ④ 슬랙 빼고 k값, 백화점 도매 발주는 `_epBlink` done 사슬). 칸 이름(`.a2-h > b`) 뒤에도 같은 계산의 진행 % 배지(`.a2-pct`, `_a2PctBadge`, 2026-11-25) — 홈쇼핑·백화점온라인몰의 접힌 요약은 `_a2DoneMarks(3)` 숨은 표시로 100%.
  % 배지 뒤에는 **제목 줄 단계 메뉴**(`.a2-hd`, `_a2HdSync`, 2026-11-26) — 번호(①…) 단계 칩, 끝 ✓초록·멈춤 ❌빨강, 멈춘 단계(없으면 안 끝난 첫 단계)만 깜빡, 누르면 `_a2HdGo`가 그 단계 줄로. 백화점 도매 발주는 자기 메뉴(`.ep-hd`)라 건너뛴다.
  **깜박임 막기**(2026-11-24): `#page-auto2` 안에서는 `innerHTML`에 지난번과 같은 글을 넣으면(그 뒤 자식이 안 바뀌었으면) 건너뛴다(`Element.prototype.innerHTML` 감쌈, `_a2ProgScan` 아래). 같은 글로 '초기화'하려면 먼저 `""`을 넣을 것.

## 🤖 자동화 탭
- 홈 다음 탭(`page-auto`, `renderAutoPage`, 2026-10-02 영업2팀) — 로그인 상태 · PlayMD 자료 업로드 4종 · 코스트코 자동 발주 · 도매 발주(주문배분현황) ·
  사입출고등록을 한 화면에(반품등록 2 · 미출고 반영 칸은 2026-12-01 뺐다 — AUTO 탭 단계표가 반품을 맡음, 원래 탭은 그대로). **새 카드를 만들지 않고 원래 화면의 카드 함수(`_saipCard`·`_retCard`)를 쓰거나,
  원래 화면을 그릴 때 복사한다(`_apCopy` — renderPortalLogin·ccAutoRender·ocAutoRender 끝)**. 원래 화면을 고치면 이 탭도 같이 바뀐다.
  DSS 두 아이디는 화면·슬랙 어디서나 팀 이름으로 쓴다(2026-12-11 영업2팀) — `ckr.5834226` 1번 창 = 스포츠용품팀 · `ckr.5834231` 2번 창 = 베이직팀(`_ccTeamNm`). DSS26·DSS31로 쓰지 말 것.
  카드 순서(2026-10-15): 로그인 상태+PlayMD 자료 업로드(한 칸) · 세일즈 매니지먼트 · 도매 · 코스트코 · 사입출고 · 반품. 위 네 칸은 4등분(`.ap-grid` repeat(4), 좁으면 2칸 · 2026-10-30), 사입출고·반품은 전체 폭.
  카드·칸마다 `⛶ 크게 보기`(2026-10-23, `bigToggle` — 칸에 `data-big="열쇠"` + `_bigBtn(열쇠)`, 제목 없는 카드는 `_bigWrap`). **고칠 수 있는 칸을 새로 만들면 이 단추도 단다.**
  카드·칸마다 `↗ 열기`(2026-10-15) — `apOpen(탭, id)`가 원래 탭으로 가서 그 칸까지 내려 잠깐 주황 테두리(세일즈 매니지먼트만 외부 사이트 새 탭).

## 🏠 홈
- **홈 화면은 🔎 상품검색(`#homePsCard`) + 🧾 이카운트 판매조회(`#homeA2s`)만 보인다**(2026-11-17 영업2팀 "나머지 모두 삭제"). 나머지 칸(요약 카드·로그인 상태·PlayMD 자료 업로드·전체 매출·연매출·카테고리·백화점 일별 등)은 **지우지 않고 CSS로 숨겼다**(`#homeA2s` 안 `<style>`) — AUTO·자동화 탭이 `_apCopy`로 복사해 쓰고 렌더 함수가 그 칸을 찾기 때문. 다시 보이려면 그 규칙 한 줄을 지운다. 아래 홈 관련 설명은 숨긴 칸 기준이다.

## 뺀 탭
- **PlayMD 사용 안 함(2026-12-02 영업2팀 "플레이엠디 관련 코드는 삭제 · 자료 받기도 끔")** — 자비스 `PM_OFF`·`PM_OFF_KINDS`(`_saipReqSet`이 PlayMD 요청을 막음), 자동화 PC `automation/playmd-off.flag`(saip-watch가 PlayMD 일을 받지 않음 · 매시 PlayMD 자료 받기 끔 · 창고간이동/매장출고 미리보기는 PlayMD 불러오기 건너뜀 · 세 곳 확인은 세매·이카운트만). 코스트코는 PlayMD 사입출고만 빠지고 세매·DSS 송장·판매현황은 그대로. 상품데이터·재고·판매일보 표는 마지막 PlayMD 자료에서 멈춘다. **🤖 자동화 탭도 이날 `#tabRemoved`로 뺐다**(남은 칸이 PlayMD 사입출고뿐). **2026-12-11 보이는 화면(홈·AUTO·주간회의 등)의 PlayMD 문구를 뺐고**, 자동화 PC의 PlayMD 전용 스크립트(`playmd-daily`·`playmd-store-sale`·`playmd-move-all`·`pm-backup`·`run-daily*.cmd`·`run-now.cmd`)는 `automation/_playmd-old/`로 옮겼다· **같은 날 자동화 PC 스크립트에서도 PlayMD를 모두 뺐다** — 미리보기만 남은 셋은 이름을 바꿈(`hs-saip`·`wh-move`·`store-out`, 저장은 안 함), PlayMD만 하던 `playmd-return`·`unship-saip`·`wholesale-pull`·`playmd-ui`·`playmd-login`·`run-hs-saip.cmd`·`setup-schedule.ps1`도 `_playmd-old/`로, saip-watch의 PlayMD 요청 종류(pms·pmw·wsu·hr·cr·wp·us)·매시 받기·코스트코 PlayMD 다시 하기도 지움 · 작업 스케줄러도 `Jarvis-Saip-Watch`·`Jarvis-Saip-Watch-Guard`로 새로 만들고 옛 `PlayMD-…` 작업은 지움. 숨은 탭(사입출고·반품·미출고·발주서 변환·판매일보·재고이관·이카운트·숨은 홈·매장별 일별매출)의 PlayMD 단추·안내도 12/11 뺐다 — PlayMD만 하던 함수(`unshipRegister`·`ocAutoPull`·`dlPlayMD`·`auRunNow`)는 지우고, `dsPmsGo`는 이카운트 갈래만 남김. PlayMD가 든 주석(12/11)과 `PM_OFF`·`A2_NO_PM` 상수·그 갈래(12/11 — 늘 끔이라 접어 지움, 막는 요청 목록은 `SAIP_OFF_KINDS`)도 지웠다. 이카운트 창고 담기의 PlayMD 창고재고·일별매출 판매일보 채우기·세일즈 매니지먼트 받기 앞 PlayMD 판매일보 단계도 뺌. 남은 `playmd`는 일별매출 저장 열쇠(`cell.playmd`, 11월부터 이카운트 칸)·EDI 실행 주소 `playmdedi:`·CX팀 양식 머리글 `상품컬러명(플레이엠디)`뿐(바꾸면 저장 자료·자동화 PC·CX 양식이 깨짐). 상품·재고·판매일보 엑셀 읽기(`#auProdIn`)는 남김 · 로스 품의서 `📤 판매일보`(PlayMD 엑셀 올리기)도 12/11 뺐다.
- **🧮 이카운트·📋 전략회의·🔄 재고이관·💡 코스트코 제안상품 탭은 2026-11-25 탭 줄에서 뺐다** — 버튼은 숨은 `#tabRemoved`에 두어 `switchTab`이 그대로 동작, 화면 코드는 남김(`docs/ecount.md` 맨 위).
- **🚚 사입출고등록 탭도 2026-12-02 같은 방식으로 뺐다**(`#tabRemoved` — AUTO 탭이 그 화면의 날짜 칸·등록 단추·`saipAutoGo`를 쓰므로 화면은 남김). 🏷️ 홈쇼핑 코드매칭표(`#hsCodeMatch*`)는 AUTO 탭 🛍 홈쇼핑 판매등록 밑으로 옮겼다.
- **📊 판매일보 탭도 2026-12-03 같은 방식으로 뺐다**(`#tabRemoved` — 상품데이터·판매 화면 코드는 다른 탭이 쓰므로 남김, `switchTab('sales')`는 그대로 동작).
- **🧾 등록 묶음(드롭다운)도 2026-12-03 뺐다** — ↩ 반품등록·📮 미출고 반영은 `#tabRemoved`(AUTO 탭이 반품 함수를 그대로 씀, 화면 남김), 📦 송장건수는 탭 줄에 따로 한 탭(`#tab-invcount`)이었다가 **2026-12-09 바로가기 칩 「송장건수」로 옮기고 탭은 `#tabRemoved`**(화면 남김).
- **🏬 백화점 탭도 2026-12-08 같은 방식으로 뺐다**(`#tabRemoved`, 화면 남김 — `switchTab('dept')`는 그대로 동작).
- **📦 발주 묶음(드롭다운)도 2026-12-08 뺐다**(`#tabRemoved`, 화면 남김, `docs/orders.md` 맨 위).
- **🎨 힉스필드·📄 PDF 탭도 2026-11-30 같은 방식으로 뺐다**(`#tabRemoved`, 3D 집기 실사 저장은 그대로, `docs/higgsfield.md`·`docs/pdf.md` 맨 위).
- **🧊 3D 집기1·2는 탭 줄에 따로 두 탭**(2026-11-25 `🧊 3D 집기 ▾` 드롭다운으로 묶었다가 2026-12-09 "집기 1,2 모두 탭으로" 다시 풂, `docs/floorplan.md` 맨 위).

## 바로가기
- 칩은 `#homeQuick` 한 곳에서 `flex-wrap`으로 흘린다. **앞의 몇 개를 2열 격자(`.qc-2col`)로 묶지 말 것** —
  그 블록이 통째로 자리를 차지해 뒤 칩들이 엉뚱한 줄로 밀려났다(2026-09-23). 지금은 `.qc-2col{display:contents}`다. PC에서는 위아래를 최대한 줄였다(2026-12-09, `dsCL` 안 `@media (min-width:701px)` — 칩 높이 약 21px).
- **로그인(SSO) 주소를 직접 조립하지 말 것.** 코스트코 DSS 바로가기가 Keycloak `openid-connect/auth?...`를
  직접 만들고 `redirect_uri`에 `#/costcokr/dropship/`(이미 프래그먼트가 있는 주소)를 넣어 두었는데,
  `response_mode=fragment`라 로그인 후 `#/costcokr/dropship/&session_state=…&code=…`처럼 프래그먼트가 덧붙어
  SPA 라우터가 경로를 못 찾고 **404**가 났다. 바로가기는 서비스 주소만 두고 로그인은 그쪽에 맡긴다.

## 표 입력칸 = 엑셀처럼
- 표(`td`) 안 글자·숫자 입력칸은 모두 엑셀처럼 동작한다(2026-12-07 영업2팀) — 고른 칸 초록 테두리, 방향키·Enter로 옆·아래 칸, F2·마우스로 누르면 칸 안에서 고치기. `</body>` 바로 앞 공통 블록 하나가 맡으니 **새 표도 저절로 적용된다.** 빼려면 표나 칸에 `class="xl-off"`. `onkeydown` 같은 키 속성·`list`가 있는 칸은 키 이동만 빠진다. 직매입(`#cdWrap`)은 자기 `cdKey`.

## 모바일 (≤700px)
- 메인 `</style>` 바로 앞 `모바일 보정` 블록에 모은다 — 앞쪽 규칙이 `!important`라 뒤에 와야 이긴다.
- 그 바로 뒤 `모바일 전체 보정`(2026-12-08)이 모든 탭에 걸린다: 인라인 `min-width:2xx~3xxpx` 칸은 0으로, 3~5등분 인라인 격자는 2칸으로, 카드에 바로 놓인 표는 표 안 스크롤, 아난티 끌어놓기 칸은 숨김. **새 화면도 375px에서 옆으로 밀리지 않는지(`scrollWidth`) 볼 것.**
- 백화점 카드: 카드를 화면 폭(`calc(100vw - 58px)`)으로 넓히고 매출 현황(`s-tbl`)·베스트(`b-tbl`)를 `table-layout:fixed`로 줄여
  **합계 열이 잘리지 않게** 한다(예전엔 270px 카드에 364px 표라 잠실·청량리 합계가 안 보였다).
- 바로가기(`#qcBar`)는 **맨 아래로 옮기고**(`_qcPlace`, 자리표시 `#qcBarHome`, resize·DOMContentLoaded에서 다시 판단) **한 줄에 3개** 격자.

## 화면 색
- **2026-12-08부터 Claude·Linear 디자인 보정**(`index.html` 끝 `<style id="dsCL">`, 크림 `#faf9f5`·코랄 주 단추·먹색 탭 줄·상태 칸 왼쪽 띠) — 기준과 새 화면 규칙은 [`docs/design/README.md`](docs/design/README.md). 아래 `#fbf6ec` 크림 설명은 그 전 기준.
- **5색 팔레트**(2026-12-08 영업2팀 "컬러 5개까지만" — 처음엔 9색): `dsCLjs`가 화면의 모든 색(인라인·화면 코드의 style·dsCL)을 가장 가까운 한 색으로 바꾼다 — 먹색 `#141413`(회색 글자·선은 먹색을 투명하게 — 보조 글자 .86, 2026-12-08 .62에서 진하게) · 크림 `#f5f0e8` · 흰색 · 코랄 `#b85f3e`(강조·지금·오류, 청록·파랑·보라·빨강·주황도) · 초록 `#15803d`(완료). 옅은 상태 바탕은 크림. **새 화면은 아무 색이나 써도 이 9색으로 바뀐다**(종이 미리보기 `SKIP`은 그대로). 이모티콘은 빈 글꼴로 숨긴다(처음엔 휴대폰만, 2026-12-08부터 PC도)(`#mobEmo`·`#mobEmoJs`, 상태 표시 ✅❌⏳⚠ 등은 남김, 🙋 내 차례는 2026-12-08 숨김).
- **어두운 톤은 꺼 두었다**(2026-10-13 영업2팀 "원래대로") — 지금은 예전 밝은 화면(홈 대시보드 `#homeDash`는 2026-11-17 홈에서 뺐다 — 그 자리에 `🧾 이카운트 판매조회` `#homeA2s`, 상세 `docs/ecount.md`).
  다시 켜려면 `<body class="jv-dark">`(홈 대시보드 색 `#05070D` · 판 `#0B0F17` · 강조 `#007EEC`, 홈·모든 탭).
  `jv-dark`가 없으면 `_jvRun`·관찰자는 아무것도 안 한다(2026-12-09 — 꺼져 있어도 돌아 자비스 연 직후 7초쯤 낭비, 자동화 PC 미리보기가 느렸다).
  인라인 색은 `_jvFix`(index.html, `switchTab` 바로 위)가 화면을 읽어 바꾼다 — 밝은 배경→어두운 판, 어두운 글자→밝은 글자, 청록→파랑.
  그래서 **새 화면은 지금처럼 밝은 화면 기준 색으로 써도 된다.** 단 `:hover` 색은 JS가 못 읽으니 `jv-dark` CSS 블록(`#homeDash` 스타일 아래)에 어두운 값을 넣고,
  PDF로 찍는 종이 미리보기는 `JV_SKIP`에 넣거나 `class="jv-paper"`를 달아 흰 종이로 둔다. body에서 `jv-dark`를 빼면 예전 밝은 화면.
- (밝은 화면 기준) 배경이 크림색(`#fbf6ec`)이라 옅은 회색 글자는 잘 안 보인다. **힌트·보조 문구는 `#5b6675`**(대비 5.4:1)를 쓴다.
  예전에 쓰던 `#94a3b8`은 대비가 2.4:1이라 읽기 어려워 전부 바꿨다 — 새 문구를 넣을 때도 `#94a3b8`을 쓰지 말 것.
  단 상단 네비·홈 상단 카드처럼 **어두운 배경 위**에서는 밝은 색(`#cfe6e6`·`#a5b4fc` 등)이 맞으므로 건드리지 않는다.

## 배포 방법
```powershell
git add index.html
git commit -m "수정 내용"
git push
```
push하면 GitHub Pages에 자동 반영됨 (1~2분 소요).

## 주의사항
- JS 수정 시 문법 오류에 주의 (오류 시 검색 자체가 안 됨)
- `index.html`이 1.9MB로 크므로 Read 시 offset/limit 분할 필요
- 기능을 고치면 `docs/`의 해당 문서도 같이 고친다 — 이 파일에는 기능 상세를 다시 적지 말 것(매 요청마다 통째로 읽힌다).
