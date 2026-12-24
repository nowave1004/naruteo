#!/usr/bin/env python3
"""나·루터 공개 포트폴리오 4단계 검증 — 6·7·8호 미세 교정 15건(①~⑮) 반영 확인 (2026-12-22)

사용:
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-portfolio4.py local
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-portfolio4.py live

· 360×800(주 기준) · 390×844 · 1280×800 Playwright Chromium
· 페이지마다 콘솔 에러 0 · 페이지 에러 0 · 4xx/5xx 0 · 가로/텍스트 넘침 0 · 이미지 로드 · lazy 끝까지 스크롤
· 6·7·8호: 금지·제거 문자열 0 (배달 가방 · 편해요 · 아이가 가기 전 · 미확인이에요 · 세부 메뉴 미확인 ·
  현 메뉴 미확인 · 확인한 공식 출처 · 2026.12.21 · 운영 ‘X’ · 취약층 · 숨길 일 · 트리마제 · 미확인 · 정리해 보니 등)
· 6호 ①: 지나다 궁금해서 들러 본 골목 + 무인 QR 3단계·사진 6장·한눈에 보기 7행 회귀
· 7호 ③④⑤⑥⑦⑧⑨⑩: 새 콜아웃 헤더(챙겨 두면 좋을 것 먼저 알려 드립니다. / 교체 안내 배지 1개 / 기존 카드 사용은 12/31 23:59까지입니다. …)
  + 육하원칙 6행 + details 4개(기본 닫힘) 클릭 열기/닫기 + 가게 30곳 + 출처 7개 + 새 엔딩
· 8호 ⑪⑫⑬⑮: 새 제목·훅·리드·지역아동센터 7곳 명칭·2027년 1월 이후 운영 문구 + 한눈에 보기 6행·센터 7곳·출처 6개
· /portfolio/: 카드 8장·8호 카드 제목 교체·칩 6종(전체8/산책2/쉼표1/나들이2/공공1/생활2)·카드 제목 잘림 0
· 전 페이지: / 로 가는 링크 0 · 로고·← 는 /portfolio/ · portfolio.css?v=20261222-2
· 스크린샷: 로컬 → downloads/portfolio4-*.png, 라이브 → downloads/portfolio4-live-*.png
  (라이브 필수 4장: portfolio4-live-walk6-360 · walk7-360 · walk7-ending-360 · walk8-360)
"""
import functools
import os
import re
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = '/workspace/downloads'
PORT = 8899
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
PREFIX = 'portfolio4' if MODE == 'local' else 'portfolio4-live'
PAGES = ['/portfolio/', '/portfolio/6/', '/portfolio/7/', '/portfolio/8/']
BANNED = [
    '배달 가방', '편해요', '아이가 가기 전', '미확인이에요', '세부 메뉴 미확인', '현 메뉴 미확인',
    '확인한 공식 출처 · 2026.12.21', '운영 ‘X’', '취약층', '숨길 일', '트리마제',
    '미확인', '확인되지 않', '확인 못 함', '정리해 보니', '방학에 아이 맡길 곳',
]
ALL_TITLES = {
    '6': '문이 잠긴 줄 알았어요 — 평산동 이동노동자 간이쉼터',
    '7': '희망양산 아동급식카드, 새해 전에 재발급받으세요',
    '8': '아이는 최고의 방학, 부모님은 근심 걱정의 시간',
}
NEW8_FULL = '아이는 최고의 방학, 부모님은 근심 걱정의 시간 — 우리 아이 돌봄 정보 찾고 계신가요?'

results = []


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def start_server():
    handler = functools.partial(Quiet, directory=ROOT)
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)), flush=True)


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 narouter-verify'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', errors='replace')


OVERFLOW_JS = """() => {
  const out = [];
  const vw = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > vw) out.push('doc scrollWidth ' + document.documentElement.scrollWidth + ' > ' + vw);
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed') return;
      out.push('outside viewport: ' + el.tagName + '.' + el.className + ' left=' + Math.round(r.left) + ' right=' + Math.round(r.right));
    }
    if (el.scrollWidth > el.clientWidth + 2 && el.children.length === 0 && el.textContent.trim().length) {
      out.push('text overflow: ' + el.tagName + '.' + el.className + ' ' + el.scrollWidth + '>' + el.clientWidth);
    }
  });
  return out.slice(0, 20);
}"""


def scroll_all(pg, has_reader):
    for _ in range(90):
        if has_reader:
            done = pg.evaluate("""() => { const b=document.getElementById('readerScroll'); const before=b.scrollTop; b.scrollTop = before + 500; return b.scrollTop === before || b.scrollTop + b.clientHeight >= b.scrollHeight - 1; }""")
        else:
            done = pg.evaluate("""() => { const before=window.scrollY; window.scrollTo(0, before + 600); return window.scrollY === before || innerHeight + window.scrollY >= document.body.scrollHeight - 1; }""")
        pg.wait_for_timeout(80)
        if done:
            break
    pg.wait_for_timeout(400)


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    if MODE == 'local':
        start_server()

    # 1) 원문 HTML 금지어·링크 검사
    htmls = {}
    for path in PAGES + [f'/portfolio/{n}/' for n in range(1, 9)]:
        htmls[path] = fetch(BASE + path)
    for path in PAGES:
        hits = [w for w in BANNED if w in htmls[path]]
        check(f'{MODE} {path}: 금지·제거 문자열 0', not hits, hits)
        a_hrefs = re.findall(r'<a\b[^>]*\bhref="([^"]*)"', htmls[path])
        root_links = [h for h in a_hrefs if h in ('/', 'https://narouter.kr/', 'https://narouter.kr')]
        check(f'{MODE} {path}: "/" 로 가는 링크 0', not root_links, root_links)
        check(f'{MODE} {path}: 나루TR 텍스트 존재', '나루TR' in htmls[path])
        check(f'{MODE} {path}: portfolio.css?v=20261222-2', 'portfolio.css?v=20261222-2' in htmls[path])
    for n in range(1, 9):
        p = f'/portfolio/{n}/'
        h = htmls[p]
        back = re.findall(r'class="reader-back"[^>]*href="([^"]*)"', h) + re.findall(r'href="([^"]*)"[^>]*class="reader-back"', h)
        brand = re.findall(r'href="([^"]*)"[^>]*class="reader-brand"', h) + re.findall(r'class="reader-brand"[^>]*href="([^"]*)"', h)
        check(f'{MODE} {p}: ← {back[:1]} · 로고 {brand[:1]} → /portfolio/', back and back[0] == '/portfolio/' and brand and brand[0] == '/portfolio/', (back[:1], brand[:1]))
        check(f'{MODE} {p}: portfolio.css?v=20261222-2', 'portfolio.css?v=20261222-2' in h)

    # 2) 6·7·8호 15건 반영 + 3단계 회귀 검사 (원문)
    h6 = htmls['/portfolio/6/']
    check(f'{MODE} 6호 ①: 지나다 궁금해서 들러 본 골목', '지나다 궁금해서 들러 본 골목, 삼일빌딩 2층의 파란 글씨.' in h6 and '배달 가방' not in h6)
    check(f'{MODE} 6호 ②: 편해요 0 · 자연 표현', '함께 쓰는 곳이라, 짧고 조용히 쉬어 가면 좋겠더라고요.' in h6 and '편해요' not in h6)
    check(f'{MODE} 6호 ⑧: 확인 안내 1줄 정리', '※ 2026.12.21 기준입니다. 출입·운영 방식은 바뀔 수 있으니 방문 전에 전화로 확인해 두시면 헛걸음 없습니다.' in h6)
    check(f'{MODE} 6호 ⑭: 정보 안내 말끝 정리', all(s in h6 for s in ['이동노동자라면 누구나 가입할 수 있습니다.', '고용노동부·양산시가 조성하고 운영합니다.', '모두의 휴식 공간입니다.']))
    pos_hook = h6.find('문 닫힌 줄 알고 돌아선 적 있으신가요?')
    pos_qr = h6.find('문이 잠긴 게 아니라, 무인 QR입니다')
    pos_img = h6.find('<img src="/assets/posts/shelter-pyeongsan-6/01-address-plate.jpg"')
    check(f'{MODE} 6호(3단계 회귀): 훅 → 무인 QR → 첫 사진 순서', -1 < pos_hook < pos_qr < pos_img, (pos_hook, pos_qr, pos_img))
    check(f'{MODE} 6호(3단계 회귀): 스포체크 3단계 문구', all(s in h6 for s in ['‘스포체크’ 앱 설치', '‘양산시 이동노동자 쉼터’ 회원가입', '문 옆 리더기 센서에 앱 QR코드 스캔']))
    check(f'{MODE} 6호(3단계 회귀): 사진 6장·캡션 6개', h6.count('walk-fig--single') == 6 and h6.count('class="pf-cap"') == 6, (h6.count('walk-fig--single'), h6.count('class="pf-cap"')))
    check(f'{MODE} 6호(3단계 회귀): 문 바깥/유리 너머 문구', '간판만 보던 그곳에 올라갔는데, 문이 잠겨 있었습니다. 그래서 문 바깥에서, 유리 너머로 안쪽만 담아 왔습니다.' in h6)
    check(f'{MODE} 6호(3단계 회귀): 확인일 문밖에서 유리 너머로', '2026.12.21 현장 방문 · 안내판 사진 확인 · 내부는 문밖에서 유리 너머로 확인' in h6)
    check(f'{MODE} 6호(3단계 회귀): 아까운 점 하나 제목', '아까운 점 하나 — 아직 아는 분이 많지 않더라고요' in h6)
    check(f'{MODE} 6호(3단계 회귀): 한눈에 보기 7행', h6.count('<div class="pf-fact">') == 7, h6.count('<div class="pf-fact">'))
    check(f'{MODE} 6호(3단계 회귀): 이용 후기편 마무리', "다음 ‘이용 후기편’도 기대해 주세요." in h6 and '다음엔 직접 앱을 등록하고 들어가 볼게요.' in h6)
    check(f'{MODE} 6호(3단계 회귀): 문의처 2번호 보존', '055-392-3303' in h6 and '055-388-3606' in h6)
    wm6 = h6.split('class="walk-more"')[1]
    check(f'{MODE} 6호 walk-more: 8호 새 제목·7/8/1 링크', all(f'href="/portfolio/{n}/"' in wm6 for n in [7, 8, 1]) and '아이는 최고의 방학, 부모님은 근심 걱정의 시간' in wm6 and '방학에 아이 맡길 곳' not in wm6)

    h7 = htmls['/portfolio/7/']
    check(f'{MODE} 7호 ③: 콜아웃 새 제목·부제', '챙겨 두면 좋을 것 먼저 알려 드립니다.' in h7 and '기존 카드 사용은 12/31 23:59까지입니다.' in h7 and '왜 12월 31일인가요?' not in h7)
    check(f'{MODE} 7호 ④: 교체 안내 배지 1곳만', h7.count('class="pf-deadline"') == 1 and '>교체 안내<' in h7, h7.count('class="pf-deadline"'))
    check(f'{MODE} 7호 ③: 육하원칙 6행', h7.count('pf-yukha-row') == 6 and all(f'<dt>{k}</dt>' in h7 for k in ['누가', '언제', '어디서', '무엇을', '왜', '어떻게']), h7.count('pf-yukha-row'))
    check(f'{MODE} 7호 ⑤: 보호자 시점 안내', '미리 가게에 한 번 전화로 확인해 두시면 헛걸음 없습니다' in h7 and '아이가 가기 전' not in h7)
    check(f'{MODE} 7호 ⑥: 선한영향력가게 안내 문구', all(s in h7 for s in ['이번 확인은 ‘선한영향력가게 가게찾기’로 검색했지만, 자발적 나눔 가게도 있을 수 있어 모든 가게 정보는 찾지 못하였답니다. 추후 참여 가게는', '에서 직접 알아보실 수 있게 준비해 드릴게요.']))
    check(f'{MODE} 7호 ⑥: 예전 문단 제거', '추가 식사 나눔 업체는 이번 확인 범위에서 찾지 못했어요' not in h7)
    check(f'{MODE} 7호 ⑦: 30곳 도입 안내', '덕계·평산·서창·소주로 나눠 정리해 봤습니다.' in h7 and '변동될 수 있으니 아래 목록은 ‘참고사항’으로만 생각해 주시면 좋을 것 같습니다.' in h7)
    check(f'{MODE} 7호 ⑦/⑧: 30곳 공통 안내 정리', '양산시 표준데이터: 2026년 9월 9일 수정본 (원본 704행) 기준' in h7 and '방문 전 전화로 확인해 주시면 됩니다' in h7)
    check(f'{MODE} 7호 ⑧: details 4개', h7.count('<details class="pf-acc">') == 4, h7.count('<details class="pf-acc">'))
    blocks7 = re.findall(r'<details class="pf-acc">(.*?)</details>', h7, re.S)
    check(f'{MODE} 7호 ⑧: 가게 30곳', len(blocks7) == 4 and sum(b.count('<li><b>') for b in blocks7) == 30, [b.count('<li><b>') for b in blocks7])
    check(f'{MODE} 7호 ⑧: 정윤이네 same-address caution succinct', '(같은 주소 다른 상호 검색 — 방문 전 확인 필요)' in h7 and '같은 가게인지 확인이 필요합니다' not in h7)
    check(f'{MODE} 7호 ⑧: 항목별 미확인 꼬리표 0', all(s not in h7 for s in ['(현 메뉴 미확인)', '(세부 메뉴 미확인)', '전용 조회 URL·앱 미확인', '2027년 단가는 미확인', '영업·결제 미확인']))
    check(f'{MODE} 7호 ⑧: 섹션 마감 1줄', '※ 2026.12.21 공개 자료 기준입니다. 이번 확인 범위에서 확인된 후보만 담았고, 실제 영업·결제 여부는 변동될 수 있으니 참고사항으로 봐 주세요.' in h7)
    check(f'{MODE} 7호 ⑧: 1번 섹션 마감 1줄', '※ 2026.12.21 공개 자료 기준 · 변동 가능 · 참고사항. 내 아이가 대상인지는 행정복지센터에 문의하시면 됩니다.' in h7)
    check(f'{MODE} 7호 ⑦: 선한영향력가게 3곳', all(s in h7 for s in ['파스타하우스', '모리돈카츠 본점', '웅상온약국']))
    ending7 = '아쉽게도 이용 가능 가게가 생각보다 많지 않았지만, 점점 참여 가게가 많아질 것이라 믿습니다. 결국 홍보가 중요하더라고요. 마지막으로 익숙한 가게 상호들이 눈에 많이 띄더라고요. 동네 맛집부터 직접 방문해 본 가게들까지 기억이 남았다는 건, 아마도 지역 공헌까지 챙기시는 멋진 가게들이었다는 것 아닐까요?'
    check(f'{MODE} 7호 ⑨: 새 엔딩 원문', ending7 in h7 and '정리해 보니' not in h7 and '사장님들이 진짜 좋은 분들이 대부분이더라고요' not in h7)
    check(f'{MODE} 7호 ⑩: 작성 참고 출처', '>작성 참고 출처<' in h7 and '확인한 공식 출처' not in h7 and '2026.12.21</p>' not in h7.split('pf-sources')[1].split('</div>')[0])
    src7 = h7.split('class="pf-sources"')[1].split('</div>')[0]
    check(f'{MODE} 7호 ⑩: 공식 출처 7개', src7.count('<li>') == 7, src7.count('<li>'))
    check(f'{MODE} 7호 ⑩: 하단 날짜 1회 마감', h7.count('※ 2026.12.21 확인 기준입니다.') == 1 and '나루TR은 신청·대리 접수를 하지 않습니다.' in h7)
    check(f'{MODE} 7호 ⑭: 안내 말끝 정리', all(s in h7 for s in ['이월되지 않습니다', '실제 판정은 담당기관에서 합니다']))
    check(f'{MODE} 7호(3단계 회귀): 7/8호 내용 없음', all(w not in h7 for w in ['트리마제', '틈새돌봄', '청어람', '한끼']))
    wm7 = h7.split('class="walk-more"')[1]
    check(f'{MODE} 7호 walk-more: 8/6/1 + 8호 새 제목', all(f'href="/portfolio/{n}/"' in wm7 for n in [8, 6, 1]) and '아이는 최고의 방학, 부모님은 근심 걱정의 시간' in wm7 and '방학에 아이 맡길 곳' not in wm7)
    check(f'{MODE} 7호(3단계 회귀): og:image 새 커버', 'cover-mealcard.png' in h7)

    h8 = htmls['/portfolio/8/']
    check(f'{MODE} 8호 ⑪: h1 새 제목', '<h1 class="walk-title" id="walk8-title">아이는 최고의 방학, 부모님은 근심 걱정의 시간</h1>' in h8)
    check(f'{MODE} 8호 ⑪: 훅 질문', '<p class="pf-hook">우리 아이 돌봄 정보 찾고 계신가요?</p>' in h8)
    check(f'{MODE} 8호 ⑪: title/og/twitter/headline', all(NEW8_FULL in h8.split('</head>')[0] for _ in [0]) and h8.count(NEW8_FULL) >= 3 and f'<title>{NEW8_FULL} — 웅상권 겨울방학 틈새돌봄 7곳 — 나·루터 (나루TR) 공개 포트폴리오</title>' in h8 and f'"headline": "{NEW8_FULL}"' in h8)
    check(f'{MODE} 8호 ⑫: 리드 문구 교체', '<p>학부모라면 방학 낮 시간이 제일 막막하시죠.</p>' in h8 and '맞벌이·한부모 가정 초등 학부모라면' not in h8)
    check(f'{MODE} 8호 ⑬: 센터 명칭 명확화', '‘겨울방학 틈새돌봄’, 아래 ‘지역아동센터 7곳’에 직접 전화·접수하시면 됩니다.' in h8 and '센터에 직접 접수해요' not in h8)
    check(f'{MODE} 8호 ⑮: 2027년 1월 이후 운영 문구', '2027년 1월 이후 운영 · 정확한 일정과 남은 자리는 각 센터에 전화 문의가 필요합니다.' in h8 and '운영 ‘X’' not in h8 and '참여 ‘O’' not in h8)
    check(f'{MODE} 8호 ⑧/⑮: 12월 16일 기준·실시간 아님 문구', '12월 16일 계획상 신규 수용 가능 인원으로, 실시간 남은 자리와 다를 수 있습니다.' in h8 and '‘식사만’ 인원과 돌봄 인원은 합산하지 않았습니다.' in h8 and '덕계동은 이번 명단에 없었습니다.' in h8)
    check(f'{MODE} 8호 ⑧: 한사랑·밝은미래 번호 caveat', '자료별 전화번호 차이가 있어, 센터에 전화로 먼저 확인해 두시면 헛걸음 없습니다.' in h8)
    check(f'{MODE} 8호 ⑧: 그 밖에 정리', all(s in h8 for s in ['겨울 인원·비용·접수 여부는 문의 전화로 확인해 주시면 됩니다', '학교별 이번 겨울 모집·식사 시간·비용은 해당 학교에 문의해 주시면 됩니다', '이번 자료로 확인된 웅상권 방학 돌봄 참여센터는 위 7곳입니다']))
    check(f'{MODE} 8호 ⑩: 작성 참고 출처', '>작성 참고 출처<' in h8 and '확인한 공식 출처' not in h8)
    check(f'{MODE} 8호 ⑩: 하단 날짜 1회 마감', '※ 2026.12.21 확인 기준입니다.' in h8 and '나루TR은 신청·대리 접수를 하지 않습니다.' in h8)
    check(f'{MODE} 8호(3단계 회귀): 한눈에 보기 6행', h8.count('<div class="pf-fact">') == 6, h8.count('<div class="pf-fact">'))
    block8 = h8.split('<ul class="pf-shops">', 1)[1].split('</ul>', 1)[0]
    check(f'{MODE} 8호(3단계 회귀): 센터 7곳', block8.count('<li><b>') == 7, block8.count('<li><b>'))
    check(f'{MODE} 8호(3단계 회귀): 센터 이름 7곳', all(s in h8 for s in ['웅상지역아동센터', '서창지역아동센터', '한그루지역아동센터', '동양산홈스쿨지역아동센터', '한사랑지역아동센터', '밝은미래지역아동센터', '웅상중앙지역아동센터']))
    check(f'{MODE} 8호(3단계 회귀): 청어람 남부동 웅상권 아님', '남부동 양주로 94 청어람아파트 · 웅상권 아님' in h8)
    src8 = h8.split('class="pf-sources"')[1].split('</div>')[0]
    check(f'{MODE} 8호(3단계 회귀): 공식 출처 6개', src8.count('<li>') == 6, src8.count('<li>'))
    wm8 = h8.split('class="walk-more"')[1]
    check(f'{MODE} 8호 walk-more → 7/6/1', all(f'href="/portfolio/{n}/"' in wm8 for n in [7, 6, 1]))
    check(f'{MODE} 8호(3단계 회귀): canonical·나루TR·og', 'href="https://narouter.kr/portfolio/8/"' in h8 and 'og:image" content="https://narouter.kr/assets/posts/gapcare-8/cover-gapcare.png"' in h8)

    hi = htmls['/portfolio/']
    check(f'{MODE} index: 전체 8편 표기', '전체 8편' in hi and '전체 (8)' in hi)
    check(f'{MODE} index: 8호 카드 data-cat=life', 'href="/portfolio/8/" data-cat="life"' in hi)
    check(f'{MODE} index: 생활정보 (2)', '생활정보 (2)' in hi)
    check(f'{MODE} index: 8호 카드 새 제목', '<span class="walk-card-title">아이는 최고의 방학, 부모님은 근심 걱정의 시간</span>' in hi and '방학에 아이 맡길 곳' not in hi)
    check(f'{MODE} index: JSON-LD 8호 새 이름', '"name": "아이는 최고의 방학, 부모님은 근심 걱정의 시간"' in hi)
    check(f'{MODE} index: 8호 카드 aria-label 새 제목', 'aria-label="8호 생활정보 전문 읽기 — 아이는 최고의 방학, 부모님은 근심 걱정의 시간"' in hi)
    check(f'{MODE} index: 8호 카드 썸네일', 'cover-gapcare.png' in hi)

    # 3) 브라우저 검증
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        for w, h, dsf, mob in [(360, 800, 2, True), (390, 844, 2, True), (1280, 800, 1, False)]:
            ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf,
                                is_mobile=mob, has_touch=mob, locale='ko-KR')
            for path in PAGES:
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                pg.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
                pg.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
                pg.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
                pg.goto(BASE + path, wait_until='networkidle')
                pg.wait_for_timeout(300)
                has_reader = pg.evaluate("() => !!document.getElementById('readerScroll')")
                scroll_all(pg, has_reader)
                if has_reader:
                    pg.evaluate("() => document.getElementById('readerScroll').scrollTop = 0")
                else:
                    pg.evaluate("() => window.scrollTo(0,0)")
                pg.wait_for_timeout(300)
                tag = f'{MODE} {w} {path}'
                check(f'{tag}: 콘솔 에러 0', not logs['console'], logs['console'])
                check(f'{tag}: 페이지 에러 0', not logs['pageerror'], logs['pageerror'])
                check(f'{tag}: 4xx/5xx 0', not logs['bad'], logs['bad'])
                ov = pg.evaluate(OVERFLOW_JS)
                check(f'{tag}: 가로 넘침·텍스트 넘침 0', not ov, ov)
                imgs = pg.evaluate("() => [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
                check(f'{tag}: 이미지 로드', not imgs, imgs)
                a_root = pg.evaluate("() => [...document.querySelectorAll('a[href=\\\"/\\\"], a[href=\\\"https://narouter.kr/\\\"], a[href=\\\"https://narouter.kr\\\"]')].map(a => a.getAttribute('href'))")
                check(f'{tag}: 화면 내 "/" 링크 0', not a_root, a_root)

                if path == '/portfolio/':
                    info = pg.evaluate("""() => {
                      const a=document.querySelector('.pf-hero-art'); const r=a.getBoundingClientRect();
                      const chips=[...document.querySelectorAll('#pfChips .pf-chip')].map(c=>{const b=c.getBoundingClientRect();return {l:Math.round(b.left), t2:Math.round(b.top), w:Math.round(b.width)}});
                      const rows = {}; chips.forEach(c=>{rows[c.t2]=(rows[c.t2]||0)+1});
                      const c8=document.querySelector('.pf-card[href="/portfolio/8/"]'); const t8=c8.querySelector('.walk-card-title');
                      return {art:Math.round(r.height), rowCounts:Object.values(rows), rightMax:Math.max(...chips.map(c=>c.l+c.w)), cards:document.querySelectorAll('#pfList .pf-card').length,
                              t8: t8.textContent, t8clip: t8.scrollHeight > t8.clientHeight + 1, t8h: Math.round(t8.getBoundingClientRect().height)};
                    }""")
                    check(f'{tag}: 카드 8장', info['cards'] == 8, info['cards'])
                    check(f'{tag}: 8호 카드 제목 새것·잘림 없음', info['t8'] == '아이는 최고의 방학, 부모님은 근심 걱정의 시간' and not info['t8clip'] and info['t8h'] > 0, (info['t8'], info['t8clip'], info['t8h']))
                    check(f'{tag}: 칩 화면 안', info['rightMax'] <= w, info['rightMax'])
                    if w < 600:
                        check(f'{tag}: 칩 2열×3줄 균형', info['rowCounts'] == [2, 2, 2], info['rowCounts'])
                        check(f'{tag}: 히어로 아트 78px', info['art'] == 78, info['art'])
                    else:
                        check(f'{tag}: 칩 한 줄', info['rowCounts'] == [6], info['rowCounts'])
                        check(f'{tag}: 히어로 아트 132px', info['art'] == 132, info['art'])
                    for f, expect in [('walk', 2), ('pause', 1), ('trip', 2), ('public', 1), ('life', 2), ('all', 8)]:
                        pg.click(f'#pfChips .pf-chip[data-filter="{f}"]')
                        pg.wait_for_timeout(80)
                        shown = pg.evaluate("() => document.querySelectorAll('#pfList .pf-card:not([hidden])').length")
                        cnt = pg.inner_text('#pfCount')
                        check(f'{tag}: 필터 {f} → {expect}편', shown == expect and str(expect) in cnt, (shown, cnt))
                    pg.click('#pfChips .pf-chip[data-filter="all"]')
                    if (w, MODE) in [(360, 'local'), (360, 'live')] and MODE == 'local':
                        pg.evaluate("() => { const c=document.querySelector('.pf-card[href=\"/portfolio/8/\"]'); c.scrollIntoView({block:'center'}); }")
                        pg.wait_for_timeout(300)
                        pg.screenshot(path=f'{OUT}/{PREFIX}-index-card8-360.png')
                        pg.evaluate("() => window.scrollTo(0,0)")
                        pg.wait_for_timeout(150)

                if path == '/portfolio/7/':
                    n = pg.evaluate("() => document.querySelectorAll('details.pf-acc').length")
                    opened = pg.evaluate("() => [...document.querySelectorAll('details.pf-acc')].filter(d => d.open).length")
                    check(f'{tag}: details 4개·기본 닫힘', n == 4 and opened == 0, (n, opened))
                    pg.evaluate("() => document.querySelector('details.pf-acc').scrollIntoView({block:'center'})")
                    pg.wait_for_timeout(150)
                    pg.click('details.pf-acc summary')
                    pg.wait_for_timeout(250)
                    st = pg.evaluate("() => { const d=document.querySelector('details.pf-acc'); const r=d.getBoundingClientRect(); return {open:d.open, h:Math.round(r.height), items:d.querySelectorAll('.pf-shops li').length}; }")
                    check(f'{tag}: 첫 details 클릭 열림(7곳)', st['open'] and st['items'] == 7 and st['h'] > 200, st)
                    if (w, MODE) == (360, 'local'):
                        pg.screenshot(path=f'{OUT}/{PREFIX}-walk7-open-360.png')
                    pg.click('details.pf-acc summary')
                    pg.wait_for_timeout(200)
                    st2 = pg.evaluate("() => document.querySelector('details.pf-acc').open")
                    check(f'{tag}: 첫 details 다시 클릭 닫힘', st2 is False, st2)
                    # ③④ 콜아웃 헤더·마감 배지
                    call = pg.evaluate("""() => {
                      const t=document.querySelector('.pf-yukha-title'), l=document.querySelector('.pf-yukha-lead'), d=document.querySelector('.pf-deadline'), c=document.querySelector('.pf-yukha');
                      const tr=t.getBoundingClientRect(), lr=l.getBoundingClientRect(), dr=d.getBoundingClientRect(), cr=c.getBoundingClientRect();
                      const ts=getComputedStyle(t), ls=getComputedStyle(l), ds=getComputedStyle(d);
                      return {txt:t.textContent, lt:l.textContent, dtxt:d.textContent, dbadges:document.querySelectorAll('.pf-deadline').length,
                              tf:ts.fontSize, tc:ts.color, lf:ls.fontSize, df:ds.fontSize, dright:Math.round(dr.right), dleft:Math.round(dr.left), inCall: dr.top>=cr.top-1 && dr.bottom<=cr.bottom+1 && dr.left>=cr.left-1 && dr.right<=cr.right+1,
                              leadLines: Math.round(lr.height / parseFloat(ls.lineHeight))};
                    }""")
                    check(f'{tag}: 콜아웃 헤더·부제·배지 내용', call['txt'] == '챙겨 두면 좋을 것 먼저 알려 드립니다.' and call['lt'].startswith('교체 안내 기존 카드 사용은 12/31 23:59까지입니다. 급식 지원 자체가 끝나는 것은 아니며, 12/25~27 연휴로 방문 재발급은 12/28~31 중 주소지 행정복지센터 업무시간을 확인해 방문하세요.') and call['dtxt'] == '교체 안내' and call['dbadges'] == 1, call)
                    check(f'{tag}: 콜아웃 배지 콜아웃 안·화면 안', call['inCall'] and call['dright'] <= w and call['dleft'] >= 0, call)
                    check(f'{tag}: 콜아웃 타이포(라벨 11px 코랄·부제 17/18px · 여러 줄)', call['tf'] == '11px' and call['tc'] == 'rgb(217, 78, 65)' and call['lf'] == ('17px' if w < 600 else '18px') and call['leadLines'] >= 2, call)
                    pg.evaluate("() => document.getElementById('readerScroll').scrollTop = 0")
                    pg.wait_for_timeout(150)

                if path == '/portfolio/8/':
                    t8 = pg.evaluate("""() => {
                      const h1=document.getElementById('walk8-title'), hs=getComputedStyle(h1), hr=h1.getBoundingClientRect();
                      const hook=document.querySelector('.pf-hook'); const lead=document.querySelector('.walk-article > p');
                      const h4=document.querySelector('.walk-article h4.pf-h4');
                      return {h1:h1.textContent, h1lines: Math.round(hr.height / parseFloat(hs.lineHeight)), h1h: Math.round(hr.height), hook:hook.textContent, hookh: Math.round(hook.getBoundingClientRect().height), lead:lead.textContent, h4:h4.textContent, fs:hs.fontSize};
                    }""")
                    check(f'{tag}: 8호 h1 새 제목·360/390 2줄 균형', t8['h1'] == '아이는 최고의 방학, 부모님은 근심 걱정의 시간' and t8['h1lines'] <= 2 and t8['h1lines'] >= 1, t8)
                    check(f'{tag}: 8호 훅·리드·소제목', t8['hook'] == '우리 아이 돌봄 정보 찾고 계신가요?' and t8['lead'] == '학부모라면 방학 낮 시간이 제일 막막하시죠.' and t8['h4'] == '‘겨울방학 틈새돌봄’, 아래 ‘지역아동센터 7곳’에 직접 전화·접수하시면 됩니다.', t8)

                if (w, MODE) == (360, 'local'):
                    name = {'/portfolio/': 'index', '/portfolio/6/': 'walk6', '/portfolio/7/': 'walk7', '/portfolio/8/': 'walk8'}[path]
                    pg.screenshot(path=f'{OUT}/{PREFIX}-{name}-360.png')
                if (w, MODE) == (1280, 'local') and path == '/portfolio/':
                    pg.screenshot(path=f'{OUT}/{PREFIX}-index-pc.png')
                if w == 360 and MODE == 'live':
                    name = {'/portfolio/': 'index', '/portfolio/6/': 'walk6', '/portfolio/7/': 'walk7', '/portfolio/8/': 'walk8'}[path]
                    pg.screenshot(path=f'{OUT}/{PREFIX}-{name}-360.png')
                    if path == '/portfolio/7/':
                        pg.evaluate("() => { const e=document.querySelector('.walk-ending'); e.scrollIntoView({block:'center'}); }")
                        pg.wait_for_timeout(350)
                        pg.screenshot(path=f'{OUT}/{PREFIX}-walk7-ending-360.png')
                        pg.evaluate("() => document.getElementById('readerScroll').scrollTop = 0")
                        pg.wait_for_timeout(150)
                if (w, MODE) == (360, 'local') and path == '/portfolio/7/':
                    pg.evaluate("() => { const e=document.querySelector('.walk-ending'); e.scrollIntoView({block:'center'}); }")
                    pg.wait_for_timeout(350)
                    pg.screenshot(path=f'{OUT}/{PREFIX}-walk7-ending-360.png')
                    pg.evaluate("() => document.getElementById('readerScroll').scrollTop = 0")
                    pg.wait_for_timeout(150)
                if w == 1280 and MODE == 'live' and path == '/portfolio/':
                    pg.screenshot(path=f'{OUT}/{PREFIX}-index-pc.png')
                pg.close()
            ctx.close()
        b.close()

    fails = [n for n, ok in results if not ok]
    print('TOTAL', len(results), 'PASS', len(results) - len(fails), 'FAIL', len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
