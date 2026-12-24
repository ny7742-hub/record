# 회원 승인제 (2026-09 영업2팀)

`CLAUDE.md`에서 분리한 상세 문서. 내용은 그대로이고 위치만 옮겼다.

- **이메일 로그인 링크(비밀번호 없음) → 이름 입력(승인 대기) → 관리자 [승인] → 사용**, 나중에 관리자가 [삭제]하면 그 사람은 즉시 닫힌다.
  (처음엔 Google 로그인이었으나 2026-09 영업2팀 요청으로 이메일 방식으로 바꿨다.)
  **이메일만 적고 바로 들어가게 하면 안 된다** — 팀원 이메일을 아는 사람이면 누구나 그 사람으로 들어온다.
  그래서 `sendSignInLinkToEmail`로 메일함에 링크를 보내고(`authSendLink`), 링크로 돌아오면 `_authCompleteLink`가 로그인한다.
  보낸 이메일은 `localStorage.authEmailForSignIn`에 두고, 다른 브라우저에서 링크를 열면 이메일을 한 번 더 묻는다.
  링크 처리 중에는 `_authLinkPending`으로 로그아웃 콜백이 화면을 덮어쓰지 못하게 막는다(안 막으면 이메일 재입력 화면이 사라진다).
  로그인 후 주소창의 일회용 코드(`oobCode`)는 `history.replaceState`로 지운다.
  헤더 오른쪽 `authChip`에 이름·로그아웃, 관리자면 `👥 사용자 관리`(대기 인원 표시).
- **로그인 링크 메일은 무료(Spark) 요금제에서 프로젝트 전체 하루 5통뿐이다**(2026-09-29 첫 도입일에 3명 + 자동화 로그인으로 바로 `auth/quota-exceeded`).
  그래서 같은 로그인 화면에 **`Google 계정으로 로그인`**(`authGoogle`, `signInWithPopup` → 팝업이 막히면 `signInWithRedirect`)을 같이 둔다 —
  메일을 안 보내 한도가 없다(콘솔 Google 제공업체는 켜져 있음). 승인은 똑같이 관리자가 한다(Google 계정 이메일이 대기 목록에 뜬다).
  한도 초과 문구도 Google 로그인을 안내한다.
  **휴대폰 보완**(2026-11-06 영업2팀 "구글로그인이 안됩니다 — 눌러도 반응을 안함", 삼성 인터넷): 팝업이 소리 없이 막히거나 새 탭으로 열려 결과가 안 돌아오면 아무 반응이 없어 보였다.
  누르면 단추가 `⏳ Google 로그인 창 여는 중…`으로 바뀌고 3초 뒤 아래에 **`이 창에서 Google 로그인`**(`authGoogleRedirect` — 페이지 이동 방식) 단추가 나온다.
  페이지 이동 전에 `sessionStorage.authGoogleRedirAt`을 적고, 돌아오면 `_authGoogleRedirectCheck`가 `getRedirectResult`를 봐서 오류나 '돌아왔는데 로그인 정보 없음'을 로그인 화면에 적는다
  (예전엔 조용히 로그인 화면으로 돌아왔다). 로그인 정보가 없는 흔한 원인: authDomain(`whitesands-sales-team-2.firebaseapp.com`)이 사이트 주소와 달라 다른 사이트 쿠키를 막는 브라우저(삼성 인터넷 스마트 안티 트래킹·사파리)에서는 결과를 못 받는다 → 이메일 링크나 크롬 안내. 자동화(`jarvis-login.mjs`)는 Google이 자동화 브라우저 로그인을 막으므로 **이메일 링크**로 한다.
  **앱 안 브라우저**(2026-11-09 영업2팀, 휴대폰 `location.protocol must be http, https… web storage must be enabled`): 카카오톡·네이버·슬랙 등에서 링크를 열면 저장소가 막혀 팝업·이동 둘 다 `auth/operation-not-supported-in-this-environment`가 나고 Google도 앱 안 로그인을 막는다.
  `_authInApp()`(UA로 KAKAOTALK·NAVER(inapp·Line·Instagram·FB·Slack·DaumApps·BAND·Teams, 안드로이드 `; wv)`)이면 Google 창을 열지 않고 `_authInAppHelp`가 안내 + **`크롬으로 열기`**(`authOpenExternal` — 카카오톡은 `kakaotalk://web/openExternal`, 안드로이드는 크롬 `intent://`, 아이폰은 주소 복사 후 사파리 안내)를 띄운다. 그 오류 코드·`web-storage-unsupported`(시크릿 창·쿠키 차단)도 같은 안내.
  **삼성 인터넷 일반 탭**(2026-11-13 영업2팀 스크린샷 `Google 로그인 실패: This operation is not supported…`): 팝업이 그 오류를 내면 예전엔 페이지 이동 방식으로 넘겼는데 이동도 똑같이 실패하고, 돌아온 뒤 `getRedirectResult` 오류가 영어 원문으로 떴다. 이제 팝업에서 그 오류면 이동하지 않고 바로 `_authInAppHelp`, 돌아온 뒤 오류도 `_authGoogleFail`로 보낸다. 삼성 인터넷(UA `SamsungBrowser`)이면 안내 문구가 비밀 모드·스마트 안티 트래킹·쿠키 차단을 짚는다.
  **진짜 원인 — localStorage 꽉 참**(2026-11-18 영업2팀, 시크릿 창이 아닌 휴대폰에서도 `operation-not-supported…` → `크롬으로 열기`): Firebase v8은 localStorage에 시험 한 줄을 써 보고 실패하면 '저장 불가 환경'으로 보고 Google 로그인을 거부하며 로그인 유지도 못 한다. 팀 자료 캐시(FB_PATH)로 꽉 차도 똑같이 실패한다.
  그래서 `_authFreeStorage()`가 페이지를 열 때(Firebase 로그인을 처음 쓰기 전)와 Google 단추를 누를 때 64KB를 써 보고, 안 되면 FB_PATH 캐시를 **큰 것부터** 지운다(로그인 뒤 Firebase에서 다시 채워진다). 이어서 `setPersistence(LOCAL)`로 한 번 로그인하면 계속 유지.
  **순서 주의**(같은 날 두 번째 스크린샷 `Be sure to include authDomain…` = `auth/auth-domain-config-required`): v8 로그인은 **만들어지는 순간** 저장공간이 막혀 있으면 Google 팝업·이동 기능을 붙이지 않는다. `firebase.database()`가 로그인을 같이 만들므로 `var fbDB=firebase.database()`를 `_authFreeStorage()` **뒤로** 옮겼다 — 앞에 두면 버튼 누를 때 비워도 이 오류가 난다.
- **화면 게이트만으로는 막히지 않는다** — 페이지 코드에 DB 주소가 있어 누구나 REST로 `ws/` 전체(`quickCreds` 포함)를 읽을 수 있었다.
  실제 잠금은 저장소의 **`database.rules.json`** 을 Firebase 콘솔 Realtime Database → 규칙에 붙여넣어야 한다.
  규칙: `ws/`는 `access/members/{uid}`가 있는 사람만 읽기·쓰기, `access/pending/{uid}`는 본인만 요청, 승인·삭제는 `access/admins`만.
- **켜지는 시점**: `access/meta/bootstrapped`가 생긴 뒤부터 게이트가 뜬다(`_authGateOn`). 그 전엔 예전처럼 쓰고
  헤더에 `🔐 회원 승인제 시작` 버튼만 있다 — Google 로그인을 콘솔에서 켜기 전에 게이트부터 뜨면 팀 전체가 못 들어오기 때문.
  규칙을 잠근 뒤에는 로그인 전 `bootstrapped` 읽기가 거부되는데 그것도 켜짐으로 본다.
  첫 관리자는 `bootstrapped`가 없을 때 한 번만 스스로 등록할 수 있다(`authBootstrap`, 규칙도 같은 조건).
- **리스너(`fbListen`)는 승인 뒤에 붙인다** — 규칙이 잠긴 상태에서 로그인 전에 `.on()`을 걸면 거부되어 그대로 끊긴다.
  `wsSetItem`도 `_authState`가 `member`(또는 설정 전 `open`)일 때만 Firebase에 쓴다.
- 사용 중 삭제되면 `FB_PATH`에 해당하는 localStorage 팀 자료를 지우고 새로고침한다.
- 로컬(localhost)은 게이트 없이 열리고, `?gate=1`로 확인할 수 있다(로그인 화면의 `로컬 개발: 로그인 없이 계속`).
- **자동화(Playwright)도 로그인해야 한다**(2026-09-29): 승인제가 켜지면 로그인 안 한 브라우저는 `wsSetItem`이 팀 공유에 쓰지 않아
  자동화 결과(미리보기 카드 `hs-saip.mjs` 등)가 **조용히 반영 안 된다**.
  `C:\영업2팀\automation\jarvis-login.mjs`로 승인된 이메일로 한 번 로그인해 두면 `jarvis-state.json`(Firebase 로그인이 IndexedDB라 `indexedDB:true`로 저장)을
  `jarvis-auth.mjs`의 `jarvisCtx`가 새 브라우저마다 불러오고, `jarvisReady`가 `_authState`가 `member`/`open`이 아니면 "자비스 로그인이 필요합니다"로 멈춘다.
  파일이 없으면 예전처럼 로그인 없이 연다(승인제 켜기 전에는 그대로 돈다). **③ 첫 관리자 등록 직후 바로 `node jarvis-login.mjs`** — 다음 8:30 전에.
- 2026-09-29 진행: ① 이메일/비밀번호 + 이메일 링크 켬, ② 승인된 도메인 `ny7742-hub.github.io` 추가 완료(`getProjectConfig`로 확인). ③부터 남음.
- **도입 순서**(콘솔 작업이라 사람이 해야 함): ① Authentication → 로그인 방법 → **이메일/비밀번호** 추가 → **이메일 링크(비밀번호가 없는 로그인)** 켜기
  ② 승인된 도메인에 `ny7742-hub.github.io` ③ 배포 사이트에서 `🔐 회원 승인제 시작` → 메일 링크로 로그인 → `👑 첫 관리자로 등록` ④ 팀원 승인 요청·승인
  ⑤ **`database.rules.json` 붙여넣고 게시** ⑥ `quickCreds`에 있던 사이트 비밀번호 교체(그동안 공개 상태였음).
- **홈앤 대금만 보는 사람**(2026-12-14 영업2팀 "정초윤 데이터도 홈앤 대금만 읽게"): `access/limited/{uid} = "hnspay"`(관리자만 쓰기, 본인은 읽기) — 규칙에서 `ws/`·`cowork/`는 members **이면서 limited가 아닌** 사람만, `ws/hnsPay`는 limited 사람 읽기, `ws/hnsPayReq`(🔄 최신)는 읽기·쓰기. 앱은 `_authCheck`에서 이 값을 먼저 읽고 리스너를 붙인다(`_authLimited`, 값이 바뀌면 새로고침). 관리 화면 👥 사용자 관리의 「홈앤 대금만 / 전체 허용」 단추. **순서: ① 규칙 게시(콘솔) → ② 앱 배포 → ③ 단추** — 규칙 게시 전에는 `access/limited` 쓰기가 거부된다(git push로는 규칙이 안 바뀜). **자동화 계정(`jarvis-rest.mjs`·`jarvis-login.mjs`가 쓰는 팀원 토큰)에는 절대 걸지 말 것.**
- **💴 엔화·📈 주식만 보는 사람**(2026-12-15 "김유빈은 엔화, 주식만 보이게"): `FXK_ONLY_USERS=["김유빈"]`(index.html, 회원 승인 때 적은 이름 `_authMe.name`, 띄어쓰기 무시) → `body.fxk-only` — 탭 줄은 엔화·주식 두 개만(본인 계정 전용 `_meTabs` 숨김을 이긴다), 바로가기·상품검색 숨김, `switchTab`은 그 둘 말고는 주식으로(🛒 쿠팡은 그대로 막힘). `_hnsOnlyApply` 끝에서 적용. 이름만으로는 화면만 막힌다. **데이터도 막기**(같은 날 "데이터도 막아주세요"): 👥 사용자 관리의 「엔화·주식만」 단추 → `access/limited/{uid} = "fxk"` — 규칙의 `ws/`·`cowork/`는 limited가 아닌 사람만이라 팀 자료가 막히고(홈앤 대금 `ws/hnsPay`는 값이 'hnspay'일 때만), 앱은 `fbListen`에서 아무 팀 자료도 받지 않고 이 브라우저에 받아 둔 팀 자료를 지운다. 규칙은 `access/limited`의 `.validate`에 `'fxk'`를 더했다 — **콘솔에 다시 게시해야 단추가 먹는다**(게시 전엔 쓰기 거부). 엔화는 GitHub 시세 + 브라우저 장부라 Firebase가 필요 없다. 주식 넣고 뺀 목록은 주인 아닌 사람은 자기 것 `private/{uid}/kstockAdd`·`kstockHide`(주인 목록과 따로, limited여도 쓸 수 있음).
  - **처음 화면 깜박임 막기**(같은 날 "초기화시 전체가 보이다가 엔화, 주식이 보입니다"): 한 번 그런 사람으로 확인된 브라우저는 localStorage `fxkOnly`="1"을 기억 → `<body>` 바로 뒤 스크립트가 로그인 확인 전부터 `fxk-only`를 붙이고, CSS가 엔화·주식 말고 모든 `[id^="page-"]`를 숨긴다. `_fxkOnly`도 `_authMe`가 없을 땐 이 기억을 따른다. 다른 사람으로 확인되면 지운다. 그 브라우저의 맨 처음 한 번은 로그인 확인 전까지 보일 수 있다.
- **📏 탭 여는 횟수**(2026-12-24 영업2팀 "횟수 세기", `_tabUse` — index.html `switchTab` 바로 위): 안 쓰는 메뉴를 가리려고 **2027-01-07까지만** 센다(`TAB_USE_END`, 그 뒤엔 저절로 멈춤). `ws/tabUse/{날짜}/{탭}` = 횟수뿐이고 **누가 열었는지는 남기지 않는다.** 사람이 눌러 다른 탭으로 옮겼을 때만 +1(같은 탭을 또 누르면 안 셈).
  세지 않는 것: 처음 화면(⚡ AUTO)이 저절로 열리는 것 — 그래서 AUTO는 실제보다 적게 나온다 · 코드가 여는 것 · 자동화 브라우저 · 개인용 탭(엔화·주식·쿠팡) · 홈앤 대금만/엔화·주식만 보는 사람. 새로고침하지 않은 자비스는 옛 화면이라 세지 않는다. 화면에는 결과를 보여 주지 않으니 `ws/tabUse`를 읽어 정리한다. 월말에만 쓰는 메뉴는 2주 횟수만으로 빼지 말 것. 정리가 끝나면 `_tabUse`와 `ws/tabUse`를 지운다.
