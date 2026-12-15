# 📈 한국 주식 관심종목 (나만 보기)

2026-12-15 사용자 요청("자비스에 만듭니다" · 나만 보기 · 자동화 PC가 가져오기). **영업2팀 업무 기능이 아니다** — 탭 줄에 없고, 켠 브라우저에만 보인다.

## 켜기·끄기
- 자비스 주소 끝에 `#kstock`을 붙여 한 번 열면(`https://ny7742-hub.github.io/record/#kstock`) 그 브라우저에 `localStorage.kstockOn=1` → 왼쪽 아래 `📈 주식` 단추.
- `#kstock-off`로 열면 단추가 사라진다. 다른 브라우저·팀원 화면에는 아무것도 안 생긴다.
- 코드: `index.html` 맨 끝 `<script id="kstockJs">` 한 블록(지우면 기능 전체가 빠진다). `switchTab`·탭 줄은 건드리지 않았다.
- 창(`#ksPanel`)에 `class="jv-paper"`를 달아 5색 팔레트(`dsCLjs`)가 건너뛴다 — 오름 빨강·내림 파랑을 지키려고. 칩 빼기 표시는 `×`(이모티콘 숨김 글꼴이 `✕`를 가린다).

## 데이터 흐름
자비스(브라우저)는 네이버 증권을 직접 못 부른다(다른 사이트 요청이 막힘). 그래서 요청만 남기고 자동화 PC가 받아 넣는다.

| 자리 | 누가 씀 | 내용 |
|---|---|---|
| `ws/kstock/list` | 자비스 | 관심종목 배열(이름 또는 6자리 코드, 30개까지) |
| `ws/kstock/req` | 자비스 `지금 새로고침`·목록 바꿀 때 | `{at, by}` |
| `ws/kstock/data` | 자동화 PC | `{at, by, order[], miss[], error, items:{코드:{name, mkt, close, chg, pct, state, tradedAt, open, high, low, vol, mcap, per, pbr, cnsPer, divYield, frgnRate, w52h, w52l, trend[5일 {d, close, frgn, inst, indiv}], rs[리포트 2건], h[60일 종가]}}}` |
| `ws/kstock/watch` | 자동화 PC | `{at}` 1분마다 — 3분 넘게 없으면 "꺼짐" |

`ws/` 아래라 **승인된 팀원은 Firebase에서 읽을 수 있다**(화면만 숨김). 개인 보유 수량·평단가 같은 건 넣지 말 것.

## 자동화 PC: `tools/kstock/kstock.mjs`
- 설치할 것 없음(Node 18+ 내장 fetch). 네이버 증권 비공식 공개 주소 3곳:
  `ac.stock.naver.com/ac`(이름→코드) · `m.stock.naver.com/api/stock/{코드}/integration`(PER·PBR·시총·외인소진율·52주·투자자별 순매수·리포트)·`/basic`(현재가·전일 대비 — 차트 종가끼리 빼면 전일 종가가 달라 -3,200/-3,500으로 틀린 적이 있다) · `fchart.stock.naver.com/sise.nhn`(60일 종가).
  User-Agent 없으면 403. 네이버가 바꾸면 멈출 수 있다 → `data.error`에 이유.
- pykrx는 쓰지 않는다 — 1.2.x부터 KRX 회원 아이디·비밀번호(`KRX_ID`·`KRX_PW`)가 있어야 데이터가 나온다(2026-12-15 확인).
- `node kstock.mjs 삼성전자 000660` → JSON 출력만(쓰지 않음). 시험할 때.
- `kstockTick({get, set})` — saip-watch가 몇 초마다 불러도 된다. 스스로 줄인다: 신호 1분마다, 시세는 ① 새로고침 요청(`req.at > data.at`) ② 장중(평일 09:00~15:40 KST) 10분 지남 ③ 장 마감(15:50) 뒤 그날 아직 안 받았을 때. 종목 사이 0.25초 쉰다.
- **연결은 자동화 PC에서 해야 한다**(`C:\영업2팀\automation`, 이 저장소 밖 — `jarvis-rest.mjs` `wsRaw`로 읽고 쓰기). 자동화 PC의 Claude Code에 아래를 붙여 넣는다:

```text
record 저장소의 tools/kstock/kstock.mjs 를 C:\영업2팀\automation\kstock.mjs 로 복사하고 saip-watch.mjs 에 연결해줘.
- saip-watch 가 higgs-gen.mjs(higgsTick)를 부르는 것과 같은 방식으로, 따로 kstockTick 을 부르게 해줘(1분에 한 번이면 충분).
- kstockTick 에는 { get: 경로 → 값, set: (경로, 값) } 를 넘겨야 해. jarvis-rest.mjs 의 wsRaw 쓰는 법을 읽고 그에 맞게 감싸줘.
- 먼저 node kstock.mjs 삼성전자 로 데이터가 나오는지 확인하고, 연결 뒤 ws/kstock/watch 가 1분마다 바뀌는지 확인해줘.
- 주문·매매 기능은 넣지 마. 다른 자동화(세매·코스트코 등) 흐름은 건드리지 마.
- 끝나면 saip-watch 를 다시 켜야 하는지 알려줘.
```

## 화면
- 맨 위: 자동화 PC 신호 · 마지막 갱신(누가 요청). 입력칸(쉼표로 여러 개, Enter) · `추가` · `지금 새로고침` · 관심종목 칩(× 빼기).
- 표: 종목·현재가·전일 대비(▲▼, 등락률)·60일 작은 그래프·거래량·시총·PER/PBR·외인 소진율·최근일 외국인/기관 순매수(주). 줄을 누르면 5거래일 투자자별 순매수·52주 위치·배당·추정 PER·증권사 리포트·네이버 링크.
- 못 찾은 이름은 `못 찾은 종목`, 받기 실패는 `❌ 받아오기 실패`.
- 조회만 한다. 주문 기능 없음. 아래에 "참고용 · 투자 판단과 책임은 본인" 문구.
