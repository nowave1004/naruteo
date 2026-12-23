# 나·루터 (NA+ROUTER) — AI 인수인계 문서

> 이 문서는 똘똘이(Pickle)를 쓸 수 없는 비상 상황에서도 다른 코딩 AI(Claude Code · Codex · Cursor 등)가 **이 파일 1장만 읽고** 구조·규칙·배포·금지구역·미결 바통을 오해 없이 이어받도록 만든 인수인계서입니다.
> **1~7장만 읽으면 바로 작업할 수 있고**, 8장 이후는 이전 README의 상세 기록을 빠짐없이 보존한 부록입니다. (최초 작성 2026-12-21 · 마지막 확인일 2026-12-22)
> ⏰ **2027-01-15 본진 오픈 때 꼭 되돌려야 할 것 → 6장 맨 위 `[본진 오픈(2027-01-15) 시 필수 원복 체크리스트]` 를 먼저 확인하세요.** (현재 본진 6쪽 `noindex, follow` · `sitemap.xml` 포트폴리오 9개만)

## 1. 한눈에 보기 (Overview)

| 항목 | 내용 |
|---|---|
| 프로젝트명 | **나·루터 (NA+ROUTER)** — "내 길과 사람을 잇는 고요한 공간" |
| 정체성 | 양산 라이더·동네 주민을 위한 **동네 아카이브·편집형 로컬 미디어**. 자유게시판·민원·중고거래 같은 범용 커뮤니티 기능은 경쟁 대상에서 배제(4장 참조) |
| 라이브 URL | https://narouter.kr/ (2026-12-22 HTTP 200 확인 · 현재 **임시 PIN 잠금 게이트 ON**) · 옛 주소 `https://nowave1004.github.io/naruteo/` 는 리다이렉트 |
| 저장소 | https://github.com/nowave1004/naruteo · 로컬 작업 폴더 `work/naruteo/` |
| 호스팅·배포 | GitHub Pages — 배포 소스는 **`gh-pages` 브랜치 루트**, `CNAME` = `narouter.kr`, HTTPS 적용 |
| 브랜치 | `main`(작업 원본) / `gh-pages`(배포, 항상 `main`과 같은 내용으로 유지). `origin/main`·`origin/gh-pages`를 항상 같은 커밋으로 함께 푸시 |
| 색인 상태(2026-12-22~) | 본진 6쪽(`index.html`·`walk/1~5/index.html`) `<head>`에 `<meta name="robots" content="noindex, follow">` — 오픈 전까지 검색 색인 제외. 공개 포트폴리오 9쪽은 `index, follow` + 자기 canonical. `robots.txt`는 `Allow: /` 그대로 |
| 현재 상태 | **오픈 베타 전 임시 오픈 준비 PIN 잠금 게이트 ON** — `/` 와 `/walk/1~5/` 6쪽 전체 잠금. 1~5호 발행 완료(1페이지 콘텐츠 중심, 4탭은 코드에만 유지). 공개 포트폴리오 `/portfolio/`는 **1~8호**(6호 공공시설 간이쉼터 · 7호 희망양산 아동급식카드 · 8호 겨울방학 틈새돌봄 7곳) · 대문 상단 소개(우리 동네 이야기) · 나루터 추천 피드(6호 `핫이슈`·7호 `히트`) · 다른 소식 더보기 · `#EFEADF` 제보·요청 박스 · 1~8호 글 하단 **황금 단추 V2 반응 바**(Supabase 실시간 집계 연동 · `?v=20261222-sb`) · 6호 현장 사진 정돈(히어로 1 + 2열 그리드) |
| 기술 스택 | 정적 HTML/CSS/JS(빌드 도구·프레임워크·서버 없음), Pretendard 웹폰트(jsDelivr CDN), 저장은 `localStorage`(게시판 서버 DB 아직 없음) |
| 마지막 커밋 | `a599ad7` (2026-12-22, 황금 단추 V2 Supabase 실시간 긍정 반응 연동 1~8호) · 그 뒤 이 README 갱신 커밋 |
| 복원점 태그 | **`safe-20261222-supabase-reactions`** (`26a74c0`, 이번 연동 직전) · `safe-20261222-golden-v2` (`589eaac`) · `safe-20261222-sitemap-noindex` (`b1f91f5`, sitemap·noindex 직전) · `safe-20261222-portfolio4` (`a4343b9`, 포트폴리오 4단계 직전) · `safe-20261222-portfolio3` (`93e1e66`) · `safe-20261221-portfolio2` (`b848fd5`) · `safe-20261221-readme` (`1d45b5f`) · `safe-20261220-gate2`(`2da153d`) · `safe-20261220-gate`(`9879c1a`) · `safe-20261219-2`(`493871f`) · `safe-20261219-1`(`d01c796`) · `safe-20261219-base`·`safe-20261218-base`(`74792c0`) |
| 브랜드 표기 | 한글 **`나·루터`**(가운데 점만 테라 코랄 `#D94E41`) · 영문 `NA+ROUTER` · 검색 고유 코드 **`나루TR`**(대문자 TR, 모든 영상·글·메타에 고정 노출) · 법인명 예정 `메가히트` |
| 마지막 확인일 | **2026-12-22** |

- 이 저장소와 별개로 「동네 한 컷(one-cut)」은 `work/dongnae-hankut/` → 원격 `nowave1004/one-cut` 저장소입니다. **이 저장소 작업과 섞지 마세요.**
- 기준 문서(저장소 밖 작업공간): `documents/나루터-CI-브랜드-가이드.md`(CI·규칙 기준서), `documents/업무일지-나루터.md`, `documents/수정-메모장.md`, `documents/아이디어-뱅크.md`, `documents/오픈-역산일정.md`.

## 2. 디렉터리 및 파일 지도 (File Map)

### 2.1 루트

| 파일 | 역할 (검증된 사실) |
|---|---|
| `index.html` | SPA 대문 겸 셸. `<head>`에 메타·OG·`canonical`·`WebSite` JSON-LD, **`GATE:HEAD` 블록**(임시 PIN 잠금), **`INTRO:HEAD` / `INTRO:OVERLAY:START~END`** 표식(홈 해돋이 인트로). 본문에 `.views` 가로 트랙과 4개 탭 뷰(홈·동네이야기·맛집지도·준비가이드), 홈 1~5호 요약 카드(`#walkCard` 계열), 전체 화면 상세 읽기 뷰(`#reader`), 하단 탭바, 공용 모달. `data.js`·`app.js`·`assets/walk-reactions.js`·`assets/intro.js`·`/assets/gate.js`를 `?v=` 캐시 꼬리표와 함께 로드 |
| `styles.css` | 디자인 시스템 — 웜 스톤 `#F7F6F2` / 딥 네이비 `#1F2A44` / 테라 코럴 `#D94E41`, 모바일 우선 + PC(max-width 960px) |
| `app.js` | 탭 트랙·1:1 스와이프·뒤로가기(`history.pushState`/`popstate`)·상세 읽기 뷰(`#reader`)·로고 홈 복귀(`home-top`)·검색(`runSearch`)·모달·공감·댓글·글쓰기(localStorage). `WALK_TAG`/`WALK_IDS`/`WALK_CARDS`, `RAFT_STOPS`, `syncBanner()` 포함 |
| `data.js` | 콘텐츠 데이터 `window.NARUTEO` — `walk`~`walk5`(1~5호 메타), `cards` 4장, `posts` 시드 글 10개, `food` 맛집 초안 6곳, `guide` 준비가이드 7단계, `sources` 출처 링크. 운영자 작성 콘텐츠 전부에 숨은 표식 `origin: 'nr_core'` |
| `manifest.json` | PWA 매니페스트. **`"display": "browser"` 유지**(설치형 앱 아님 → Play Protect 경고창 방지) |
| `CNAME` | `narouter.kr` — **절대 지우지 마세요** |
| `robots.txt` | `Allow: /` + `Sitemap: https://narouter.kr/sitemap.xml` — **2026-12-22 noindex 작업 때도 무변경(절대 수정 금지)** |
| `sitemap.xml` | **2026-12-22부터 공개 포트폴리오 9개 URL만** (`/portfolio/`·`/portfolio/1~8/` · 기존 `lastmod` 유지). 본진 `/`·`/walk/1~5/` 6개는 제외 — **2027-01-15 본진 오픈 때 복원(6장 체크리스트)** |
| `.gitignore` | `node_modules/`, `.DS_Store` |
| `README.md` | 이 AI 인수인계 문서 |

### 2.2 `assets/`

| 경로 | 역할 |
|---|---|
| `assets/icon.svg` · `icon-180.png` · `icon-192.png` · `icon-512.png` | 앱 아이콘 (딥 네이비 굵은 안쪽 테두리 + 웜 스톤 여백 속 사공/나룻배) |
| `assets/hero.svg` | 홈 브랜드 배너 — 전통 나룻배 + 삿갓 쓴 사공 + 슬림 부두, 산 능선 3겹 |
| `assets/board-banner.svg` | 뗏목 미니 배너 원본 — `tools/build-raft-banner.py`로 `index.html`에 인라인 삽입(배경 고정·뗏목만 이동) |
| `assets/card-food.jpg` · `card-gear.jpg` · `card-prep.jpg` · `card-sim.jpg` | 홈 큰 카드 4장 사진 (rider-repo 사진 재사용) |
| `assets/og-home.jpg` | 홈 OG 이미지 1200×630 (`tools/build-og-home.py`로 생성) |
| `assets/narutr-watermark-navy.png` | `나루TR` 워터마크(네이비) — 홈 해돋이 인트로 로고로도 사용 |
| `assets/gate.css` · `assets/gate.js` | **임시 오픈 준비 PIN 잠금 게이트** (외부 의존성 0). `gate.js`에는 입장 번호 평문이 아니라 SHA-256 **해시만** 저장. 해시 값 자체는 비밀 취급 — README·커밋에 절대 적지 말 것 |
| `assets/intro.css` · `assets/intro.js` | 홈 배사공 해돋이 인트로(2.3초 · 쑤욱 열림 줌아웃 퇴장). `index.html`(홈)에만 있고 `/walk/1~5/`에는 없음 |
| `assets/walk-reactions.css` · `assets/walk-reactions.js` | 5호 전용 3D 독자 반응 버튼 4종 + 상단 요약 배지. 현재 `localStorage` 기기 저장 테스트판 |
| `assets/posts/deokgye-walk-1/` | 1호 사진 13장(900px·q85) + `leaf-walk.mp4`(720×1280 · H.264 crf 26 · faststart · 원본 낙엽 소리 AAC) + `leaf-poster.jpg` |
| `assets/posts/seochang-rabbit-2/` | 2호 사진 3장 (`rabbit-far.jpg`가 대문 썸네일) + `thumb-mystery.jpg` |
| `assets/posts/deokgye-mcd-3/` | 3호 사진 5장(1080×1440) + `window-flow.mp4`(10초 · 720×1280 · 소리 없음) + `window-poster.jpg` |
| `assets/posts/pohang-fireworks-4/` | 4호 사진 4장(1080×1440) + `fireworks-11s.mp4`(11초 · 720×1280 · 현장 원음 AAC 96k) + `fireworks-poster.jpg` + `thumb-homigot.jpg` |
| `assets/posts/jinha-walk-5/` | 5호 사진 9장 + 대문 썸네일 `thumb-auto-tent.jpg` |
| `assets/posts/shelter-pyeongsan-6/` | 6호(공공시설 간이쉼터) 현장 사진 6장 — 내부 사진은 문밖 유리 너머 촬영분 |
| `assets/posts/mealcare-7/` | 7호(희망양산 아동급식카드) 표지 `cover-mealcard.svg`·`.png`(900×1200, 웜 스톤·딥 민트) · `notice-hankki.jpg`는 더 이상 `/portfolio/` 어디에서도 참조하지 않음 |
| `assets/posts/gapcare-8/` | 8호(웅상권 겨울방학 틈새돌봄 7곳) 표지 `cover-gapcare.svg`·`.png`(900×1200) |
| `portfolio/assets/golden-buttons/icons/` · `sounds/` | 황금 단추 V2 에셋 — `icons/` 512×512 투명 RGBA PNG 6개(`like`·`empathy`·`followup` 각 `-off`/`-on`), `sounds/` 자체 합성 WAV 3개(`like-tok.wav` · `empathy-ttiring.wav` · `followup-ppyorong.wav`, 원본 패키지 `work/narutr-golden-buttons-v2/`에서 그대로 복사 · 원본 파일 무변경) |
| `portfolio/golden-buttons.css` · `portfolio/golden-buttons.js` | `/portfolio/1~8/` 글 하단 공통 **황금 단추 V2 반응 바** (CSS `?v=20261222-golden` · JS `?v=20261223-soundon`). 3종(`like` 좋아요 · `empathy` 공감해요 · `followup` 후속 기사 원해요!) · 360px 3열·카드 높이 고정(150px) · 44px 아이콘 · 475ms/230ms 모션 · 체크 CSS 우측 상단 · 효과음 토글 기본 켜짐(수동 끄기 토글 유지). **전체 숫자는 Supabase `public.narutr_reactions` 실시간 조회(GET) · 증감은 원자적 RPC `narutr_reaction_toggle`(+1/-1)이 돌려준 count 로 확정**(자세한 내용 부록 B.9). 내 선택만 localStorage 키 `narutr:reaction:v2:<postId>:<kind>`(값 `'1'`) · 소리 설정 `narutr:reaction:v2:sound`. 조회 실패 시 localStorage 값으로 조용히 폴백 · RPC 실패 시 원복 + 반응 바 아래 문구로 조용히 안내 · 같은 버튼 요청 중(`inFlight`) 연타 무시. Supabase URL·publishable(anon) 공개 키는 `golden-buttons.js` 상단 `SB_URL`/`SB_KEY` 상수(원문은 README 미기재) · 테이블/RPC SQL 원문은 작업문서 `documents/narutr-reactions-setup.sql` |

### 2.3 `walk/` — 글별 정적 페이지

| 경로 | 역할 |
|---|---|
| `walk/1/index.html` ~ `walk/5/index.html` | 1~5호 독립 정적 HTML. `tools/build-static-walks.py`가 `index.html`의 상세 읽기 뷰 글을 떼어내 생성 — title·description·canonical·og/twitter·JSON-LD(`BlogPosting`)·본문 정적 HTML 포함(크롤러·카톡 미리보기용). **6쪽 모두 `GATE:HEAD` 블록 포함**. 홈 인트로는 없음 |

### 2.4 `tools/` (38개 — 배포에는 쓰이지 않는 작업·검증 스크립트)

| 구분 | 파일 | 역할 |
|---|---|---|
| 빌드 | `build-static-walks.py` | `walk/1~5/index.html` 재생성 (GATE:HEAD 템플릿 포함) |
| 빌드 | `build-intro.py` | `index.html`의 `INTRO:HEAD`·`INTRO:OVERLAY` 표식 사이에 인트로 마크업 멱등 주입 |
| 빌드 | `build-raft-banner.py` | `assets/board-banner.svg` → `index.html` 인라인 뗏목 배너 삽입 |
| 빌드 | `build-og-home.py` | `assets/og-home.jpg` 생성 |
| 빌드 | `build-deokgye-mcd-3.py` · `build-jinha-5.py` · `build-pohang-4.py` · `blur-rabbit.py` | 3·5·4·2호 사진 다듬기(심도·페더 블러, 리사이즈) |
| 미리보기 | `preview-local.py` · `preview-local2.py` · `preview-local3.py` · `shots-issue3.py` | 로컬 미리보기·스크린샷 (Playwright) |
| 검증 | `verify-gate-live.py` | 잠금 게이트 + 매 방문 인트로 라이브 검증(390×844) |
| 검증 | `verify-portfolio2-local.py` | 공개 포트폴리오 2단계 로컬 검증(`/portfolio/`·`6/`·`7/`, 360·390·1280, 75항목 — 필터 6종· 칩 균형·히어로 높이 포함) |
| 검증 | `verify-portfolio3.py` | 공개 포트폴리오 3단계 검증(`local`/`live` 인자, `/portfolio/`·`6/`·`7/`·`8/`, 360·390·1280, 164항목 — 금지어 0·`/` 링크 0·`<details>` 열기/닫기·카드 8장 포함) |
| 검증 | `verify-portfolio4.py` | 공개 포트폴리오 4단계 검증(`local`/`live` 인자, `/portfolio/`·`6/`·`7/`·`8/`, 360·390·1280, 223항목 — 미세 교정 15건 ①~⑮ 반영·미확인 꼬리표 0·마감 배지 1곳·새 제목/엔딩/출처 포함) |
| 검증 | `verify-golden-v2.py` | 2026-12-22 묶음 검증(`local`/`live` 인자, 190항목 — 대문 6건 문구·순서·핫이슈/히트 · 황금 단추 V2 3종 클릭/해제·카드 높이 0px 차이·localStorage 유지·효과음 토글/중첩 방지·reduced-motion · 6호 사진 정돈 · 보호 구역 SHA-256 · Cloudflare 9/9) |
| 검증 | `verify-supabase-reactions.py` | 2026-12-22 황금 단추 V2 Supabase 실시간 연동 검증(`local`/`live` 인자 — 로컬 210항목 · 라이브 178항목: `?v=20261222-sb`·안내 문구 · 실시간 GET 200·apikey 헤더 · A·B 교차 브라우저 합산 실측(0→1→B 1→0→DB 0) · 3종 왕복 · local 전용 실패 원복·폴백·연타 방지·효과음·reduced-motion · 보호 구역 SHA-256 · 보호 `<head>` 스니펫 · 콘솔 에러 0) |
| 검증 | `verify-intro-local.py` · `verify-intro-live.py` | 해돋이 인트로 로컬/라이브 검증 |
| 검증 | `verify-react-walk5.py` · `verify-summary-walk5.py` | 5호 반응 버튼·상단 요약 배지 |
| 검증 | `verify-walk5-local.py` · `verify-walk5-live.py` · `verify-summary-walk5.py` | 5호 글·정적 페이지 |
| 검증 | `verify-reedit-local.py` · `verify-reedit-live.py` · `verify-live-390.py` · `verify-live-edge.py` · `verify-live-3ho.py` | 1~4호 재편집·대문·뒤로가기·검색 회귀 |
| 검증 | `verify-issue4-local.py` · `verify-issue4-live.py` · `verify-bugfix-live.py` · `verify-meta-v9-live.py` · `verify-static-walks-live.py` · `verify-swipe-v6.py` | 4호·메타·정적 페이지·스와이프 회귀 |

## 3. 실행 · 수정 · 배포 방법 (Build & Deploy)

### 3.1 원칙
- **빌드 과정이 없습니다.** `main` 브랜치 파일이 그대로 사이트입니다. (파이썬 빌드 스크립트는 `index.html`·`walk/*`의 표식 구간을 다시 써 넣을 때만 사용)
- 정적 호스팅: GitHub Pages가 **`gh-pages` 브랜치 / (root)** 를 서빙합니다. `main`만 푸시하면 라이브에 반영되지 않습니다.

### 3.2 로컬 미리보기
```bash
cd work/naruteo
python3 -m http.server 8899 --bind 127.0.0.1
# 브라우저: http://127.0.0.1:8899/index.html
```
- 레이아웃 눈확인용으로는 `python3 tools/preview-local.py` (file:// 로 390/1280 스크린샷) 계열이 있습니다.
- 인트로 자동 검증: `python3 tools/verify-intro-local.py` (로컬 8899 서버 사용).
- **잠금 게이트 주의**: 게이트는 `crypto.subtle`(SHA-256)로 대조하므로 `http://127.0.0.1`(localhost = secure context) 또는 HTTPS에서만 정상 동작합니다. `file://`로 열면 게이트 해제가 안 될 수 있습니다.

### 3.3 수정 → 배포 순서 (표준)
1. (사용자 승인 `ㄱㄱㄱㄱ` 확인 — 4.1 참조)
2. **복원점 태그 먼저**: `git tag -a safe-YYYYMMDD-N -m "복원점: <설명> (<직전 short>)"` → 작업 후 `git push origin --tags`
3. 한 주제씩 수정. CSS/JS/데이터를 바꾸면 `index.html`의 `?v=YYYYMMDD-N` 캐시 꼬리표를 올립니다. `GATE:HEAD`·`INTRO:*` 표식 블록은 함부로 지우거나 재배치하지 않습니다.
4. 커밋 (한국어, 예: `docs:`/`fix:`/`feat:` + `[코드명: 에피타이져]`, 복원점 태그명 기재)
5. 배포:
```bash
git push origin main
git push origin main:gh-pages     # gh-pages 원격을 main과 동일하게 갱신
git push origin --tags            # 복원점 태그 포함
```
6. 원격 확인: `git ls-remote origin | head` 로 `main`·`gh-pages`가 같은 새 커밋을 가리키는지, `curl -s -o /dev/null -w '%{http_code}' https://narouter.kr/` 가 200인지 확인. 이후 해당 검증 스크립트(3.5)로 회귀 확인.
- 참고: GitHub 설정(**Settings → Pages → Source**)을 나중에 `main / (root)`로 바꾸면 `main`만 푸시해도 배포됩니다. 현재는 `gh-pages`입니다.
- 참고: Pickle의 GitHub 연결(App)은 저장소 생성·Pages 설정 변경 권한이 없어 `gh-pages` 브랜치로 Pages를 켠 상태입니다.

### 3.4 복원점 롤백 (사용자가 "롤백해!" 라고 할 때)
```bash
# 예: 이 README 개편 직전으로 되돌리기
git reset --hard safe-20261221-readme
git push --force-with-lease origin main
git push --force-with-lease origin main:gh-pages
```
- `--force-with-lease` 푸시는 **사용자 승인(`ㄱㄱㄱㄱ`) 후에만** 실행하고, 실행 전후 커밋·태그를 보고합니다.
- 게이트 해제(오픈 베타 때)는 별도 절차(4.7) 또는 직전 복원점 `safe-20261220-gate`(`9879c1a`)로 되돌리는 방법이 있습니다.

### 3.5 대표 검증 명령 (Playwright 필요)
```bash
python3 tools/verify-gate-live.py          # 라이브 390×844 게이트·인트로 (54/54 PASS 이력)
python3 tools/verify-intro-live.py         # 라이브 인트로
python3 tools/verify-reedit-local.py       # 로컬 390×844 1~4호 재편집 회귀
python3 tools/verify-walk5-local.py        # 로컬 5호
python3 tools/verify-react-walk5.py local  # 5호 반응 버튼 (local|live)
python3 tools/verify-summary-walk5.py local
python3 tools/verify-static-walks-live.py  # /walk/1~5/ 정적 페이지
```
(스크립트가 `downloads/...`에 스크린샷을 저장합니다. 검증 항목·기대값은 각 스크립트 첫 docstring 참조)

## 4. 프로젝트 핵심 규칙 및 제약 (Invariants & Design Rules)

### 4.1 작업 수칙 — `[코드명: 에피타이져]` (2026-12-18 확정, 최우선)
① 샘플·시안 확인 완료 → ② **사용자의 `ㄱㄱㄱㄱ` 실행 명령 확인** → ③ 문서·금지 구역 숙지 → ④ **복원점(`safe-YYYYMMDD-N`) 먼저** 생성 · **한 주제씩** 수정 → ⑤ 이전 단계 연결 확인 · 콘솔 에러 0건 · 전 항목 회귀 검증 · 캐시 `?v=` 갱신.
- 사용자가 말로 논의·컨펌만 한 사항은 **실행 대기 상태**입니다. `ㄱㄱㄱㄱ` 없이 먼저 실행하지 마세요. (사용자는 속도를 싫어하지 않지만 "먼저 실행하는 것"을 싫어합니다)
- 큰 수정은 시험장 → 본진. 배포 후에는 반드시 라이브에서 회귀 확인.
- 사용자는 폰(360~390px)으로 확인합니다. 한국어 응답, 결과는 간결하게 보고.

### 4.2 모바일 최우선 기준
- 기준 폭 **360px**(검증 뷰포트 360×640 · 390×844 · 768×1024 · 1440×900), **가로 스크롤(넘침) 0**, 콘솔·페이지 에러 0, 404 0.
- 한국어 줄바꿈은 **`word-break: keep-all`** + `text-wrap: balance`(제목), 한 문단 3~4줄 이하.
- 터치 타깃 44px 이상(인트로 `스킵` 버튼 등), `prefers-reduced-motion: reduce`면 인트로·애니메이션 생략.
- 하단 고정 탭바·sticky 헤더 유지 — 인트로 오버레이 종료 시 잔여 `transform` 0.
- `body.modal-open`에서 헤더 `z-index: 65`(모달 위에서도 로고 클릭 가능).

### 4.3 브랜드 · 색 · 폰트
- 색: 웜 스톤 `#F7F6F2`(바탕) · 딥 네이비 `#1F2A44` · 테라 코랄 `#D94E41`(포인트만, 60/30/10). 게이트 전용: 미드나이트 네이비 `#0E1525` · 아이보리 `#F7F5F0` · Pickle Yellow `#FFE042`.
- 폰트: **Pretendard Variable**(SIL OFL) jsDelivr dynamic subset 실제 로드. 본문 `.walk-article p` 모바일 16px·행간 1.82·자간 -0.015em / 600px↑ 17px·행간 1.85.
- 표기: `나·루터`(점은 코랄) · `NA+ROUTER` · 검색 고유 코드 `나루TR`(대문자 TR, 모든 영상 워터마크·제목/설명·태그, 게시글 끝 고정 노출 원칙).

### 4.4 편집 · 콘텐츠 원칙
- **독립 편집 미디어**: 자유게시판·민원·중고거래 같은 범용 게시판과 경쟁하지 않음. 직접 촬영한 동네 기록(사진·영상) 중심.
- **광고 0% 원칙** — 광고성 배너·협찬 문구를 넣지 않음. 추천인 코드를 공개·홍보할 때는 경제적 이해관계 표시 한 줄이 필요(가이드 3단계 팁에 반영).
- **감응 화법**: 단정·강요·확정 대신 "혹시 아시나요?", "~괜찮더라고요", "~같지 않으신가요?"처럼 독자가 스스로 느끼게. `~입니다/~하세요`식 강요 톤 지양.
- **부정 메타 배제**: 반응 버튼은 긍정 4종(따봉!/빵 터졌어요/가볼래요/다음 편 기대)뿐. 공통 반응 바도 `좋아요 · 공감해요 · 후속 기사 원해요!` 같은 긍정만. 5호+6호 공통 반응 바 통합은 대기.
- **시점 전환**: 운영자는 1인칭 현장·다크한 원재료, 편집 결과물은 다인칭·대중 시점 + 위트. 1~4호는 "타인이 읽는 글" 기준으로 재편집됨.
- **글별 고유 주소 영구 규칙**: 확정 콘텐츠는 `/walk/{n}/` 독립 정적 페이지로 발행(크롤러·카톡 OG·JSON-LD 포함). 대문 카드·공유 링크는 `/walk/{n}/`.
- **숨은 표식 `origin: 'nr_core'`**: 운영자 작성 콘텐츠(`walk`~`walk5`, `cards`, `posts`, `food`, `guide`)의 데이터 객체에 심긴 내부 식별 필드. **UI에 절대 출력하지 않고 삭제하지 않음**. 판별은 `NARUTEO.isCore(item)` 또는 `item.origin === NARUTEO.CORE_ORIGIN`.
- **`나루TR` 문자열 누락 주의(2026-12-21 확인)**: 현재 `index.html`·`walk/1~5/index.html` **HTML 원문 텍스트에 `"나루TR"` 문자열이 0건**입니다(로고 PNG·이미지로만 존재). 12/26 6호 발행 묶음 때 메타·푸터/첫 단락에 **텍스트로** 심을 예정 — 이 작업 전에는 검색 노출 검증 결과를 근거로 말하지 마세요.
- 사실·수치: 없는 사실 추가 금지, 경험담·추정은 본문에 그렇게 밝힘. 맛집지도 6곳은 운영자 초안(샘플)이며 실제 매장명은 제보로 채움. 준비가이드는 `research/rider-prep-sequence.md`(2026-12-15 조사) 기준.

### 4.5 기능 불변식 (깨면 회귀)
- **1:1 물림 스와이프**: 4개 탭은 `.views` 한 줄 트랙. 임계값(폭 26% 또는 빠른 플릭) 넘으면 전환, 못 넘으면 제자리. 세로 스크롤·모달·입력칸·리더·영상 위에서는 가로 스와이프를 가로채지 않음.
- **뒤로가기**: 탭 이동·카드/글/맛집 상세·글쓰기·상세 읽기 뷰마다 `history.pushState`, `popstate`는 **직전 단계**로 복귀. 모달을 ✕·닫기·Esc·배경으로 닫아도 히스토리 한 칸 감소. 딥링크 `#walk1`~`#walk5` 동작.
- **상단 로고 = 홈 대문**: 어디서든 홈 1페이지 맨 위(`data-act="home-top"`). 리더에서는 `replaceState`로 히스토리 합침.
- **시뮬레이터는 같은 탭**: `rider-debut-quest` 링크에 `target="_blank"` 금지.
- **리더(`#reader`)**: 전체 화면 별도 뷰. `↑ 글 처음으로`는 리더 내부 스크롤 상자(`#readerScroll`)를 맨 위로. 리더 안에서 옆으로 밀어도 탭 스와이프 안 일어남.
- **뗏목 미니 배너(`#raftBanner`)**: 배경은 `main.stage`에 고정, 뗏목+사공 그룹(`.raft-group`)만 `translateX`(`RAFT_STOPS`: 홈·동네이야기 0 → 맛집지도 140 → 준비가이드 250). 홈에서는 `opacity:0`·`aria-hidden="true"`.
- **해돋이 인트로(홈)**: **매 방문 재생**(2300ms, `localStorage` seen 키 제거됨). `스킵`(44px+)·`ESC`·오버레이 클릭 즉시 종료. `html.skip-intro`면 첫 페인트 전 차단(0ms FOUC). 잠금 중에는 `GATE:HEAD`가 인트로를 막고, 게이트 해제 시 `gate.js`가 `skip-intro`를 떼고 `intro.js`를 재실행해 바로 재생. 서사 문구 없음(추후 논의).
- **반응 버튼(5호 전용)**: `#walkArticle5`(`data-article="walk5"`)에서만 DOM 생성(대문에서는 펼칠 때까지 미생성, 1~4호 미부착). 상단 요약 배지는 1개 이상일 때만 표시, 0개면 숨김, 새로고침 없이 즉시 반영. 현재 저장은 `localStorage`(`naruteo.react.v1`)뿐이며 화면에 "테스트 버전 · 지금은 이 기기에만 기록돼요" 표기. 서버 집계는 Supabase 테이블 필요 — 서버 연동 시 `walk-reactions.js`의 `BASE`·`readState/writeState`만 교체.
- **localStorage 키**: `naruteo.posts.v1`, `naruteo.comments.v1`, `naruteo.likes.v1`, `naruteo.nick.v1`, `naruteo.react.v1`, `narouter:gate`(게이트 통과 토큰 = 해시). 키 이름·형식 변경 금지. `app.js`의 `store` 객체와 `allPosts()/commentsOf()/likeCount()`만 바꾸면 Supabase로 이전 가능.
- **CNAME**: `narouter.kr` 고정.

### 4.6 이미지 · 개인정보 처리
- 사진은 모바일 웹용(가로 900px·JPEG q85 등)으로 줄여 `assets/posts/...`에 넣고, 원본은 작업공간 `attachments/…`에 그대로 둠.
- **행인 얼굴 · 차량 번호판 · 상가 전화번호 · 브랜드 로고/간판**은 가우시안/페더 블러로 식별 불가 처리(1호 `coffee-blur.jpg`·`overpass-blur.jpg` 등, 2호 원경/중경, 3호 창가 간판·창밖 전체, 4호 얼굴 읽히는 두 곳). 없는 사실·장소 추가 금지.
- **기존 원본의 색감·배율·구도·배치를 임의로 바꾸지 않음** — 변경이 필요하면 작업 전에 변경점을 사용자에게 알리고 확인받은 뒤 진행. 레이아웃·CSS·색·사진 순서를 바꾸지 않는 재편집(제목·부제·본문·캡션만)은 이미 검증된 방식.

### 4.7 🔒 임시 오픈 준비 PIN 잠금 게이트 — 취급 주의
- 존재 사실: `assets/gate.css`(`?v=20261220-1`)·`assets/gate.js`(`?v=20261220-2`), 각 페이지 `<head>`의 `<!-- GATE:HEAD -->…<!-- /GATE:HEAD -->` 블록. `index.html` + `walk/1~5/index.html` 6쪽. 외부 의존성 0.
- 동작: 첫 페인트 전 `html.gate-locked`(+`skip-intro`)로 본문 숨김(0ms FOUC) → "비공개 테스트 중입니다 / 입장 번호를 입력해 주세요" → 숫자 키패드(`inputmode=numeric`)·Enter·보기/숨기기·`입장하기` → 틀리면 흔들림 + "입장 번호가 맞지 않습니다" → 맞으면 `localStorage 'narouter:gate' = 해시` 저장 후 공개(홈이면 인트로 바로 재생). `crypto.subtle` 미지원 브라우저는 안내 문구.
- **평문 PIN은 어디에도 저장하지 않음.** `gate.js`·`GATE:HEAD`·`build-static-walks.py`·`verify-gate-live.py`에 SHA-256 해시(64자 hex)만 대조용으로 존재. **해시 값 자체를 README·커밋 메시지·이슈·보고서에 복사하지 마세요.**
- PIN 교체가 필요하면(승인 후): `gate.js`의 해시, `index.html`·`walk/1~5/index.html`의 `GATE:HEAD`, `build-static-walks.py`·`verify-gate-live.py`의 해시를 함께 바꾸고 `gate.js?v=`를 올림. 기존 통과 기기는 옛 해시가 남아 새 해시와 달라 다시 잠김.
- **게이트 해제(오픈 베타 때, 승인 후)**: 각 페이지의 `<!-- GATE:HEAD -->…<!-- /GATE:HEAD -->` 블록과 `assets/gate.css`·`assets/gate.js`를 지우면 원상복귀. 직전 복원점은 `safe-20261220-gate`(`9879c1a`). **승인 없이 해제·약화·우회 금지.**
- **본진 6쪽 `noindex, follow` (2026-12-22 추가)**: `index.html`·`walk/1~5/index.html`의 `<head>`(canonical 바로 아래)에 `<meta name="robots" content="noindex, follow">` 1줄. 오픈 전까지 색인 제외용이며 **2027-01-15 본진 오픈 때 반드시 제거**(6장 체크리스트). `robots.txt`(`Allow: /`)는 건드리지 않음.
- 게이트는 `narouter.kr`에만 적용. 다른 프로젝트(`one-cut` 등)는 건드리지 않음.

## 5. 절대 금지 사항 및 보안 (Security & Do-Not-Touch)

1. **비밀값 기록 금지** — 평문 비밀번호·PIN·입장 번호, SHA-256 해시(64자 hex), API 키·토큰, Supabase 키, 개인 전화번호·주소·금융정보·개인 이메일 주소를 `README.md`, 커밋 메시지, 코드 주석, 이슈, 보고서에 절대 적지 않습니다.
2. **잠금 게이트 불가침** — 사용자 승인 없이 `GATE:HEAD`·`gate.js`·`gate.css`를 삭제·수정·우회하거나, 잠금 중 콘텐츠를 공개 페이지·외부에 복제하지 않습니다. 해시를 콘솔·로그·문서에 출력하지 않습니다.
3. **`CNAME` 삭제 금지** — 도메인 `narouter.kr` 연결이 끊깁니다.
4. **기존 원본 이미지의 색감·배율·구도 임의 변경 금지** — 변경 전 사용자 확인.
5. **사용자 사전 승인 없는 대규모 삭제·되돌리기(`reset --hard`, force push)·외부 서비스 변경 금지.**
6. **코드 무단 수정 금지** — `ㄱㄱㄱㄱ` 승인 없이 코드·콘텐츠를 바꾸지 않습니다. (예외: 이 README처럼 사용자가 명시적으로 맡긴 문서 작업만 `README.md`만 수정)
7. **`origin: 'nr_core'` 삭제·노출 금지**, `localStorage` 키 이름 변경 금지, `manifest.json`의 `"display": "browser"` 변경 금지.
8. **개인정보 재식별 금지** — 블러 처리한 사진을 원본으로 되돌리거나, 사진 속 전화번호·번호판·얼굴을 텍스트로 옮겨 적지 않습니다.
9. **다른 저장소·다른 프로젝트 침범 금지** — `work/dongnae-hankut`(one-cut), `work/js-todo` 등은 이 저장소 범위 밖. `rider-debut-quest` 등 외부 링크·외부 앱 수정 금지.
10. **거짓 검증 금지** — 확인하지 않은 라이브 반영·PASS를 보고하지 않습니다. "HTTP 200"은 게이트가 켜져 있어도 200이므로, 게이트 해제·본문 노출 확인은 `verify-gate-live.py`류로 별도 확인합니다.

## 6. 현재 미결 사항 및 다음 작업 (Open Handoff State · 2026-12-21)

> 근거: 저장소 실제 상태(`1d45b5f`, 2026-12-20) + `documents/수정-메모장.md`(2026-12-21) + `documents/업무일지-나루터.md`(2026-12-20). 추측 항목 없음.

### 🔓 [본진 오픈(2027-01-15) 시 필수 원복 체크리스트] — 오픈 당일 반드시 실행

> 2026-12-22 `ㄱㄱㄱㄱ` 승인으로 넣은 **오픈 전 임시 조치**입니다. 아래 4가지를 2027-01-15 본진 오픈 때 빠짐없이 되돌리세요. (직전 복원점: `safe-20261222-sitemap-noindex` = `b1f91f5` — sitemap·noindex 작업 직전)

- [ ] ① **`assets/gate.js` 제거** — 본진 6쪽(`index.html`·`walk/1~5/index.html`)의 `<!-- GATE:HEAD -->…<!-- /GATE:HEAD -->` 블록과 `assets/gate.css`·`assets/gate.js` 삭제 (4.7절 절차, 승인 후).
- [ ] ② **본진 6개 파일 `noindex, follow` 메타 제거** — `index.html`·`walk/1~5/index.html` `<head>`의 `<meta name="robots" content="noindex, follow">` 1줄씩 삭제(6쪽 모두). `robots.txt`는 `Allow: /` 그대로 유지.
- [ ] ③ **`sitemap.xml`에 `/`·`/walk/1~5/` 6개 URL 복원 + `lastmod` 갱신** — 현재는 `/portfolio/`·`/portfolio/1~8/` 9개만 있음. 본진 6개를 다시 넣고 `lastmod`를 오픈일(2027-01-15) 또는 최종 수정일로 갱신.
- [ ] ④ **구글 서치콘솔 URL 검사 → 색인 요청** — `https://narouter.kr/`와 `/walk/1~5/` 각각 URL 검사 후 "색인 생성 요청". noindex로 들어간 페이지 재색인은 **며칠~몇 주** 걸릴 수 있으니 오픈 직후 바로 요청. (네이버 서치어드바이저 사이트맵도 오픈 후 제출)
- ⚠️ 참고: `tools/build-static-walks.py`로 `walk/1~5/index.html`을 재생성하면 현재 템플릿에는 `noindex` 메타가 없어 사라질 수 있음 — 오픈 전 재생성(예: 12/26 6호 묶음) 후 6쪽 `noindex, follow`를 다시 확인할 것.

| # | 상태 | 항목 | 다음 한 걸음 |
|---|---|---|---|
| 1 | ✅ 완료(이 커밋) | AI 인수인계 `README.md` 개편 — 복원점 `safe-20261221-readme`(`1d45b5f`) | — |
| 2 | ⏳ 컨펌 완료 · `ㄱㄱㄱㄱ` 대기 | **6호(`나·루터 6호 미리보기` v3) 정식 발행** — `/walk/6/` + 잠금 게이트 유지. 원본 글·안전 사진 3종·`뱃사공` 톤 최종본·미니앱 미리보기는 준비됨(제목 후킹 보강 필요로 보류 중) | 승인 시 `walk/6/index.html` 생성·`WALK_*`·`data.js`·`sitemap.xml`·`build-static-walks.py`(GATE:HEAD) 반영 후 라이브 검증 |
| 3 | ⏳ 컨펌 완료 · `ㄱㄱㄱㄱ` 대기 | **5호+6호 공통 긍정 반응 바 원형틀 통합** (`좋아요 · 공감해요 · 후속 기사 원해요!` / **부정 메타 배제** / 오픈 시 Supabase 연동) | 기존 5호 전용 `walk-reactions.*`와 충돌 없는지 확인 후 구현 |
| 4 | ✅ 완료(`b848fd5` → `3eda00e`) | **`2027 경남 뉴미디어 프렌즈` 공개 포트폴리오** (`narouter.kr/portfolio/` — **본진 잠금 유지, 비번 없이 열림**). 1단계 `b848fd5`: 1~5호 이식·`/portfolio/` 신설·`sitemap.xml` 반영. 2단계 `3eda00e`: **6호 공공시설**(평산동 이동노동자 간이쉼터 현장 확인기·사진 6장)·**7호 생활정보**(희망양산 아동급식카드 12/31 23:59 종료·하나카드 재발급·웅상권 선한영향력가게 3곳·식사 가맹점 후보 30곳·겨울방학 틈새돌봄 7곳·트리마제 입주민 대상 한끼 방학돌봄) 신설, `portfolio/index.html` 7편·필터 6종(공공시설·생활정보 추가)·`sitemap.xml` `/portfolio/6/`·`/portfolio/7/` 추가, 360px 히어로 아트(높이 78px·190% auto)와 필터 칩 2열 균형 그리드로 다듬기. 로컬 검증 `tools/verify-portfolio2-local.py` 75/75 PASS. **3단계 `7955dc4`(2026-12-22, 복원점 `safe-20261222-portfolio3` → `93e1e66`)**: 6호 문밖 유리 너머 정정·무인 QR 3단계·아까운 점 추가, 7호 급식카드 육하원칙·30곳 `<details>` 접이식·트리마제/틈새돌봄/한끼 분리, **8호 웅상권 겨울방학 틈새돌봄 7곳 신설**, index 8편·생활정보 2, 새 표지 커버(SVG·PNG), `tools/verify-portfolio3.py` 로컬·라이브 검증. **4단계 `2fcc7f7`(2026-12-22, 복원점 `safe-20261222-portfolio4` → `a4343b9`)**: 6·7·8호 미세 교정 15건 ①~⑮(7호 새 콜아웃 헤더+`마감 12/31` 배지·새 엔딩·작성 참고 출처 / 8호 새 제목·훅·리드·지역아동센터 7곳 명칭 / 6호 들러 본 골목) · 미확인 꼬리표 0 · `portfolio.css?v=20261222-2` · `tools/verify-portfolio4.py` 로컬·라이브 223/223 PASS | — |
| 5 | ⚠️ 긴급 발견(12/21) | **HTML 원문 텍스트에 `나루TR` 문자열 0건** (`index.html`·`walk/1~5/index.html`) | **12/26 6호 발행 묶음 때** 메타·푸터/첫 단락에 텍스트로 심기 |
| 6 | ✅ 6호로 발행(`portfolio/6/`, `3eda00e`) | `나루TR` 생활밀착 시리즈 1호 — **평산동 동부지역 이동노동자 간이쉼터** 현장 사진 9장 중 타인 얼굴·번호판·상가 전화번호가 없는 6장 선별 → `assets/posts/shelter-pyeongsan-6/` (900×1200·JPEG q85·EXIF 제거) | — |
| 7 | ⏳ 대기 | 5호 3D 반응 버튼·상단 요약 배지 — 현재 `localStorage` 기기 저장 테스트판 | 실기기 확인 → Supabase 집계 테이블 → 전 호 확대 여부 결정 |
| 8 | ⏳ 대기 | 오픈 베타 시 **게이트 해제** + 실기기 입장 확인. 테스트 서버(스테이징) 미구축(To-Do id 43) | 승인 후 4.7 절차 또는 `safe-20261220-gate` 복원 |
| 9 | ⏳ 대기 | 이용약관·개인정보처리방침·신고 창구 **3대 문서 미완** (수익화·게시판 단계 전 필수) | — |
| 10 | 💬 논의 예정(12/22) | `나루TR` 0원 핸들 선점(`@narutr`, 대안 `@narutr_kr`) — 선점 8곳, 실제 업로드는 유튜브 쇼츠·인스타·네이버 블로그 3곳 집중. **사이트맵 제출(네이버·구글)은 `narouter.kr` 게이트 해제(오픈 베타) 이후로 보류** | — |
| 11 | ⏳ 대기 | 6호 보류 사유였던 제목 후킹·`PARKYA` 간판 크롭 점검, 토끼 쇼츠 1080×1920 무자막본 재제작, 1·3·4·5호 쇼츠 비축 | — |
| 12 | ✅ 완료(`f1c7932`, 2026-12-22) | **`sitemap.xml` 공개 포트폴리오 9개 정리 + 본진 6쪽 `noindex, follow`** — 복원점 `safe-20261222-sitemap-noindex`(`b1f91f5`). `sitemap.xml` `/`·`/walk/1~5/` 제거(9 URL `lastmod` 유지), `index.html`·`walk/1~5/index.html` `noindex, follow` 1줄씩, `robots.txt` `Allow: /` 무변경, 포트폴리오 9쪽 canonical 자기 주소 전수 확인 | 오픈(2027-01-15) 때 위 6장 원복 체크리스트 ①~④ 실행 |
| 13 | ✅ 완료(2026-12-22) | **Cloudflare Web Analytics 비공개 방문자 통계 스니펫 연동** — 복원점 `safe-20261222-cf-analytics`(`2583340`). 공개 포트폴리오 9쪽(`portfolio/index.html`·`portfolio/1~8/index.html`)의 `</body>` 직전에 Cloudflare Web Analytics 비콘 스니펫 1줄씩 삽입. 토큰 `b90117b29c1e4747830e18148e3f5b4d`는 HTML에 그대로 노출되는 **공개 클라이언트 비콘 토큰(비밀값 아님)**. 본진 `index.html`·`walk/1~5/index.html`·`assets/gate.js`·`sitemap.xml`·`robots.txt`·네이버/구글 소유확인 메타는 무변경. 통계 확인: `dash.cloudflare.com` → **Web Analytics** (`narouter.kr` 사이트 · 계정 이메일은 5장 1항에 따라 README 미기재) | 본진 오픈(2027-01-15) 시 `index.html`·`walk/1~5/index.html`에도 같은 스니펫을 넣을지 결정(넣는다면 `</body>` 직전 1줄) |
| 14 | ✅ 완료(2026-12-22 · `db07f06` · 복원점 `safe-20261222-golden-v2`=`589eaac`) | **대문 6건 + 황금 단추 V2 반응 바(1~8호) + 6호 현장 사진 정돈** — 부록 B.8 참조. 보호 구역 SHA-256 무변경 · Cloudflare 9/9 · `tools/verify-golden-v2.py` 로컬·라이브 190/190 PASS | — (후속 완료: Supabase 실집계 연동 `a599ad7` · 복원점 `safe-20261222-supabase-reactions`=`26a74c0` — 부록 B.9) |

- 라이브 상태: 2026-12-22 `curl https://narouter.kr/` → **HTTP 200**(게이트 켜진 상태의 HTML). `main`·`gh-pages` 원격 모두 `f1c7932`(README 갱신 커밋 전 기준) — `sitemap.xml` 9개·본진 6쪽 `noindex, follow` 라이브 확인 PASS.
- 참고 문서 위치(작업공간): `documents/나루터-6호-로또-클로드-검토용.md`, `documents/나루터-CI-브랜드-가이드.md`, `documents/업무일지-나루터.md`, `documents/수정-메모장.md`.

## 7. 타 AI 첫 지시문 예시 (Quick-Start Prompt for Any AI)

아래 3~5줄을 `Claude Code` · `Codex` · `Cursor` 등에 그대로 붙여 넣으면 됩니다.

```text
너는 이 저장소(나·루터 / nowave1004/naruteo, 로컬 work/naruteo)의 새 담당 AI다. 먼저 README.md 1~7장을 끝까지 읽고 구조·규칙·금지구역·미결 바통을 요약해 나에게 보여 줘.
작업 수칙 [코드명: 에피타이져]: 실행 전 복원점 태그 safe-YYYYMMDD-N 먼저 → 한 주제씩 수정 → 콘솔 0건·이전 단계 연결·전 항목 회귀 검증. 내가 "ㄱㄱㄱㄱ"이라고 하기 전에는 코드·콘텐츠를 절대 수정·배포하지 마.
절대 금지: PIN·해시·키·개인정보를 README/커밋에 쓰기, 잠금 게이트(GATE:HEAD·gate.js·gate.css) 우회·해제, CNAME 삭제, 원본 이미지 색감·배율·구도 임의 변경, origin:'nr_core' 삭제/노출.
수정이 필요하면 변경 파일·이유·영향 범위·검증 계획을 먼저 제안하고, 내 승인("ㄱㄱㄱㄱ") 후 main과 gh-pages 두 브랜치에 함께 배포한 뒤 라이브에서 검증해 보고해.
```

---

## 부록 A. 화면 구조 상세 (기존 README 보존)

### A.1 4개 탭 (초기 2026-12-16 구성 · 이후 1페이지 콘텐츠 중심으로 대문 개편)

| 탭 | 내용 |
|---|---|
| 🏠 홈 | 로고 + 실시간 검색 + 브랜드 히어로 배너(안쪽 우측 상단 **5개 퀵메뉴**, 모바일은 문구 아래 오른쪽) + 헤더 우측 상단 **바로가기 아이콘** + **동네 산책 1호(양산 덕계)·2호(양산 서창 토끼)·3호(양산 덕계 맥날 2층) 요약 카드**(현재 1~5호 카드, 누르면 상세 읽기 뷰) + 큰 카드 4장(상세 모달) |
| 💬 동네이야기 | 상단 뗏목 미니 배너(3개 탭 공통) + 카테고리 칩 + ✏️ 글쓰기 + 🔥 뜨는 이야기 10개(글 상세·댓글·👍 공감) |
| 🍲 맛집지도 | 같은 미니 배너(뗏목이 강 한가운데) + 지역 필터(전체/덕계·평산/물금·증산) + 픽업 동선·주차·추천 메뉴 카드 |
| 🧭 준비가이드 | 같은 미니 배너(뗏목이 부두 앞 정박) + 배민커넥트·쿠팡이츠 7단계 카드 + 시뮬레이터 체험 버튼 + 근거 링크 |

- 현재(2026-12-20 기준)는 4탭을 코드에 그대로 둔 채 **1페이지 콘텐츠만 채운 상태**입니다("나중에 연결만 끊으면 되자나"). 대문은 링크형 카드, 게시글은 `#reader` 상세 뷰.

### A.2 이동 방식 (2026-12-16 추가)

- **1:1 물림 스와이프**: 4개 탭은 `.views` 한 줄 트랙에 나란히 있고, 좌우로 밀면 인접 탭이 손가락을 그대로 따라 밀려 들어옵니다(Naver 모바일 방식). 임계값(폭의 26% 또는 빠른 플릭)을 넘으면 탭이 바뀌고, 못 넘으면 제자리로 돌아옵니다. 세로 스크롤·모달 열림·입력칸 위에서는 가로 스와이프를 가로채지 않습니다.
- **뒤로가기**: 탭 이동·카드/글/맛집 상세·글쓰기·**상세 읽기 뷰**마다 `history.pushState`를 쌓고, 뒤로가기(`popstate`)는 **바로 직전 단계**로 돌아갑니다(홈에서 1호 글을 열었으면 홈, 동네이야기에서 글을 열었으면 동네이야기, 탭을 넘겼으면 직전 탭). 모달을 ✕·닫기·Esc·배경으로 닫아도 히스토리가 한 칸 줄어듭니다.
- **상단 로고 = 홈 대문**: 어느 탭·모달·상세 글에 있든 상단 `나·루터` 로고를 누르면 홈 1페이지 맨 위로 갑니다(`data-act="home-top"`). 모달이 열려 있어도 로고가 눌리도록 `body.modal-open`에서 헤더 `z-index`를 65로 올립니다.
- **시뮬레이터는 같은 탭**: `rider-debut-quest` 링크에 `target="_blank"`를 쓰지 않습니다. 시뮬레이터에서 뒤로가기를 누르면 바로 `나·루터`로 돌아옵니다.

### A.3 뗏목 미니 배너 — 배경 고정 · 뗏목만 이동 (2026-12-16 추가)

- 동네이야기 · 맛집지도 · 준비가이드 세 탭 위에 **같은 배너 1개**가 트랙(`.views`) 밖 `main.stage`에 얹혀 있습니다(`#raftBanner`). 각 탭에는 같은 높이의 자리(`.banner-slot`)만 있고, 세 탭의 `.page-head` 높이는 `app.js`의 `syncBanner()`가 같게 맞춥니다.
- 그래서 스와이프로 트랙이 밀려도 **산·강·부두 배경은 1px도 움직이지 않고**, 배너 안의 **뗏목+사공 그룹(`.raft-group`)만** `translateX`로 부두 쪽으로 미끄러집니다(0.5s, `cubic-bezier(.22,1,.36,1)`). 스와이프 중에는 손가락을 1:1로 따라가고, 탭을 누르면 스윽 미끄러져 안착합니다.
- 뗏목 좌표(`app.js`의 `RAFT_STOPS`, SVG 사용자 단위): 홈·동네이야기 `0` → 맛집지도 `140` → 준비가이드 `250`. 배너 창에 보이는 구간이 x 450~1200(부두 902~1055)이라, `250`이 **뗏목 앞머리가 부두 왼쪽 기둥에 닿는** 자리입니다(부두와 겹치지 않음).
- 홈 ↔ 동네이야기 사이(연속 위치 `c < 1`)에서는 배너가 트랙 밖에 있어도 `(1-c)×트랙폭`만큼 `translate3d`로 오른쪽에서 함께 들어오고 빠집니다. 홈(`c = 0`)에서는 `opacity: 0`·`aria-hidden="true"`로 완전히 숨고, 동네이야기(1) 이상에서는 `translate3d(0,0,0)`에 딱 고정됩니다. 손가락 드래그 중에는 `.is-dragging`으로 배너 transition을 끄고, 탭 클릭·스와이프 안착 시에는 트랙과 같은 `.36s cubic-bezier(.22,1,.36,1)` 곡선으로 슬롯과 나란히 움직입니다.
- 배너 그림 원본은 `assets/board-banner.svg`이고, `index.html`에는 `tools/build-raft-banner.py`로 인라인 삽입했습니다(그룹에 `.raft-group` 클래스를 붙이는 변환). 원본 SVG를 고치면 이 스크립트를 다시 돌리세요.
- 배너는 창 역할만 합니다: 모바일은 기존 시안과 같은 160% 우측·하단 고정, 600px 이상은 폭 100% 가운데.

### A.4 1호 동네 산책 — 링크형 대문 + 상세 읽기 뷰 (2026-12-17 갱신)

- **대문은 요약 카드만**: 홈(`#view-home`)의 히어로 배너 아래·`오늘의 나루터` 피드 위에 **『1호 동네 산책』** 섹션(`.walk`)이 있고, 그 안에는 썸네일 + 태그 + 제목(2줄) + `전문 읽기 →`만 있는 가로형 **요약 카드**(`#walkCard`) 하나만 둡니다(현재 1~5호 카드). 전문은 대문에서 접혀 있어 대문 길이가 짧고 카드 여러 개가 한눈에 들어옵니다(390×844에서 홈 전체 높이 약 1,290px — 1호 시점).
- **상세 읽기 뷰(`#reader`)**: 카드나 검색 결과(`산책` 등)를 누르면 대문 위에 **전체 화면 별도 뷰**가 열립니다. 상단 바(← 직전으로 · `나·루터` 로고 · 호 표기) 아래에 전문이 들어 있습니다 — 사진 + 본문 중간 영상 + 엔딩 + 다른 이야기 이어 보기.
- **히스토리**: 열릴 때 반드시 `history.pushState({naruteo:true, t:탭, v:{kind:'walk'}, y:스크롤})`로 한 칸 쌓습니다. 폰 뒤로가기(`popstate`)·리더의 `←`는 `history.back()`과 같은 한 칸이라 **직전 단계**(열었던 탭/스크롤 위치)로 정확히 돌아옵니다. 앞으로가기(`forward`)로 다시 열 수도 있습니다.
- **로고**: 리더 상단의 `나·루터` 로고를 누르면 어디에 있든 홈 대문 맨 위로 갑니다(`data-act="home-top"` → `goHomeTop()`). 이때 상세·모달 히스토리는 `replaceState`로 한 칸에 합쳐 뒤로가기가 엉뚱한 곳으로 가지 않습니다.
- `↑ 글 처음으로` 버튼은 창이 아니라 리더 안 스크롤 상자(`#readerScroll`)를 맨 위로 올립니다. 리더 안에서 옆으로 밀어도 탭 스와이프는 일어나지 않습니다(리더는 `.views` 트랙 밖).
- **영상**: `<video controls playsinline preload="metadata" poster="...">` — `assets/posts/deokgye-walk-1/leaf-walk.mp4` (720×1280, H.264 crf 26, faststart, 원본 낙엽 소리 AAC). 영상 위 가로 드래그는 스와이프로 가로채지 않습니다(`app.js` `onPointerDown`).
- **사진**: `assets/posts/deokgye-walk-1/` — 모바일 웹용 가로 900px·JPEG q85. 원본(`attachments/2026-12-17/`)은 그대로 두었고, 행인 얼굴·차량 번호판·상가 전화번호·메가커피 로고/컵 슬리브(브랜드·인물)·KOLPING 간판 등을 가우시안 블러 처리했습니다(`coffee-blur.jpg`, `overpass-blur.jpg` 등).
- 검색(`runSearch`)에서도 `D.walk` 문구(`산책` · `육교` · `은행잎` 등)로 이 글을 찾아 누르면 상세 읽기 뷰가 열립니다.

### A.5 폰트·가독성 기준 (2026-12-17 추가)

- **기본 서체 = Pretendard** (상업적 무료 · SIL OFL). `index.html` `<head>`에서 Pretendard Variable dynamic subset을 jsDelivr CDN으로 실제 로드합니다 — `https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css` (필요한 글자 조각만 내려받는 unicode-range 분할 방식). `styles.css` `body`의 `font-family`는 `"Pretendard Variable", Pretendard, …`.
- **게시글 본문(`.walk-article p`)**: 모바일 16px · 행간 1.82 · 자간 -0.015em · 문단 아래 1.2em / 600px 이상 17px · 행간 1.85. 카드 좌우 10px + 안쪽 좌우 18px(PC 최대 폭 680px·안쪽 36px).
- **제목**: `.walk-title` 24px(PC 29px) · 행간 1.32 · 자간 -0.045em, 모바일에서는 `<br>`을 숨기고 `text-wrap:balance`로 두 줄 균형. 인용 `.walk-quote` 17px · 엔딩 `.walk-ending` 16.5px(행간 1.85, 엔딩 문장은 원문 그대로).
- **사진·영상 리듬**: 그림 아래 24px(영상 26px), 짝사진 간격 8px, 영상 최대 폭 320px(PC 340px), 캡션 12px `text-wrap:balance`.
- **1호 글 본문**: 한 문단 3~4줄을 넘기지 않도록 호흡을 끊어 17문단으로 정리(띄어쓰기·표현 다듬음, 사용자가 직접 쓴 엔딩 문장과 `origin:'nr_core'`·뒤로가기/로고 이동은 그대로).
- 게시글 상세 모달 `.modal-body p` 14.2px·행간 1.8, 글쓰기 `.field textarea` 15px·행간 1.75도 같은 기준입니다.

## 부록 B. 기능·동작 상세 (기존 README 보존)

### B.1 숨은 표식 `origin: 'nr_core'` — 우리 글 구분 (2026-12-17 추가)

- `data.js`의 **우리 콘텐츠 전부** — 1호 동네 산책(`D.walk`), 오늘의 나루터 카드(`D.cards` 4장), 시드 글(`D.posts` 10개), 맛집지도 초안(`D.food` 6곳), 준비가이드(`D.guide` 7단계) — 의 데이터 객체마다 내부 식별 필드 **`origin: 'nr_core'`** 가 들어 있습니다.
- 화면(UI)에는 **절대 출력하지 않습니다**. `renderBoard / cardHtml / postHtml / foodHtml / renderGuide` 는 필요한 필드만 골라 그리므로 `origin` 이 DOM·문구에 새지 않습니다(검증: 라이브 화면 `document.body.innerText` 에 `nr_core` 없음).
- 향후 유저가 쓴 글(localStorage·Supabase)에는 이 필드가 없습니다. 구분은 `NARUTEO.isCore(item)` 또는 `item.origin === NARUTEO.CORE_ORIGIN` 으로 합니다. 관리자·운영 도구에서만 읽습니다.

### B.2 저장 구조 (localStorage → Supabase 교체 지점)

| 키 | 내용 |
|---|---|
| `naruteo.posts.v1` | 내가 쓴 글 배열 (id `u{timestamp}`, cat, title, body[], author, time, likes, comments[]) |
| `naruteo.comments.v1` | `{ postId: [{author, text, time}] }` |
| `naruteo.likes.v1` | `{ postId: true }` |
| `naruteo.nick.v1` | 마지막에 쓴 닉네임 |
| `naruteo.react.v1` | 5호 글 반응 버튼 선택값 `{ v:1, mine:{ 'walk5:thumbs':1, … } }` (테스트 · 기기 안에만 저장) |
| `narouter:gate` | 게이트 통과 토큰(= 허용 해시). 게이트 해제 시 `gate.js`가 사용 |

`app.js` 의 `store` 객체와 `allPosts() / commentsOf() / likeCount()` 만 바꾸면 화면 코드는 그대로 서버 게시판으로 옮길 수 있습니다.

### B.3 독자 반응 버튼 (2026-12-18 테스트 버전 · 5호 글 전용)

- 파일: `assets/walk-reactions.css` · `assets/walk-reactions.js` (index.html · walk/5/index.html 에서 `?v=20261218-2` 로 불러옴)
- **5호(`#walkArticle5`, `data-article="walk5"`) 안에서만** 만들어진다. 대문에서는 5호를 펼칠 때까지 DOM도 만들지 않고(MutationObserver), 1~4호에는 아예 붙지 않는다.
- 버튼 4종: **따봉!(thumbs) · 빵 터졌어요(laugh) · 가볼래요(visit) · 다음 편 기대(next)** — OS 이모지가 아니라 직접 그린 입체 SVG.
- **상단 요약 배지(`.nr-react-summary`)** — 본문 위 `🔗 이 글 공유하기` 바로 옆, 1개 이상 눌린 반응만 미니 SVG 아이콘 + 숫자 알약으로 나란히. 0개면 통째로 숨기고, 하단 버튼을 누르거나 취소하면 새로고침 없이 즉시 숫자가 바뀌며 그 칩이 살짝 튄다. 미니 아이콘은 15px에서 뭉개지지 않도록 그라데이션 없는 단색 실루엣으로 따로 그렸다(defs id 충돌 없음). 칩은 누를 수 없고 배지 전체가 하나의 버튼이며(탭하면 하단 반응 영역으로 부드럽게 이동, 공유 버튼 클릭과 겹치지 않게 stopPropagation), 스크린리더에는 "이 글 반응 요약 — 따봉! 1개, … 누르면 반응 버튼으로 이동" 으로 읽힌다.
- 누르면 그 아이콘이 `perspective` + `translate3d`/`scale`/`rotate3d` 키프레임으로 화면 앞으로 튀어나왔다가(총 0.66초) 글로우 링·파티클과 함께 제자리에 착 안착한다. `prefers-reduced-motion` 이면 애니메이션 없이 상태만 바뀐다.
- **집계 저장은 아직 기기 안(localStorage)뿐** — 서버 집계는 Supabase 테이블이 필요하다. 붙일 때는 `walk-reactions.js` 의 `BASE`(서버 집계값) · `readState/writeState` 만 바꾸면 화면 코드는 그대로 쓴다. 화면에도 "테스트 버전 · 지금은 이 기기에만 기록돼요"라고 적어 두었다.
- 검증: `python3 tools/verify-react-walk5.py local` (또는 `live`) — 390px 모바일에서 버튼 4개·3D 팝업·카운트·토글·1~4호 미노출·#walk5 딥링크를 확인하고 `downloads/naruteo-react-*/` 에 스크린샷을 남긴다.
- 상단 요약 배지 검증: `python3 tools/verify-summary-walk5.py local` (또는 `live`) — 390px·360px에서 0개 숨김 · 즉시 반영 · 새로고침 유지 · 배지 탭 이동 · 1~4호 미노출 · 가로 넘침 0 을 확인하고 `downloads/naruteo-summary-*/` 에 상단 스크린샷을 남긴다.

### B.4 홈 배사공 해돋이 인트로 (2026-12-19 추가 · 2026-12-20 매 방문 재생)

- **홈(`/`) 매 방문 재생** 2.3초 SVG 인트로(2026-12-20 이정석 님 지시 — 예전에는 첫 방문 1회만) — 영상 파일 없이 대문(`hero.svg`)의 하늘·산 3겹·강·부두·배사공을 코드로 움직이고 `나루TR` 로고(`assets/narutr-watermark-navy.png`)가 산 능선 뒤에서 해처럼 솟아오른다. 완료 시 오버레이가 `scale(1)`→`scale(0.84)`로 쑤욱 줄어드는 `쑤욱 열림(줌아웃)` 퇴장(`opacity` 0.34s · `transform` 0.38s, `transform-origin: center 52%`) 뒤 `display:none`으로 정리된다. transform은 오버레이에만 적용하고 종료 시 완전히 지워 sticky 헤더·fixed 하단 탭바에 남지 않는다. 서사 문구는 없다(추후 논의).
- 파일: `assets/intro.css` · `assets/intro.js` (`?v=20261220-1`) — `index.html`(홈)에만 있고 `/walk/1~5/` 정적 페이지에는 없다. 오버레이 마크업은 `tools/build-intro.py`가 `index.html`의 `INTRO:HEAD`·`INTRO:OVERLAY` 표식 사이에 멱등하게 주입한다.
- **매 방문 재생**: 예전 `localStorage` 키 `narouter_intro_seen_v1`(1회만 보기)은 2026-12-20 제거 — 다시 방문해도 홈이면 매번 재생된다.
- **모션 줄이기**: `prefers-reduced-motion: reduce`이면 `<head>`의 초소형 인라인 스크립트가 첫 페인트 전에 `html.skip-intro`를 붙여 오버레이를 `display:none`으로 유지한다.
- **잠금 게이트와의 순서**: 잠금 중에는 `GATE:HEAD`가 `html.skip-intro`를 붙여 인트로를 막는다(게이트 뒤에서 낭비 재생 없음). 게이트를 풀면 `gate.js`가 `skip-intro`를 떼고 `intro.js`를 다시 실행해 해돋이를 바로 보여 준다. 이미 통과한 방문(토큰 저장)이면 페이지가 바로 이 인트로부터 시작한다.
- **반응형 잘림 0%**: 세로는 `600×1000` 구도, 가로(aspect ≥ 1)는 `hero.svg` 원본 `1200×430` 구도로 전환하고 `intro.js`가 화면 비율에 맞춰 `viewBox`를 늘린다(390×844 · 360×640 · 768×1024 세로 / 1440×900 · 844×390 · 1920×1080 가로 검증).
- **종료**: `스킵` 버튼(44px+ · 우측 하단 safe-area 안쪽) · `ESC` · 오버레이 클릭 시 즉시 종료. 자연 종료(2300ms)는 쑤욱 열림(줌아웃) 전환 뒤 닫힌다. 재생 중 `html.intro-lock`으로 스크롤을 잠그고 종료 시 해제.
- 검증: `python3 tools/verify-intro-local.py`(로컬 8899 서버) · `python3 tools/verify-intro-live.py`(라이브, `downloads/narouter-intro-live-2026-12-19.png` 저장)

### B.5 🔒 임시 오픈 준비 PIN 잠금 게이트 (2026-12-20 추가)

- 오픈 베타 전까지 **`https://narouter.kr/` 대문·게시글(`/` · `/walk/1~5/`) 전체**를 PIN 게이트 뒤로 숨긴다. `one-cut` 등 다른 프로젝트는 건드리지 않는다.
- 파일: `assets/gate.css` (`?v=20261220-1`) · `assets/gate.js` (`?v=20261220-2`) — 외부 의존성 0. 색은 미드나이트 네이비 `#0E1525` · 아이보리 `#F7F5F0` · Pickle Yellow `#FFE042` 포인트.
- 각 페이지 `<head>`의 `GATE:HEAD` 블록이 ① 인라인 스타일·스크립트로 첫 페인트 전에 `html.gate-locked`(+ `skip-intro`)를 붙여 본문을 숨기고(0ms FOUC) ② `/assets/gate.css` · `/assets/gate.js`를 불러온다.
- **비밀번호(평문 PIN)는 어디에도 저장하지 않는다** — 미리 계산한 SHA-256 해시(16진 64자)만 `gate.js`·`GATE:HEAD`에 있고, 입력값은 `crypto.subtle.digest('SHA-256')`으로 해시해 대조한다. `crypto.subtle`이 없는 브라우저는 안내 문구를 보여 준다(크래시 없음).
- **해시 교체(2026-12-20)**: PIN 변경 시 `assets/gate.js`의 `GATE_HASH`, `index.html`·`walk/1~5/index.html`의 `GATE:HEAD`, `tools/build-static-walks.py`·`tools/verify-gate-live.py`의 해시를 함께 바꾸고 `gate.js?v=`를 올린다. 이미 통과한 기기의 `localStorage 'narouter:gate'`에는 옛 해시가 남으므로 새 해시와 달라 다시 잠긴다.
- **동작**: 잠금 → `비공개 테스트 중입니다` / `입장 번호를 입력해 주세요` · 숫자 키패드(`inputmode=numeric`) · Enter 제출 · 보기/숨기기 · `입장하기`(Pickle Yellow) · 틀리면 흔들림 + `입장 번호가 맞지 않습니다` · 맞으면 `localStorage 'narouter:gate' = 해시` 저장 후 부드럽게 사라지며 페이지 공개(홈이면 해돋이 인트로 바로 재생).
- **해제(오픈 베타 때)**: 각 페이지의 `<!-- GATE:HEAD -->…<!-- /GATE:HEAD -->` 블록과 `assets/gate.css` · `assets/gate.js`를 지우면 원상복귀. 직전 복원점은 태그 **`safe-20261220-gate`** (`9879c1a`).
- 검증: `python3 tools/verify-gate-live.py` (라이브 390×844, `downloads/narouter-gate-locked.png` 저장)

### B.6 콘텐츠 기준 (기존 README)

- 준비 순서·보험·교육·추천인 코드 내용은 `research/rider-prep-sequence.md` (2026-12-15 조사, 2026-12 기준) 를 따랐습니다.
- **맛집지도 6곳은 운영자 초안(샘플)** 이며 실제 매장명은 라이더 제보로 채웁니다. 화면에 그렇게 표시했습니다.
- 수입·장비 가격은 공식 통계가 아니라 경험담·추정임을 본문에 밝혔습니다.
- 추천인 코드를 공개·홍보할 때는 경제적 이해관계 표시 한 줄이 필요합니다 (가이드 3단계 팁에 반영).

### B.7 바로가기 (2026-12-17 추가 · 같은 날 헤더 아이콘으로 이동)

- **헤더 우측 상단 아이콘 버튼**(`📍 양산` 칩 옆, 홈 화면 추가 글리프 · `aria-label="바로가기"`) → 앱 설치 경고창 없이 바탕화면 바로가기만 만드는 방법 안내(안드로이드 크롬 · 삼성 인터넷 · 아이폰 Safari · **PC 크롬·엣지 `⋮ → 전송, 저장 및 공유 → 바로가기 만들기` 또는 `Ctrl+D`**) + `주소 복사 (https://narouter.kr/)`.
- 대문 포스터·뗏목 배너에 있던 `+ 바로가기` 버튼은 헤더로 일원화하며 없앴습니다(모든 탭·상세 뷰에서 같은 자리).
- `manifest.json`의 `"display": "browser"` 유지 — 설치형 앱이 아니라서 Play Protect "앱 검사 권장" 경고창이 뜨지 않습니다.

### B.8 황금 단추 V2 반응 바 · 대문 6건 · 6호 사진 정돈 (2026-12-22 · `db07f06` · 복원점 `safe-20261222-golden-v2`=`589eaac`)

- **대문(`/portfolio/`) 6건**: ① 상단 소개 교체 — `우리 동네 이야기` / `우리가 미처 몰랐던 동네의 작은 이야기` / `익숙한 거리에도 새로운 이야기가 있습니다. 오늘도 우리 동네를 조금 더 가까이 들여다봅니다.` ② `지금 먼저 볼 글` → `나루터 추천 피드` ③ 6호(평산동 이동노동자 간이쉼터) 고정 슬롯 `핫이슈` 배지(점 코랄 `#D06A5D` 흰 글자) ④ 7호(희망양산 아동급식카드) 고정 슬롯 `히트` 배지(황금 `#E7C873` 네이비 글자) ⑤ `다른 글 보기` → `다른 소식 더보기` + `#EFEADF` 띠 위로 이동(추천 피드 → 다른 소식 더보기 → 제보 띠) ⑥ `#EFEADF` 띠 틀 재활용 → `나·루터 게시글 요청 · 동네 소식 제보` 박스 + `제보·요청 보내기`(`mailto:` 대문 연결). `portfolio.css?v=20261222-5` · 대문 규칙 전부 `body.pf-home` 스코프.
- **황금 단추 V2**: `portfolio/golden-buttons.css` · `portfolio/golden-buttons.js` (`?v=20261222-golden`)로 `/portfolio/1~8/index.html` 본문 하단(`walk-more` 앞)에 3종 반응 바 부착. 에셋은 `portfolio/assets/golden-buttons/icons/`(512×512 RGBA PNG 6)·`sounds/`(WAV 3). 문구는 미선택 `눌러보세요.` / 선택 `좋아요 감사합니다.` · `공감해 주셔서 감사합니다.` · `후속 기사, 꼭 챙겨 볼게요.`.
- **숫자는 가짜 예시 없음(0부터)**: 지금은 `localStorage` 안전 선배포 — 키 `narutr:reaction:v2:<postId>:<kind>`(값 `'1'`=선택), 켜짐 1·꺼짐 0. **추후 Supabase 실집계 연동 시 `golden-buttons.js` 맨 위 `ReactionAdapter` 객체의 `read(postId, kind)` / `toggle(postId, kind, nextOn)` 두 함수만 교체**하면 화면 코드는 그대로 쓴다(서버 집계·중복 방지·취소·오류 복구는 그때 별도 구현).
- **효과음**: 기본 켜짐(수동 끄기 토글 유지) + `효과음 켜기` 토글(상태 저장 `narutr:reaction:v2:sound` · 끄면 `'0'` 저장으로 꺼짐 유지 · 켜면 `'1'` 저장). 선택 시 해당 WAV(`like-tok.wav` · `empathy-ttiring.wav` · `followup-ppyorong.wav`) 1개 재생 · 취소 시 무음 · 이전 소리는 `pause()` + `currentTime=0`으로 중첩 방지 · 모바일 자동재생 거부(reject)는 조용히 삼킴.
- **레이아웃/모션**: 360px 3열 · 카드 높이 고정 150px(감사 문구 2줄도 들썩임 0px) · 44px 아이콘 · 카드 전체 44px 이상 터치 영역 · 선택 475ms 3D 전진+반동(쑤욱 확정안)/해제 230ms · `prefers-reduced-motion` 존중 · 체크 `✓`는 CSS 우측 상단 오버레이.
- **6호 현장 사진 정돈(추가 지시)**: 원본 JPG는 그대로 두고 `portfolio/6/index.html`만 표시 비율 변경 — 01 도로명주소판 = 16/10 히어로(`max-height:220px`), 02~04 = 2열 그리드(`gap:8px` · 4/3 `object-fit:cover` · 마지막 홀수는 두 칸 전체), 05·06 = 같은 4/3 단장(`max-height:260px`). 사진을 누르면 원본 JPG를 새 탭에서 크게 볼 수 있다(`target="_blank" rel="noopener"`). 클래스 `.pf-photo-*`는 6호 문서에만 있어 1~5·7·8호 무영향.
- **검증**: `python3 tools/verify-golden-v2.py local` / `live` — 190항목 PASS(보호 구역 SHA-256 무변경 · 9쪽 Cloudflare 9/9 · 대문 6건 · 3종 토글·높이 0px 차이·새로고침 유지·효과음 동작·reduced-motion · 6호 사진 정돈). 라이브 스크린샷 `downloads/golden-v2-home-360.png` · `golden-v2-home-full-360.png` · `golden-v2-home-1280.png` · `golden-v2-reaction-360.png` · `golden-v2-walk6-photos-360.png`.

### B.9 황금 단추 V2 Supabase 실시간 긍정 반응 연동 (2026-12-22 · `a599ad7` · 복원점 `safe-20261222-supabase-reactions`=`26a74c0`)

- **무엇**: `/portfolio/1~8/` 글 하단 황금 단추 V2 반응 바의 전체 숫자를 기기 저장(`localStorage`)에서 **Supabase 실시간 집계**로 전환. 공개 읽기 테이블 `public.narutr_reactions`(`post_id` · `kind` · `count`, 개인정보 0건 · RLS 공개 SELECT만 허용) + 원자적 증감 RPC `public.narutr_reaction_toggle(p_post_id, p_kind, p_delta)`(+1/-1 · `greatest(0, count + delta)` · 반환값은 새 정수 count · 항상 >= 0). 직접 INSERT/UPDATE/DELETE는 RLS로 차단되어 RPC로만 변경된다. SQL 원문은 작업문서 `documents/narutr-reactions-setup.sql`(저장소 밖) · 프로젝트 URL·publishable(anon) 공개 키는 `portfolio/golden-buttons.js` 상단 `SB_URL`·`SB_KEY` 상수에 있음(**README에는 원문 미기재**).
- **동작**:
  - 페이지 진입: `GET /rest/v1/narutr_reactions?post_id=eq.<postId>&select=kind,count` 1회로 3종 전체 숫자를 받아 표시. 실패하면 콘솔 에러 없이 `localStorage` 값 그대로 조용히 폴백(UX 막지 않음).
  - 버튼 클릭: 즉시 낙관적 UI(+1/-1 · 모션 · 효과음) → `POST /rest/v1/rpc/narutr_reaction_toggle` body `{"p_post_id":"<postId>","p_kind":"like|empathy|followup","p_delta":1|-1}` → 서버가 돌려준 실제 count 로 확정. 실패하면 숫자·선택 상태를 원복하고 반응 바 아래 문구를 3.2초간 `지금은 연결이 잠시 느려요. 잠시 후 다시 눌러 주세요.`로 바꿨다가 되돌린다(콘솔 에러 없음).
  - 연타 방지: 같은 버튼 요청 진행 중(`inFlight`)은 중복 클릭 무시. 요청 타임아웃 8초(`AbortController`). 내가 이미 누른 버튼은 늦게 도착한 초기 조회 값으로 덮지 않는다(`touched`).
  - 내 선택 여부(`selected`)는 기존 `localStorage` 키 `narutr:reaction:v2:<postId>:<kind>`(값 `'1'`) 그대로 · 효과음 설정 `narutr:reaction:v2:sound` 그대로. (RPC 성공 시에만 저장, 실패 시 미변경)
- **문구·캐시**: `portfolio/1~8/index.html` 스크립트 `?v=20261222-sb` · 하단 안내 1줄 `지금은 이 기기에만 기록돼요.` → **`모두의 응원이 실시간으로 모여요.`** (CSS `?v=20261222-golden` 유지 · 그 외 마크업·보호 구역 무변경). 반응 바 주석 1줄도 상태에 맞게 갱신.
- **검증**: `tools/verify-supabase-reactions.py local` / `live` — **로컬 210/210 PASS · 라이브 178/178 PASS (FAIL 0)**.
  - **A·B 교차 브라우저 실측(라이브)**: A(새 컨텍스트) `/portfolio/6/` 좋아요 클릭(즉시 0→1) → RPC 응답 1 → B(**빈 localStorage** 새 브라우저 컨텍스트) 접속 시 **1 표시**(전체 합산 증명, B 는 미선택) → A 취소(즉시 1→0) → RPC 응답 0 → B 새로고침 0 → DB `post_id=6 kind=like count=0` 원복 · `empathy`·`followup` 도 0→1→0 왕복 · 최종 DB 모든 행 count 0.
  - 공통: `?v=20261222-sb` 1~8호 · 안내 문구 1~8호 · 360×800 가로 넘침 0 · 콘솔/페이지 에러 0 · 실시간 GET 200 + apikey·Authorization 헤더 · 보호 구역 SHA-256 무변경 11/11 · 포트폴리오 9쪽 보호 `<head>` 스니펫 무변경 · Cloudflare 9/9.
  - 로컬 전용: RPC 실패(잘못된 JSON·HTTP 500) 원복 + 안내 문구 · 초기 GET 실패 시 `localStorage` 폴백 · 3연타 → RPC 1회만(1) · 효과음 토글 저장·선택 시만 재생·취소 무음 · `prefers-reduced-motion` 모션 0.
  - 라이브 스크린샷 `downloads/supabase-live-reaction-360.png`(360×800 · 좋아요 1 선택 상태 · `모두의 응원이 실시간으로 모여요.`).

## 부록 C. 콘텐츠·편집 상세 (1~5호)

### C.1 2호 동네 산책 (2026-12-17 추가)

- `assets/posts/seochang-rabbit-2/` — 원경·중경은 상가 띠 아웃포커스 + 부분 페더 블러(전화번호·간판·인물 식별 불가), 클로즈업은 사용자 확정본 그대로.
- 생성 스크립트: `tools/blur-rabbit.py` · 라이브 검증: `tools/verify-live-390.py`(390×844), `tools/verify-live-edge.py`(로고 복귀·뒤로가기·검색).

### C.2 3호 동네 쉼표 · 레이아웃 수정 (2026-12-17 추가)

- **레이아웃**: 검색창 아래에 있던 5개 퀵 아이콘 줄을 없애고 히어로 포스터 안쪽으로 옮겼습니다 — PC(960px+)는 포스터 우측 상단 하늘 자리에 한 줄, 태블릿(600~959)은 문구 아래 오른쪽, 모바일은 대문 문구 아래 한 줄(문구와 겹치지 않는 흐름 배치). 남은 검색창↔포스터 여백도 당겨 12px로 정리했습니다.
- **3호 글**: `assets/posts/deokgye-mcd-3/` — 빈 2층 · 창가 자리 · 버거 클로즈업 · 감튀×딸기쉐이크 찍먹 · 창밖 여유(사진 5장, 1080×1440) + `window-flow.mp4`(원본 60.9초에서 7~17초 구간 10초만 · 720×1280 · 2.6MB · `+faststart` · 소리 없음) + `window-poster.jpg`.
- **개인정보 가림**: 창가 사진의 맞은편 '보일러·온수' 간판 전화번호는 부분 페더블러, 창밖 여유 사진은 창밖 전체를 사진 심도처럼 그라데이션 블러(차량 번호판·상가 배너 번호 식별 불가, 경계선 없음).
- 생성 스크립트: `tools/build-deokgye-mcd-3.py` · 미리보기: `tools/preview-local.py`, `preview-local2.py`, `preview-local3.py`.
- **PC 카드 배치**: 동네 산책 카드가 3장이 되며 오른쪽에 빈 칸이 남지 않게 3번째 카드가 한 줄을 다 쓰고 `전문 읽기`가 오른쪽 끝에 붙습니다(이후 4호에서 2×2로 정리).

### C.3 4호 다른 동네 나들이(경북 포항) · 공유하기 · 이어 보기 (2026-12-17 추가)

- **4호 글**: `assets/posts/pohang-fireworks-4/` — 원경 다리·난간(1080×1440) · 하트·에메랄드 불꽃 · 금빛 피날레 · 사람들 뒷모습(사진 4장) + `fireworks-11s.mp4`(720×1280 · 11초 · 2.9MB · H.264 crf 26 · `+faststart` · **현장 원음 AAC 96k 유지**) + `fireworks-poster.jpg`(2초 지점). 생성 스크립트: `tools/build-pohang-4.py`.
- **개인정보 가림**: 야간 관중은 대부분 뒷모습·실루엣이라 그대로 두고, 얼굴이 읽히는 두 곳만 원본에서 좁게 깃털 블러 — 마스크 쓴 옆얼굴(2번째 사진) · 모피 후드 쓴 사람의 귀·볼(4번째 사진). 표시 크기에서는 티가 나지 않습니다.
- **PC 카드 2×2**: 동네 산책 글이 1·2·3·4호 짝수 4개가 되어 3호 풀폭 예외 규칙을 없앴습니다. 1280×800에서 2행 2열(452×143 카드)로 정렬됩니다(5호 추가 후 현재는 5장).
- **🔗 이 글 공유하기**: 리더 본문 상단(메타 아래)과 하단(엔딩 박스 아래) 두 곳. 누르면 `https://narouter.kr/#walk1`~`#walk4`를 클립보드에 복사하고 토스트 `글 주소를 복사했어요! 카톡이나 카페에 바로 붙여넣으세요.`를 띄웁니다. PC·모바일 모두 클립보드 복사 + 토스트로 통일했습니다(모바일 공유 시트는 브라우저별 편차가 커 쓰지 않음).
- **딥링크 라우팅**: `#walk1`~`#walk4`로 들어오면 그 글이 바로 열립니다(초기 `history.replaceState`로 v state 부여 → 뒤로가기 한 번에 닫힘). 글을 열면 주소창 해시도 그 글 주소로 바뀌고, 닫으면 지워집니다. 페이지가 열린 채 해시만 바뀌는 경우도 `hashchange`에서 같은 글로 이동합니다.
- **다른 이야기 이어 보기**: 네 글 모두 공유 버튼 아래에 다른 3개 호 카드(썸네일·호수·제목)를 붙였고, 누르면 그 글로 이동하며 스크롤은 맨 위로 갑니다. 순서는 자기 다음 호부터(1호→2·3·4호, 3호→4·1·2호).
- **정리**: 1호 엔딩의 `다음 편 예고` 박스는 문구가 실제 다음 편(2호)과 맞지 않아 없앴습니다. 2호 대문 카드 썸네일은 정체 스포를 막기 위해 클로즈업에서 **원경(`rabbit-far.jpg`)** 으로 교체(본문 3번째 클로즈업 사진은 그대로).
- **모바일 대문 1줄**: 390px에서 `내 길과 사람을 잇는 고요한 공간`이 두 줄로 갈라지지 않게 제목을 `clamp(18px, 5.2vw, 26px)`로 맞추고(390px 실측 20.28px), 포스터 상하 패딩·퀵아이콘·하단 물결 높이를 당겨 대문 높이 393→308px, `동네 산책` 시작 539→446px. PC(1280) 히어로 높이·제목 줄수는 330px·2줄 그대로입니다.
- **히어로 정체성 문구**: `나(NA)와 길·안내자(ROUTER)가 만나, 동네의 작은 이야기와 사람을 잇는 쉼표까지, 함께 건너갑니다.` (og:description 동일)
- **배포**: `CNAME`(`narouter.kr`)를 `main`·`gh-pages` 양쪽에 유지하고 `main`을 그대로 `gh-pages`로 푸시합니다. 검증: `tools/verify-issue4-local.py`(로컬 390·1280), `tools/verify-live-390.py`.

### C.4 1~4호 독자 시점·콘셉트별 재편집 (2026-12-17 추가)

사용자 요청: "내가 아니라 타인이 읽는 글" — 일기체("제가 ~했습니다")를 걷어내고 독자(동네 주민·방문자)가 흥미와 쓸모를 느끼는 시점으로, **호마다 다른 콘셉트**로 편집. 레이아웃·CSS·색·이미지·영상·사진 배치 순서는 그대로 두고 제목·부제·본문·캡션만 손댔습니다.

| 호 | 콘셉트 | 제목 |
| --- | --- | --- |
| 1호 덕계 산책·육교 | 동네 재발견 큐레이션 (독자 질문으로 열고 '코스'로 안내) | 차로만 지나치던 덕계 육교, 올라가 본 적 있으신가요? |
| 2호 서창 토끼 | 호기심 1초 훅 · 짧고 톡톡 튀는 숏스토리 (3초 관찰기) | 까악~! 서창 길가 화단에서 움직이는 하얀 솜뭉치의 정체는? |
| 3호 덕계 맥날 2층 | 생활 꿀팁 · 혼자 시간 스팟 가이드 (시간대/자리/체류 팁) | 덕계 평일 오후 2시, 2층 통창을 통째로 빌리는 법 |
| 4호 포항 불빛축제 | 출장 현실 썰 · 반전 리뷰 (숙박비 3배 → 인정) | 출장 숙박비 15만 원 ㄷㄷ… 그래도 인정한 포항의 밤 |

- **고친 곳**: 1~4호 대문 요약 카드(제목·부제·aria-label) · 상세 읽기 본문 문단 · 3호 소제목(`walk-h3`) 2개 · `data.js`의 `walk`~`walk4` 제목/부제/검색 키워드 · `app.js`의 `WALK_CARDS`(이어 보기 카드 제목).
- **지킨 것**: `origin: 'nr_core'` 그대로, 사진 13/3/5/4장과 영상 1/0/1/1개 구성 그대로, 2호 '두찜' 등 가게 상호 미노출, 없는 사실 추가 없음(3호 팁은 그날 확인된 한산함·2층 통창·20분 체류에서만 뽑음).
- **캐시 꼬리표**: `data.js?v=20261217-7` · `app.js?v=20261217-7`.
- **검증**: `tools/verify-reedit-local.py` — 390×844에서 대문 카드 제목 2줄·부제 1줄, 1~4호 딥링크(`#walk1`~`#walk4`) 열림, 콘솔/페이지 에러 0, 가로 넘침 0, 깨진 이미지 0.

### C.5 5호 진하 가출기 추가 (2026-12-17 추가)

사용자가 확정한 원문을 한 줄도 바꾸지 않고 그대로 실었습니다. 사진은 [사진1]~[사진9] 위치에 1:1로 배치했고, 레이아웃·CSS·색·1~4호 글은 손대지 않았습니다.

| 항목 | 내용 |
| --- | --- |
| 제목 | 남편이 가출을 했어요. |
| 부제·코스 | 진하해수욕장 캠핑장 → 출렁다리 → 대바위공원 |
| 호 표기 | 5호 진하 나들이 · 울산 진하 (`WALK_TAG`. `#walk5`) |
| 대문·이어보기 썸네일 | 자동텐트 야간 사진 `assets/posts/jinha-walk-5/thumb-auto-tent.jpg` (사용자 지정 원본) |

- **본문 사진 9장**(`assets/posts/jinha-walk-5/`): 1 `1-sand-backsu`(모래에 쓴 '난 백수 ㅜ') · 2 `2-seaside-deck`(바다 앞 1열 캠핑 데크) · 3 `3-sapiens`(바다 앞 《사피엔스》) · 4 `4-convenience-yasik`(편의점 야식 — '편의점 털음' 문단 뒤) · 5 `5-toilet-deck`(공중화장실 옆 나무 데크) · 6 `6-suspension-bridge`(진하 출렁다리) · 7 `7-daebawi-lawn`(대바위공원 잔디·벤치) · 8 `8-stone-steps`(해안 돌계단+맨발) · 9 `9-east-sea-rocks`(맑은 바다와 바위).
- **사진 고르기**: 처음 전달받은 파일명 목록과 실제 사진 내용이 어긋나 있어, 설명과 맞는 원본을 내용 기준으로 다시 골랐습니다. 타인 텐트는 쓰지 않았습니다.
- **개인정보**: 얼굴·번호판 없음. 자동텐트 야간 사진의 먼 지나가는 사람 뒷모습은 식별 불가 수준, 《사피엔스》 하단은 책의 도서관 바코드 스티커.
- **연결 손질**: `app.js`의 `WALK_TAG`·`WALK_IDS`·`WALK_CARDS`·검색 히트·딥링크 정규식(`#walk[1-5]`)에 5호를 넣고, `data.js`에 `walk5`(제목·부제·검색 키워드, `origin: 'nr_core'`)를 추가했습니다.
- **캐시 꼬리표**: `data.js?v=20261217-8` · `app.js?v=20261217-8`.
- **검증**: `tools/verify-walk5-local.py` — 390×844에서 대문 카드 5장, `#walk5` 딥링크·카드 클릭 열림, 본문 문단·사진 9장(깨짐 0), 공유 버튼이 `https://narouter.kr/#walk5` 복사 + 토스트, 이어보기 카드 4장, 1~4호 회귀 정상, 콘솔/페이지 에러 0, 가로 넘침 0.

---

*이 README는 2026-12-21 `[코드명: 에피타이져]` 수칙에 따라 복원점 `safe-20261221-readme`(`1d45b5f`) 생성 후 기존 README 내용을 전부 보존하며 재구성했습니다. 코드 파일은 변경하지 않았습니다.*
