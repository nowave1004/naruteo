# 나·루터 (NA+ROUTER)

내 길과 사람을 잇는 고요한 디지털 나루터 — 양산 라이더 커뮤니티 웹 1차 기초공사.

- 라이브: https://nowave1004.github.io/naruteo/
- 구성: 모바일 우선(Mobile-First) + PC 반응형 (max-width 960px, 홈 피드 모바일 2열 / PC 4열)

## 화면

| 탭 | 내용 |
|---|---|
| 🏠 홈 | 로고 + 실시간 검색 + 5개 퀵메뉴(준비순서·배달맛집·장비추천·알뜰신잡·시뮬레이터) + 브랜드 히어로 배너 + 큰 카드 4장(상세 모달) |
| 💬 동네이야기 | 뗏목 미니 배너 + 카테고리 칩 + ✏️ 글쓰기 + 🔥 뜨는 이야기 10개(글 상세·댓글·👍 공감) |
| 🍲 맛집지도 | 지역 필터(전체/덕계·평산/물금·증산) + 픽업 동선·주차·추천 메뉴 카드 |
| 🧭 준비가이드 | 배민커넥트·쿠팡이츠 7단계 카드 + 시뮬레이터 체험 버튼 + 근거 링크 |

## 파일

```
index.html      화면 구조 (헤더 · 4개 뷰 · 하단 탭바 · 공용 모달)
styles.css      디자인 시스템 (웜 스톤 #F7F6F2 / 딥 네이비 #1F2A44 / 테라 코랄 #D94E41)
data.js         카드·시드 글 10개·맛집 6곳·가이드 7단계·출처 링크
app.js          탭·검색·모달·공감·댓글·글쓰기 (localStorage)
assets/
  icon.svg        앱 아이콘 — 딥 네이비 굵은 안쪽 테두리 + 웜 스톤 여백 속 사공/나룻배
  hero.svg        홈 브랜드 배너 — 전통 나룻배 + 삿갓 쓴 사공 + 슬림 부두
  board-banner.svg 동네이야기 배너 — 통나무 뗏목 + 사공 + 슬림 부두
  card-*.jpg      rider-repo 사진 재사용 (준비 / 맛집 / 장비 / 시뮬레이터)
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

- 주소: https://nowave1004.github.io/naruteo/ (GitHub Pages, `built`)
- 이 저장소의 Pages 소스는 **`gh-pages` 브랜치 /** 입니다. Pickle의 GitHub 연결(App)은 저장소 생성·Pages 설정 변경 권한이 없어, `gh-pages` 브랜치를 만들어 Pages를 켰습니다. `main`과 내용이 같습니다.
- 수정할 때는 `main`과 `gh-pages` 두 브랜치에 함께 push 합니다:
  `git push origin main && git push origin main:gh-pages`
- 나중에 GitHub 설정(**Settings → Pages → Source: Deploy from a branch → `main` / (root)**)을 직접 바꾸면 `main`만 push해도 배포됩니다.

## 콘텐츠 기준

- 준비 순서·보험·교육·추천인 코드 내용은 `research/rider-prep-sequence.md` (2026-12-15 조사, 2026-12 기준) 를 따랐습니다.
- **맛집지도 6곳은 운영자 초안(샘플)** 이며 실제 매장명은 라이더 제보로 채웁니다. 화면에 그렇게 표시했습니다.
- 수입·장비 가격은 공식 통계가 아니라 경험담·추정임을 본문에 밝혔습니다.
- 추천인 코드를 공개·홍보할 때는 경제적 이해관계 표시 한 줄이 필요합니다 (가이드 3단계 팁에 반영).
