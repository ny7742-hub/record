# 📈 한국 주식 관심종목 (나만 보기)

2026-12-15 사용자 요청("자비스에 만듭니다" · 나만 보기 · 같은 날 "GitHub 시세 쓰는 쪽으로"). **영업2팀 업무 기능이 아니다** — 탭 줄에 없고, 켠 브라우저에만 보인다.

## 켜기·끄기
- 자비스 주소 끝에 `#kstock`을 붙여 한 번 열면(`https://ny7742-hub.github.io/record/#kstock`) 그 브라우저에 `localStorage.kstockOn=1` → 왼쪽 아래 `📈 주식` 단추.
- `#kstock-off`로 열면 단추가 사라진다. 다른 브라우저·팀원 화면에는 아무것도 안 생긴다.
- 코드: `index.html` 맨 끝 `<script id="kstockJs">` 한 블록(지우면 기능 전체가 빠진다). `switchTab`·탭 줄·Firebase는 건드리지 않는다.
- 창(`#ksPanel`)에 `class="jv-paper"`를 달아 5색 팔레트(`dsCLjs`)가 건너뛴다 — 오름 빨강·내림 파랑을 지키려고.

## 데이터 — 매매 점검기(`trader.html`, `docs/trader.md`)와 같은 GitHub 수집
- 자비스(브라우저)는 네이버 증권을 직접 못 부른다(다른 사이트 요청 막힘). 그래서 **GitHub Actions** `trader-quotes.yml`(평일 장중 30분마다 + 장 마감 뒤)이 모은 것을 `raw.githubusercontent.com/…/quotes-data/trader/`에서 읽는다. 자동화 PC·Firebase는 안 쓴다.
  - `trader/fetch.mjs`(원래 있던 것) → `index.json`·`<코드>.json` 일봉 — 60일 작은 그래프
  - **`trader/info.mjs`(이 기능으로 추가)** → `info.json` = `{updated, order[], miss[], items:{코드:{name, mkt, close, chg, pct, state, tradedAt, vol, mcap, per, pbr, cnsPer, divYield, frgnRate, w52h, w52l, trend[5일 {d, close, frgn, inst, indiv}], rs[리포트 2건], stale}}}`
    — 네이버 증권 모바일 `/api/stock/{코드}/basic`(현재가·전일 대비, 공식 값)·`/integration`(지표·투자자별 순매수·리포트). User-Agent 없으면 403. 한 종목이 실패하면 지난 값을 `stale:true`로 남긴다.
  - info.json이 아직 없으면 index.json의 가격·등락률만 보인다(`lite`).
- 창을 열면 읽고, 열려 있으면 5분마다 다시 읽는다(`다시 읽기`는 바로). 현재가는 **수집 시각 기준**(실시간 아님).
- 관심종목 = `trader/watch.json`의 `codes`(6자리) — **매매 점검기와 같이 쓴다.** 창의 `관심종목 바꾸기 ↗`가 GitHub 편집 화면을 연다. main에서 고치면 push 트리거로 바로 한 번 수집.
- 저장소가 공개라 관심종목 목록·수집 자료도 공개다. 보유 수량·평단가 같은 건 넣지 말 것.
- pykrx는 쓰지 않는다 — 1.2.x부터 KRX 회원 아이디·비밀번호(`KRX_ID`·`KRX_PW`)가 있어야 데이터가 나온다(2026-12-15 확인).
- 처음엔 자동화 PC(`tools/kstock/kstock.mjs` → Firebase `ws/kstock`)로 만들었다가 같은 날 이 방식으로 바꿨다(자동화 PC 연결이 필요 없게). `ws/kstock`은 쓰지 않는다.

## 화면
- 맨 위: 마지막 수집 시각 · `관심종목 바꾸기 ↗` · `다시 읽기` · 관심종목 칩(이름·코드).
- 표: 종목·현재가·전일 대비(▲▼, 등락률)·60일 그래프·거래량·시총·PER/PBR·외인 소진율·최근일 외국인/기관 순매수(주). 줄을 누르면 5거래일 투자자별 순매수·52주 위치·배당·추정 PER·증권사 리포트·네이버 링크.
- 조회만 한다. 주문 기능 없음. 아래에 "참고용 · 투자 판단과 책임은 본인" 문구.
