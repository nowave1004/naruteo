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

`app.js` 의 `store` 객체와 `allPosts() / commentsOf() / likeCount()` 만 바꾸면 화면 코드는 그대로 서버 게시판으로 옮길 수 있습니다.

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
