# 매매 점검기 (`trader.html`) — 별도 페이지

판매일보와 상관없는 **개인용 모의 매매 점검 도구**(2026-12-14). 트렌드코어 스킬공유자료실 #081 「클로드 주식 자동 매매」(day-trader-skill)의 흐름을 한 화면에 옮김.
주소: https://ny7742-hub.github.io/record/trader.html · 실제 주문 없음(모의 장부만, 이 브라우저 localStorage `trchk-gh1`).

## 흐름
시세 자료 → 차트 신호(골든·데드크로스, 20봉 신고가, 추세 속 눌림, RSI 과매도·과매수 + 같은 신호의 과거 N봉 뒤 결과)
→ 청산 계획(비우면 종가 · 2×ATR 손절 · 손익비 2) → 타임머신(최근 봉 부트스트랩 N회, 한 봉에 둘 다 닿으면 손절로 셈)
→ 예산(1회 최대 손실·한 종목 비중으로 수량) → 리스크 8규칙 PASS/BLOCK → 통과일 때만 모의 주문(확인 창) → 장부(청산·손익·되돌리기).

## 시세 자동 수집
- 브라우저는 네이버·야후 시세를 직접 못 읽는다(CORS 막힘, 2026-12-14 확인). 그래서 **GitHub Actions** `.github/workflows/trader-quotes.yml`가
  평일 KST 09:07~15:37 30분마다 + 15:52에 `trader/fetch.mjs`를 돌려 네이버 증권 일봉 400개(`fchart.stock.naver.com`, 안 되면 야후 `.KS`/`.KQ`)를 받는다.
- 결과는 **`quotes-data` 브랜치**에 커밋 하나로 덮어쓴다(`trader/index.json`, `trader/<코드>.json`) — main 기록·Pages 배포를 어지럽히지 않게. 페이지는 `raw.githubusercontent.com`(CORS 허용, 5분 캐시)에서 읽고 열려 있으면 5분마다 다시 읽는다.
- 관심 종목은 `trader/watch.json`의 `codes`(6자리). main에서 고치면 push 트리거로 바로 한 번 수집.
- 같은 실행에서 `trader/info.mjs`가 지표(`info.json` — PER·PBR·시총·외국인/기관 순매수·리포트)도 받는다(2026-12-15, 자비스 📈 주식 창용, `docs/kstock.md`). 이 페이지는 안 읽는다. 자비스 📈 주식 탭의 **신호 칸이 이 페이지의 `SIG`·`sma`·`rsi` 계산을 그대로 옮겨 쓴다** — 여기 신호를 고치면 index.html `kstockJs`의 `sigCalc`도 같이 고칠 것. 실패해도 시세 수집에는 영향 없음(`continue-on-error`).
- `trader/stocks.mjs`가 하루 한 번 코스피·코스닥 종목 이름 목록(`stocks.json`)을 받는다(자비스 📈 주식 탭 종목 검색기). **`watch.json`은 자비스 📈 주식 탭에서도 바로 고친다**(본인 GitHub 토큰으로 main에 커밋) — 거기서 넣고 뺀 종목이 이 페이지 목록에도 반영된다.
- schedule 실행은 기본 브랜치(main)의 워크플로만 돈다. GitHub 예약 실행은 몇 분~수십 분 늦을 수 있다.
- 관심 종목에 없는 종목은 페이지의 「CSV 직접 넣기」(날짜·시가·고가·저가·종가 제목 자동 인식).
