# 📈 주식 탭 — 한국 주식 관심종목 (개인용)

2026-12-15 사용자 요청("자비스에 만듭니다" · 나만 보기 · 같은 날 "GitHub 시세 쓰는 쪽으로" · "자비스에 탭으로"). **영업2팀 업무 기능이 아니다** — 개인용 탭, 본인 계정에서만 보인다.

## 탭 (2026-12-15 "자비스에 탭으로")
- 탭 줄 맨 끝 `📈 주식`(`#tab-kstock` → `#page-kstock`, `switchTab('kstock')` → `ksShow()`). **💴 엔화·🛒 쿠팡처럼 본인 계정에서만 보인다**(`_meTabs` — `body:not(.me-on) #tab-kstock` 숨김, 다른 계정이 열면 홈으로). 이 탭에서는 바로가기 줄도 숨긴다(`fx-on`).
- 처음엔 탭 없이 `#kstock` 주소로 켠 브라우저에만 왼쪽 아래 단추·겹침 창이었다가 같은 날 탭으로 바꿨다(그 주소·단추는 없앰).
- 코드: 화면 자리는 `#page-fx` 바로 뒤 `#page-kstock`(`class="jv-paper"` — 5색 팔레트 `dsCLjs`가 건너뜀, 오름 빨강·내림 파랑을 지키려고), 내용은 `index.html` 맨 끝 `<script id="kstockJs">`.

## 데이터 — 매매 점검기(`trader.html`, `docs/trader.md`)와 같은 GitHub 수집
- 자비스(브라우저)는 네이버 증권을 직접 못 부른다(다른 사이트 요청 막힘). 그래서 **GitHub Actions** `trader-quotes.yml`(평일 장중 30분마다 + 장 마감 뒤)이 모은 것을 `raw.githubusercontent.com/…/quotes-data/trader/`에서 읽는다. 자동화 PC·Firebase는 안 쓴다.
  - `trader/fetch.mjs`(원래 있던 것) → `index.json`·`<코드>.json` 일봉 — 60일 작은 그래프
  - **`trader/info.mjs`(이 기능으로 추가)** → `info.json` = `{updated, order[], miss[], items:{코드:{name, mkt, close, chg, pct, state, tradedAt, vol, mcap, per, pbr, cnsPer, divYield, frgnRate, w52h, w52l, trend[5일 {d, close, frgn, inst, indiv}], rs[리포트 2건], stale}}}`
    — 네이버 증권 모바일 `/api/stock/{코드}/basic`(현재가·전일 대비, 공식 값)·`/integration`(지표·투자자별 순매수·리포트). User-Agent 없으면 403. 한 종목이 실패하면 지난 값을 `stale:true`로 남긴다.
  - info.json이 아직 없으면 index.json의 가격·등락률만 보인다(`lite`).
- 탭을 열면 읽고, 열려 있으면 5분마다 다시 읽는다(`다시 읽기`는 바로). 현재가는 **수집 시각 기준**(실시간 아님).
- 관심종목 = `trader/watch.json`의 `codes`(6자리) — **매매 점검기와 같이 쓴다.** 탭의 `관심종목 바꾸기 ↗`가 GitHub 편집 화면을 연다. main에서 고치면 push 트리거로 바로 한 번 수집.
- 저장소가 공개라 관심종목 목록·수집 자료도 공개다. 보유 수량·평단가 같은 건 넣지 말 것.
- pykrx는 쓰지 않는다 — 1.2.x부터 KRX 회원 아이디·비밀번호(`KRX_ID`·`KRX_PW`)가 있어야 데이터가 나온다(2026-12-15 확인).
- 처음엔 자동화 PC(`tools/kstock/kstock.mjs` → Firebase `ws/kstock`)로 만들었다가 같은 날 이 방식으로 바꿨다(자동화 PC 연결이 필요 없게). `ws/kstock`은 쓰지 않는다.

## 화면
- 맨 위: 마지막 수집 시각 · `관심종목 바꾸기 ↗` · `다시 읽기` · 관심종목 칩(이름·코드).
- 표: 종목·현재가·전일 대비(▲▼, 등락률)·60일 그래프·거래량·시총·PER/PBR·외인 소진율·최근일 외국인/기관 순매수(주). 줄을 누르면 5거래일 투자자별 순매수·52주 위치·배당·추정 PER·증권사 리포트·네이버 링크.
- 조회만 한다. 주문 기능 없음. 아래에 "참고용 · 투자 판단과 책임은 본인" 문구.
