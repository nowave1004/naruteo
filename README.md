# 나·루터 (NA+ROUTER)

내 길과 사람을 잇는 고요한 공간 — 양산 라이더 커뮤니티 웹 1차 기초공사.

- 라이브: https://narouter.kr/ (GitHub Pages, `CNAME` = `narouter.kr` · 기본 주소 https://nowave1004.github.io/naruteo/ 는 리다이렉트)
- 구성: 모바일 우선(Mobile-First) + PC 반응형 (max-width 960px, 홈 피드 모바일 2열 / PC 4열)

## 화면

| 탭 | 내용 |
|---|---|
| 🏠 홈 | 로고 + 실시간 검색 + 브랜드 히어로 배너(안쪽 우측 상단 **5개 퀵메뉴**, 모바일은 문구 아래 오른쪽) + 헤더 우측 상단 **바로가기 아이콘** + **동네 산책 1호(양산 덕계)·2호(양산 서창 토끼)·3호(양산 덕계 맥날 2층) 요약 카드**(누르면 상세 읽기 뷰) + 큰 카드 4장(상세 모달) |
| 💬 동네이야기 | 상단 뗏목 미니 배너(3개 탭 공통) + 카테고리 칩 + ✏️ 글쓰기 + 🔥 뜨는 이야기 10개(글 상세·댓글·👍 공감) |
| 🍲 맛집지도 | 같은 미니 배너(뗏목이 강 한가운데) + 지역 필터(전체/덕계·평산/물금·증산) + 픽업 동선·주차·추천 메뉴 카드 |
| 🧭 준비가이드 | 같은 미니 배너(뗏목이 부두 앞 정박) + 배민커넥트·쿠팡이츠 7단계 카드 + 시뮬레이터 체험 버튼 + 근거 링크 |

## 이동 방식 (2026-12-16 추가)

- **1:1 물림 스와이프**: 4개 탭은 `.views` 한 줄 트랙에 나란히 있고, 좌우로 밀면 인접 탭이 손가락을 그대로 따라 밀려 들어옵니다(Naver 모바일 방식). 임계값(폭의 26% 또는 빠른 플릭)을 넘으면 탭이 바뀌고, 못 넘으면 제자리로 돌아옵니다. 세로 스크롤·모달 열림·입력칸 위에서는 가로 스와이프를 가로채지 않습니다.
- **뒤로가기**: 탭 이동·카드/글/맛집 상세·글쓰기·**상세 읽기 뷰**마다 `history.pushState`를 쌓고, 뒤로가기(`popstate`)는 **바로 직전 단계**로 돌아갑니다(홈에서 1호 글을 열었으면 홈, 동네이야기에서 글을 열었으면 동네이야기, 탭을 넘겼으면 직전 탭). 모달을 ✕·닫기·Esc·배경으로 닫아도 히스토리가 한 칸 줄어듭니다.
- **상단 로고 = 홈 대문**: 어느 탭·모달·상세 글에 있든 상단 `나·루터` 로고를 누르면 홈 1페이지 맨 위로 갑니다(`data-act="home-top"`). 모달이 열려 있어도 로고가 눌리도록 `body.modal-open`에서 헤더 `z-index`를 65로 올립니다.
- **시뮬레이터는 같은 탭**: `rider-debut-quest` 링크에 `target="_blank"`를 쓰지 않습니다. 시뮬레이터에서 뒤로가기를 누르면 바로 `나·루터`로 돌아옵니다.

## 뗏목 미니 배너 — 배경 고정 · 뗏목만 이동 (2026-12-16 추가)

- 동네이야기 · 맛집지도 · 준비가이드 세 탭 위에 **같은 배너 1개**가 트랙(`.views`) 밖 `main.stage`에 얹혀 있습니다(`#raftBanner`). 각 탭에는 같은 높이의 자리(`.banner-slot`)만 있고, 세 탭의 `.page-head` 높이는 `app.js`의 `syncBanner()`가 같게 맞춥니다.
- 그래서 스와이프로 트랙이 밀려도 **산·강·부두 배경은 1px도 움직이지 않고**, 배너 안의 **뗏목+사공 그룹(`.raft-group`)만** `translateX`로 부두 쪽으로 미끄러집니다(0.5s, `cubic-bezier(.22,1,.36,1)`). 스와이프 중에는 손가락을 1:1로 따라가고, 탭을 누르면 스윽 미끄러져 안착합니다.
- 뗏목 좌표(`app.js`의 `RAFT_STOPS`, SVG 사용자 단위): 홈·동네이야기 `0` → 맛집지도 `140` → 준비가이드 `250`. 배너 창에 보이는 구간이 x 450~1200(부두 902~1055)이라, `250`이 **뗏목 앞머리가 부두 왼쪽 기둥에 닿는** 자리입니다(부두와 겹치지 않음).
- 홈 ↔ 동네이야기 사이(연속 위치 `c < 1`)에서는 배너가 트랙 밖에 있어도 `(1-c)×트랙폭`만큼 `translate3d`로 오른쪽에서 함께 들어오고 빠집니다. 홈(`c = 0`)에서는 `opacity: 0`·`aria-hidden="true"`로 완전히 숨고, 동네이야기(1) 이상에서는 `translate3d(0,0,0)`에 딱 고정됩니다. 손가락 드래그 중에는 `.is-dragging`으로 배너 transition을 끄고, 탭 클릭·스와이프 안착 시에는 트랙과 같은 `.36s cubic-bezier(.22,1,.36,1)` 곡선으로 슬롯과 나란히 움직입니다.
- 배너 그림 원본은 `assets/board-banner.svg`이고, `index.html`에는 `tools/build-raft-banner.py`로 인라인 삽입했습니다(그룹에 `.raft-group` 클래스를 붙이는 변환). 원본 SVG를 고치면 이 스크립트를 다시 돌리세요.
- 배너는 창 역할만 합니다: 모바일은 기존 시안과 같은 160% 우측·하단 고정, 600px 이상은 폭 100% 가운데.

## 1호 동네 산책 — 링크형 대문 + 상세 읽기 뷰 (2026-12-17 갱신)

- **대문은 요약 카드만**: 홈(`#view-home`)의 히어로 배너 아래·`오늘의 나루터` 피드 위에 **『1호 동네 산책』** 섹션(`.walk`)이 있고, 그 안에는 썸네일 + 태그 + 제목(2줄) + `전문 읽기 →`만 있는 가로형 **요약 카드**(`#walkCard`) 하나만 둡니다. 전문은 대문에서 접혀 있어 대문 길이가 짧고 카드 여러 개가 한눈에 들어옵니다(390×844에서 홈 전체 높이 약 1,290px).
- **상세 읽기 뷰(`#reader`)**: 카드나 검색 결과(`산책` 등)를 누르면 대문 위에 **전체 화면 별도 뷰**가 열립니다. 상단 바(← 직전으로 · `나·루터` 로고 · `1호 동네 산책`) 아래에 전문이 들어 있습니다 — 사진 13장 + 본문 중간 낙엽 영상 1개 + 엔딩 + 다음 편 예고 박스(`.walk-next`).
- **히스토리**: 열릴 때 반드시 `history.pushState({naruteo:true, t:탭, v:{kind:'walk'}, y:스크롤})`로 한 칸 쌓습니다. 폰 뒤로가기(`popstate`)·리더의 `←`는 `history.back()`과 같은 한 칸이라 **직전 단계**(열었던 탭/스크롤 위치)로 정확히 돌아옵니다. 앞으로가기(`forward`)로 다시 열 수도 있습니다.
- **로고**: 리더 상단의 `나·루터` 로고를 누르면 어디에 있든 홈 대문 맨 위로 갑니다(`data-act="home-top"` → `goHomeTop()`). 이때 상세·모달 히스토리는 `replaceState`로 한 칸에 합쳐 뒤로가기가 엉뚱한 곳으로 가지 않습니다.
- `↑ 글 처음으로` 버튼은 창이 아니라 리더 안 스크롤 상자(`#readerScroll`)를 맨 위로 올립니다. 리더 안에서 옆으로 밀어도 탭 스와이프는 일어나지 않습니다(리더는 `.views` 트랙 밖).
- **영상**: `<video controls playsinline preload="metadata" poster="...">` — `assets/posts/deokgye-walk-1/leaf-walk.mp4` (720×1280, H.264 crf 26, faststart, 원본 낙엽 소리 AAC). 영상 위 가로 드래그는 스와이프로 가로채지 않습니다(`app.js` `onPointerDown`).
- **사진**: `assets/posts/deokgye-walk-1/` — 모바일 웹용 가로 900px·JPEG q85. 원본(`attachments/2026-12-17/`)은 그대로 두었고, 행인 얼굴·차량 번호판·상가 전화번호·메가커피 로고/컵 슬리브(브랜드·인물)·KOLPING 간판 등을 가우시안 블러 처리했습니다(`coffee-blur.jpg`, `overpass-blur.jpg` 등).
- 검색(`runSearch`)에서도 `D.walk` 문구(`산책` · `육교` · `은행잎` 등)로 이 글을 찾아 누르면 상세 읽기 뷰가 열립니다.

## 폰트·가독성 기준 (2026-12-17 추가)

- **기본 서체 = Pretendard** (상업적 무료 · SIL OFL). `index.html` `<head>`에서 Pretendard Variable dynamic subset을 jsDelivr CDN으로 실제 로드합니다 — `https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css` (필요한 글자 조각만 내려받는 unicode-range 분할 방식). `styles.css` `body`의 `font-family`는 `"Pretendard Variable", Pretendard, …`.
- **게시글 본문(`.walk-article p`)**: 모바일 16px · 행간 1.82 · 자간 -0.015em · 문단 아래 1.2em / 600px 이상 17px · 행간 1.85. 카드 좌우 10px + 안쪽 좌우 18px(PC 최대 폭 680px·안쪽 36px).
- **제목**: `.walk-title` 24px(PC 29px) · 행간 1.32 · 자간 -0.045em, 모바일에서는 `<br>`을 숨기고 `text-wrap:balance`로 두 줄 균형. 인용 `.walk-quote` 17px · 엔딩 `.walk-ending` 16.5px(행간 1.85, 엔딩 문장은 원문 그대로).
- **사진·영상 리듬**: 그림 아래 24px(영상 26px), 짝사진 간격 8px, 영상 최대 폭 320px(PC 340px), 캡션 12px `text-wrap:balance`.
- **1호 글 본문**: 한 문단 3~4줄을 넘기지 않도록 호흡을 끊어 17문단으로 정리(띄어쓰기·표현 다듬음, 사용자가 직접 쓴 엔딩 문장과 `origin:'nr_core'`·뒤로가기/로고 이동은 그대로).
- 게시글 상세 모달 `.modal-body p` 14.2px·행간 1.8, 글쓰기 `.field textarea` 15px·행간 1.75도 같은 기준입니다.

## 숨은 표식 `origin: 'nr_core'` — 우리 글 구분 (2026-12-17 추가)

- `data.js`의 **우리 콘텐츠 전부** — 1호 동네 산책(`D.walk`), 오늘의 나루터 카드(`D.cards` 4장), 시드 글(`D.posts` 10개), 맛집지도 초안(`D.food` 6곳), 준비가이드(`D.guide` 7단계) — 의 데이터 객체마다 내부 식별 필드 **`origin: 'nr_core'`** 가 들어 있습니다.
- 화면(UI)에는 **절대 출력하지 않습니다**. `renderBoard / cardHtml / postHtml / foodHtml / renderGuide` 는 필요한 필드만 골라 그리므로 `origin` 이 DOM·문구에 새지 않습니다(검증: 라이브 화면 `document.body.innerText` 에 `nr_core` 없음).
- 향후 유저가 쓴 글(localStorage·Supabase)에는 이 필드가 없습니다. 구분은 `NARUTEO.isCore(item)` 또는 `item.origin === NARUTEO.CORE_ORIGIN` 으로 합니다. 관리자·운영 도구에서만 읽습니다.

## 파일

```
index.html      화면 구조 (헤더 · .views 탭 트랙 · 4개 뷰 · 홈 1호 동네 산책 요약 카드 · 하단 탭바 · 상세 읽기 뷰 #reader · 공용 모달)
styles.css      디자인 시스템 (웜 스톤 #F7F6F2 / 딥 네이비 #1F2A44 / 테라 코랄 #D94E41)
app.js          탭 트랙·1:1 스와이프·뒤로가기(pushState/popstate)·상세 읽기 뷰·로고 홈 복귀·검색·모달·공감·댓글·글쓰기 (localStorage)
data.js         카드·시드 글 10개·맛집 6곳·가이드 7단계·출처 링크 + 숨은 표식 origin:'nr_core'
assets/
  icon.svg        앱 아이콘 — 딥 네이비 굵은 안쪽 테두리 + 웜 스톤 여백 속 사공/나룻배
  hero.svg        홈 브랜드 배너 — 전통 나룻배 + 삿갓 쓴 사공 + 슬림 부두
  board-banner.svg 뗏목 미니 배너 원본 — index.html에 인라인으로 박혀 있음(배경 고정·뗏목만 이동)
  card-*.jpg      rider-repo 사진 재사용 (준비 / 맛집 / 장비 / 시뮬레이터)
  posts/deokgye-walk-1/  1호 동네 산책 사진 13장(900px) · leaf-walk.mp4 · leaf-poster.jpg
  posts/seochang-rabbit-2/  2호 동네 산책 사진 3장
  posts/deokgye-mcd-3/  3호 동네 쉼표 사진 5장(1080×1440) · window-flow.mp4(10초) · window-poster.jpg
```

```
tools/build-raft-banner.py  board-banner.svg → index.html 인라인 배너(뗏목 그룹 분리)·탭별 자리 삽입
tools/build-deokgye-mcd-3.py  3호 사진 다듬기(사진 심도 블러 · 페더 블러) → assets/posts/deokgye-mcd-3
tools/preview-local*.py  로컬 file:// 미리보기(390/768/1280) · 헤더 아이콘·모달·카드·리더 확인
```

## 저장 구조 (localStorage → Supabase 교체 지점)

| 키 | 내용 |
|---|---|
| `naruteo.posts.v1` | 내가 쓴 글 배열 (id `u{timestamp}`, cat, title, body[], author, time, likes, comments[]) |
| `naruteo.comments.v1` | `{ postId: [{author, text, time}] }` |
| `naruteo.likes.v1` | `{ postId: true }` |
| `naruteo.nick.v1` | 마지막에 쓴 닉네임 |
| `naruteo.react.v1` | 5호 글 반응 버튼 선택값 `{ v:1, mine:{ 'walk5:thumbs':1, … } }` (테스트 · 기기 안에만 저장) |

`app.js` 의 `store` 객체와 `allPosts() / commentsOf() / likeCount()` 만 바꾸면 화면 코드는 그대로 서버 게시판으로 옮길 수 있습니다.

## 독자 반응 버튼 (2026-12-18 테스트 버전 · 5호 글 전용)

- 파일: `assets/walk-reactions.css` · `assets/walk-reactions.js` (index.html · walk/5/index.html 에서 `?v=20261218-2` 로 불러옴)
- **5호(`#walkArticle5`, `data-article="walk5"`) 안에서만** 만들어진다. 대문에서는 5호를 펼칠 때까지 DOM도 만들지 않고(MutationObserver), 1~4호에는 아예 붙지 않는다.
- 버튼 4종: **따봉!(thumbs) · 빵 터졌어요(laugh) · 가볼래요(visit) · 다음 편 기대(next)** — OS 이모지가 아니라 직접 그린 입체 SVG.
- **상단 요약 배지(`.nr-react-summary`)** — 본문 위 `🔗 이 글 공유하기` 바로 옆, 1개 이상 눌린 반응만 미니 SVG 아이콘 + 숫자 알약으로 나란히. 0개면 통째로 숨기고, 하단 버튼을 누르거나 취소하면 새로고침 없이 즉시 숫자가 바뀌며 그 칩이 살짝 튄다. 미니 아이콘은 15px에서 뭉개지지 않도록 그라데이션 없는 단색 실루엣으로 따로 그렸다(defs id 충돌 없음). 칩은 누를 수 없고 배지 전체가 하나의 버튼이며(탭하면 하단 반응 영역으로 부드럽게 이동, 공유 버튼 클릭과 겹치지 않게 stopPropagation), 스크린리더에는 "이 글 반응 요약 — 따봉! 1개, … 누르면 반응 버튼으로 이동" 으로 읽힌다.
- 누르면 그 아이콘이 `perspective` + `translate3d`/`scale`/`rotate3d` 키프레임으로 화면 앞으로 튀어나왔다가(총 0.66초) 글로우 링·파티클과 함께 제자리에 착 안착한다. `prefers-reduced-motion` 이면 애니메이션 없이 상태만 바뀐다.
- **집계 저장은 아직 기기 안(localStorage)뿐** — 서버 집계는 Supabase 테이블이 필요하다. 붙일 때는 `walk-reactions.js` 의 `BASE`(서버 집계값) · `readState/writeState` 만 바꾸면 화면 코드는 그대로 쓴다. 화면에도 "테스트 버전 · 지금은 이 기기에만 기록돼요"라고 적어 두었다.
- 검증: `python3 tools/verify-react-walk5.py local` (또는 `live`) — 390px 모바일에서 버튼 4개·3D 팝업·카운트·토글·1~4호 미노출·#walk5 딥링크를 확인하고 `downloads/naruteo-react-*/` 에 스크린샷을 남긴다.
- 상단 요약 배지 검증: `python3 tools/verify-summary-walk5.py local` (또는 `live`) — 390px·360px에서 0개 숨김 · 즉시 반영 · 새로고침 유지 · 배지 탭 이동 · 1~4호 미노출 · 가로 넘침 0 을 확인하고 `downloads/naruteo-summary-*/` 에 상단 스크린샷을 남긴다.

## 홈 배사공 해돋이 인트로 (2026-12-19 추가 · 2026-12-20 매 방문 재생)

- **홈(`/`) 매 방문 재생** 2.3초 SVG 인트로(2026-12-20 이정석 님 지시 — 예전에는 첫 방문 1회만) — 영상 파일 없이 대문(`hero.svg`)의 하늘·산 3겹·강·부두·배사공을 코드로 움직이고 `나루TR` 로고(`assets/narutr-watermark-navy.png`)가 산 능선 뒤에서 해처럼 솟아오른다. 완료 시 오버레이가 `scale(1)`→`scale(0.84)`로 쑤욱 줄어드는 `쑤욱 열림(줌아웃)` 퇴장(`opacity` 0.34s · `transform` 0.38s, `transform-origin: center 52%`) 뒤 `display:none`으로 정리된다. transform은 오버레이에만 적용하고 종료 시 완전히 지워 sticky 헤더·fixed 하단 탭바에 남지 않는다. 서사 문구는 없다(추후 논의).
- 파일: `assets/intro.css` · `assets/intro.js` (`?v=20261220-1`) — `index.html`(홈)에만 있고 `/walk/1~5/` 정적 페이지에는 없다. 오버레이 마크업은 `tools/build-intro.py`가 `index.html`의 `INTRO:HEAD`·`INTRO:OVERLAY` 표식 사이에 멱등하게 주입한다.
- **매 방문 재생**: 예전 `localStorage` 키 `narouter_intro_seen_v1`(1회만 보기)은 2026-12-20 제거 — 다시 방문해도 홈이면 매번 재생된다.
- **모션 줄이기**: `prefers-reduced-motion: reduce`이면 `<head>`의 초소형 인라인 스크립트가 첫 페인트 전에 `html.skip-intro`를 붙여 오버레이를 `display:none`으로 유지한다.
- **잠금 게이트와의 순서**: 잠금 중에는 `GATE:HEAD`가 `html.skip-intro`를 붙여 인트로를 막는다(게이트 뒤에서 낭비 재생 없음). 게이트를 풀면 `gate.js`가 `skip-intro`를 떼고 `intro.js`를 다시 실행해 해돋이를 바로 보여 준다. 이미 통과한 방문(토큰 저장)이면 페이지가 바로 이 인트로부터 시작한다.
- **반응형 잘림 0%**: 세로는 `600×1000` 구도, 가로(aspect ≥ 1)는 `hero.svg` 원본 `1200×430` 구도로 전환하고 `intro.js`가 화면 비율에 맞춰 `viewBox`를 늘린다(390×844 · 360×640 · 768×1024 세로 / 1440×900 · 844×390 · 1920×1080 가로 검증).
- **종료**: `스킵` 버튼(44px+ · 우측 하단 safe-area 안쪽) · `ESC` · 오버레이 클릭 시 즉시 종료. 자연 종료(2300ms)는 쑤욱 열림(줌아웃) 전환 뒤 닫힌다. 재생 중 `html.intro-lock`으로 스크롤을 잠그고 종료 시 해제.
- 검증: `python3 tools/verify-intro-local.py`(로컬 8899 서버) · `python3 tools/verify-intro-live.py`(라이브, `downloads/narouter-intro-live-2026-12-19.png` 저장)

## 🔒 임시 오픈 준비 PIN 잠금 게이트 (2026-12-20 추가)

- 오픈 베타 전까지 **`https://narouter.kr/` 대문·게시글(`/` · `/walk/1~5/`) 전체**를 PIN 게이트 뒤로 숨긴다. `one-cut` 등 다른 프로젝트는 건드리지 않는다.
- 파일: `assets/gate.css` (`?v=20261220-1`) · `assets/gate.js` (`?v=20261220-2`) — 외부 의존성 0. 색은 미드나이트 네이비 `#0E1525` · 아이보리 `#F7F5F0` · Pickle Yellow `#FFE042` 포인트.
- 각 페이지 `<head>`의 `GATE:HEAD` 블록이 ① 인라인 스타일·스크립트로 첫 페인트 전에 `html.gate-locked`(+ `skip-intro`)를 붙여 본문을 숨기고(0ms FOUC) ② `/assets/gate.css` · `/assets/gate.js`를 불러온다.
- **비밀번호(평문 PIN)는 어디에도 저장하지 않는다** — 미리 계산한 SHA-256 해시(16진 64자)만 `gate.js`·`GATE:HEAD`에 있고, 입력값은 `crypto.subtle.digest('SHA-256')`으로 해시해 대조한다. `crypto.subtle`이 없는 브라우저는 안내 문구를 보여 준다(크래시 없음).
- **해시 교체(2026-12-20)**: PIN 변경 시 `assets/gate.js`의 `GATE_HASH`, `index.html`·`walk/1~5/index.html`의 `GATE:HEAD`, `tools/build-static-walks.py`·`tools/verify-gate-live.py`의 해시를 함께 바꾸고 `gate.js?v=`를 올린다. 이미 통과한 기기의 `localStorage 'narouter:gate'`에는 옛 해시가 남으므로 새 해시와 달라 다시 잠긴다.
- **동작**: 잠금 → `비공개 테스트 중입니다` / `입장 번호를 입력해 주세요` · 숫자 키패드(`inputmode=numeric`) · Enter 제출 · 보기/숨기기 · `입장하기`(Pickle Yellow) · 틀리면 흔들림 + `입장 번호가 맞지 않습니다` · 맞으면 `localStorage 'narouter:gate' = 해시` 저장 후 부드럽게 사라지며 페이지 공개(홈이면 해돋이 인트로 바로 재생).
- **해제(오픈 베타 때)**: 각 페이지의 `<!-- GATE:HEAD -->…<!-- /GATE:HEAD -->` 블록과 `assets/gate.css` · `assets/gate.js`를 지우면 원상복귀. 직전 복원점은 태그 **`safe-20261220-gate`** (`9879c1a`).
- 검증: `python3 tools/verify-gate-live.py` (라이브 390×844, `downloads/narouter-gate-locked.png` 저장)

## 배포

- 주소: https://narouter.kr/ (GitHub Pages · `CNAME` 파일 `narouter.kr` — 배포 시 `CNAME`을 절대 지우지 않습니다)
- 이 저장소의 Pages 소스는 **`gh-pages` 브랜치 /** 입니다. Pickle의 GitHub 연결(App)은 저장소 생성·Pages 설정 변경 권한이 없어, `gh-pages` 브랜치를 만들어 Pages를 켰습니다. `main`과 내용이 같습니다.
- 수정할 때는 `main`과 `gh-pages` 두 브랜치에 함께 push 합니다:
  `git push origin main && git push origin main:gh-pages`
- 나중에 GitHub 설정(**Settings → Pages → Source: Deploy from a branch → `main` / (root)**)을 직접 바꾸면 `main`만 push해도 배포됩니다.

## 콘텐츠 기준

- 준비 순서·보험·교육·추천인 코드 내용은 `research/rider-prep-sequence.md` (2026-12-15 조사, 2026-12 기준) 를 따랐습니다.
- **맛집지도 6곳은 운영자 초안(샘플)** 이며 실제 매장명은 라이더 제보로 채웁니다. 화면에 그렇게 표시했습니다.
- 수입·장비 가격은 공식 통계가 아니라 경험담·추정임을 본문에 밝혔습니다.
- 추천인 코드를 공개·홍보할 때는 경제적 이해관계 표시 한 줄이 필요합니다 (가이드 3단계 팁에 반영).

## 바로가기 (2026-12-17 추가 · 같은 날 헤더 아이콘으로 이동)

- **헤더 우측 상단 아이콘 버튼**(`📍 양산` 칩 옆, 홈 화면 추가 글리프 · `aria-label="바로가기"`) → 앱 설치 경고창 없이 바탕화면 바로가기만 만드는 방법 안내(안드로이드 크롬 · 삼성 인터넷 · 아이폰 Safari · **PC 크롬·엣지 `⋮ → 전송, 저장 및 공유 → 바로가기 만들기` 또는 `Ctrl+D`**) + `주소 복사 (https://narouter.kr/)`.
- 대문 포스터·뗏목 배너에 있던 `+ 바로가기` 버튼은 헤더로 일원화하며 없앴습니다(모든 탭·상세 뷰에서 같은 자리).
- `manifest.json`의 `"display": "browser"` 유지 — 설치형 앱이 아니라서 Play Protect "앱 검사 권장" 경고창이 뜨지 않습니다.

## 2호 동네 산책 (2026-12-17 추가)

- `assets/posts/seochang-rabbit-2/` — 원경·중경은 상가 띠 아웃포커스 + 부분 페더 블러(전화번호·간판·인물 식별 불가), 클로즈업은 사용자 확정본 그대로.
- 생성 스크립트: `tools/blur-rabbit.py` · 라이브 검증: `tools/verify-live-390.py`(390×844), `tools/verify-live-edge.py`(로고 복귀·뒤로가기·검색).

## 3호 동네 쉼표 · 레이아웃 수정 (2026-12-17 추가)

- **레이아웃**: 검색창 아래에 있던 5개 퀵 아이콘 줄을 없애고 히어로 포스터 안쪽으로 옮겼습니다 — PC(960px+)는 포스터 우측 상단 하늘 자리에 한 줄, 태블릿(600~959)은 문구 아래 오른쪽, 모바일은 대문 문구 아래 한 줄(문구와 겹치지 않는 흐름 배치). 남은 검색창↔포스터 여백도 당겨 12px로 정리했습니다.
- **3호 글**: `assets/posts/deokgye-mcd-3/` — 빈 2층 · 창가 자리 · 버거 클로즈업 · 감튀×딸기쉐이크 찍먹 · 창밖 여유(사진 5장, 1080×1440) + `window-flow.mp4`(원본 60.9초에서 7~17초 구간 10초만 · 720×1280 · 2.6MB · `+faststart` · 소리 없음) + `window-poster.jpg`.
- **개인정보 가림**: 창가 사진의 맞은편 '보일러·온수' 간판 전화번호는 부분 페더블러, 창밖 여유 사진은 창밖 전체를 사진 심도처럼 그라데이션 블러(차량 번호판·상가 배너 번호 식별 불가, 경계선 없음).
- 생성 스크립트: `tools/build-deokgye-mcd-3.py` · 미리보기: `tools/preview-local.py`, `preview-local2.py`, `preview-local3.py`.
- **PC 카드 배치**: 동네 산책 카드가 3장이 되며 오른쪽에 빈 칸이 남지 않게 3번째 카드가 한 줄을 다 쓰고 `전문 읽기`가 오른쪽 끝에 붙습니다.

## 4호 다른 동네 나들이(경북 포항) · 공유하기 · 이어 보기 (2026-12-17 추가)

- **4호 글**: `assets/posts/pohang-fireworks-4/` — 원경 다리·난간(1080×1440) · 하트·에메랄드 불꽃 · 금빛 피날레 · 사람들 뒷모습(사진 4장) + `fireworks-11s.mp4`(720×1280 · 11초 · 2.9MB · H.264 crf 26 · `+faststart` · **현장 원음 AAC 96k 유지**) + `fireworks-poster.jpg`(2초 지점). 생성 스크립트: `tools/build-pohang-4.py`.
- **개인정보 가림**: 야간 관중은 대부분 뒷모습·실루엣이라 그대로 두고, 얼굴이 읽히는 두 곳만 원본에서 좁게 깃털 블러 — 마스크 쓴 옆얼굴(2번째 사진) · 모피 후드 쓴 사람의 귀·볼(4번째 사진). 표시 크기에서는 티가 나지 않습니다.
- **PC 카드 2×2**: 동네 산책 글이 1·2·3·4호 짝수 4개가 되어 3호 풀폭 예외 규칙을 없앴습니다. 1280×800에서 2행 2열(452×143 카드)로 정렬됩니다.
- **🔗 이 글 공유하기**: 리더 본문 상단(메타 아래)과 하단(엔딩 박스 아래) 두 곳. 누르면 `https://narouter.kr/#walk1`~`#walk4`를 클립보드에 복사하고 토스트 `글 주소를 복사했어요! 카톡이나 카페에 바로 붙여넣으세요.`를 띄웁니다. PC·모바일 모두 클립보드 복사 + 토스트로 통일했습니다(모바일 공유 시트는 브라우저별 편차가 커 쓰지 않음).
- **딥링크 라우팅**: `#walk1`~`#walk4`로 들어오면 그 글이 바로 열립니다(초기 `history.replaceState`로 v state 부여 → 뒤로가기 한 번에 닫힘). 글을 열면 주소창 해시도 그 글 주소로 바뀌고, 닫으면 지워집니다. 페이지가 열린 채 해시만 바뀌는 경우도 `hashchange`에서 같은 글로 이동합니다.
- **다른 이야기 이어 보기**: 네 글 모두 공유 버튼 아래에 다른 3개 호 카드(썸네일·호수·제목)를 붙였고, 누르면 그 글로 이동하며 스크롤은 맨 위로 갑니다. 순서는 자기 다음 호부터(1호→2·3·4호, 3호→4·1·2호).
- **정리**: 1호 엔딩의 `다음 편 예고` 박스는 문구가 실제 다음 편(2호)과 맞지 않아 없앴습니다. 2호 대문 카드 썸네일은 정체 스포를 막기 위해 클로즈업에서 **원경(`rabbit-far.jpg`)** 으로 교체(본문 3번째 클로즈업 사진은 그대로).
- **모바일 대문 1줄**: 390px에서 `내 길과 사람을 잇는 고요한 공간`이 두 줄로 갈라지지 않게 제목을 `clamp(18px, 5.2vw, 26px)`로 맞추고(390px 실측 20.28px), 포스터 상하 패딩·퀵아이콘·하단 물결 높이를 당겨 대문 높이 393→308px, `동네 산책` 시작 539→446px. PC(1280) 히어로 높이·제목 줄수는 330px·2줄 그대로입니다.
- **히어로 정체성 문구**: `나(NA)와 길·안내자(ROUTER)가 만나, 동네의 작은 이야기와 사람을 잇는 쉼표까지, 함께 건너갑니다.` (og:description 동일)
- **배포**: `CNAME`(`narouter.kr`)를 `main`·`gh-pages` 양쪽에 유지하고 `main`을 그대로 `gh-pages`로 푸시합니다. 검증: `tools/verify-issue4-local.py`(로컬 390·1280), `tools/verify-live-390.py`.

## 1~4호 독자 시점·콘셉트별 재편집 (2026-12-17 추가)

사용자 요청: "내가 아니라 타인이 읽는 글" — 일기체("제가 ~했습니다")를 걷어내고 독자(동네 주민·방문자)가 흥미와 쓸모를 느끼는 시점으로, **호마다 다른 콘셉트**로 편집. 레이아웃·CSS·색·이미지·영상·사진 배치 순서는 그대로 두고 제목·부제·본문·캡션만 손댔습니다.

| 호 | 콘셉트 | 제목 |
| --- | --- | --- |
| 1호 덕계 산책·육교 | 동네 재발견 큐레이션 (독자 질문으로 열고 '코스'로 안내) | 차로만 지나치던 덕계 육교, 올라가 본 적 있으신가요? |
| 2호 서창 토끼 | 호기심 1초 훅 · 짧고 톡톡 튀는 숏스토리 (3초 관찰기) | 까악~! 서창 길가 화단에서 움직이는 하얀 솜뭉치의 정체는? |
| 3호 덕계 맥날 2층 | 생활 꿀팁 · 혼자 시간 스팟 가이드 (시간대/자리/체류 팁) | 덕계 평일 오후 2시, 2층 통창을 통째로 빌리는 법 |
| 4호 포항 불빛축제 | 출장 현실 썰 · 반전 리뷰 (숙박비 3배 → 인정) | 출장 숙박비 15만 원 ㄷㄷ… 그래도 인정한 포항의 밤 |

- **고친 곳**: 1~4호 대문 요약 카드(제목·부제·aria-label) · 상세 읽기 본문 문단 · 3호 소제목(`walk-h3`) 2개 · `data.js`의 `walk~walk4` 제목/부제/검색 키워드 · `app.js`의 `WALK_CARDS`(이어 보기 카드 제목).
- **지킨 것**: `origin: 'nr_core'` 32곳 그대로, 사진 13/3/5/4장과 영상 1/0/1/1개 구성 그대로, 2호 '두찜' 등 가게 상호 미노출, 없는 사실 추가 없음(3호 팁은 그날 확인된 한산함·2층 통창·20분 체류에서만 뽑음).
- **캐시 꼬리표**: `data.js?v=20261217-7` · `app.js?v=20261217-7`.
- **검증**: `tools/verify-reedit-local.py` — 390×844에서 대문 카드 제목 2줄·부제 1줄, 1~4호 딥링크(`#walk1`~`#walk4`) 열림, 콘솔/페이지 에러 0, 가로 넘침 0, 깨진 이미지 0.

## 5호 진하 가출기 추가 (2026-12-17 추가)

사용자가 확정한 원문을 한 줄도 바꾸지 않고 그대로 실었습니다. 사진은 [사진1]~[사진9] 위치에 1:1로 배치했고, 레이아웃·CSS·색·1~4호 글은 손대지 않았습니다.

| 항목 | 내용 |
| --- | --- |
| 제목 | 남편이 가출을 했어요. |
| 부제·코스 | 진하해수욕장 캠핑장 → 출렁다리 → 대바위공원 |
| 호 표기 | 5호 진하 나들이 · 울산 진하 (`WALK_TAG`. `#walk5`) |
| 대문·이어보기 썸네일 | 자동텐트 야간 사진 `assets/posts/jinha-walk-5/thumb-auto-tent.jpg` (사용자 지정 원본 `1000027263`) |

- **본문 사진 9장**(`assets/posts/jinha-walk-5/`): 1 `1-sand-backsu`(모래에 쓴 '난 백수 ㅜ') · 2 `2-seaside-deck`(바다 앞 1열 캠핑 데크) · 3 `3-sapiens`(바다 앞 《사피엔스》) · 4 `4-convenience-yasik`(편의점 야식 — '편의점 털음' 문단 뒤) · 5 `5-toilet-deck`(공중화장실 옆 나무 데크) · 6 `6-suspension-bridge`(진하 출렁다리) · 7 `7-daebawi-lawn`(대바위공원 잔디·벤치) · 8 `8-stone-steps`(해안 돌계단+맨발) · 9 `9-east-sea-rocks`(맑은 바다와 바위).
- **사진 고르기**: 처음 전달받은 파일명 목록과 실제 사진 내용이 어긋나 있어(예: 1000019483은 편의점 식사, 1000019479는 《사피엔스》), 설명과 맞는 원본을 내용 기준으로 다시 골랐습니다. 타인 텐트(1000019538)는 쓰지 않았습니다.
- **개인정보**: 얼굴·번호판 없음. 자동텐트 야간 사진의 먼 지나가는 사람 뒷모습은 식별 불가 수준, 《사피엔스》 하단은 책의 도서관 바코드 스티커.
- **연결 손질**: `app.js`의 `WALK_TAG`·`WALK_IDS`·`WALK_CARDS`·검색 히트·딥링크 정규식(`#walk[1-5]`)에 5호를 넣고, `data.js`에 `walk5`(제목·부제·검색 키워드, `origin: 'nr_core'`)를 추가했습니다.
- **캐시 꼬리표**: `data.js?v=20261217-8` · `app.js?v=20261217-8`.
- **검증**: `tools/verify-walk5-local.py` — 390×844에서 대문 카드 5장, `#walk5` 딥링크·카드 클릭 열림, 본문 문단·사진 9장(깨짐 0), 공유 버튼이 `https://narouter.kr/#walk5` 복사 + 토스트, 이어보기 카드 4장, 1~4호 회귀 정상, 콘솔/페이지 에러 0, 가로 넘침 0.
