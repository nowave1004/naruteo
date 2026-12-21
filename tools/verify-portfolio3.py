#!/usr/bin/env python3
"""나·루터 공개 포트폴리오 3단계 검증 — /portfolio/ · /portfolio/6/ · /portfolio/7/ · /portfolio/8/ (2026-12-22)

사용:
  python3 tools/verify-portfolio3.py local   # 로컬 http.server(127.0.0.1:8899, work/naruteo 루트)
  python3 tools/verify-portfolio3.py live    # https://narouter.kr

· 360×800(주 기준) · 390×844 · 1280×800 Playwright Chromium
· 페이지마다 콘솔 에러 0 · 페이지 에러 0 · 4xx/5xx 0 · 가로/텍스트 넘침 0 · 이미지 로드 · lazy 끝까지 스크롤
· /portfolio/ : 카드 8장 · 전체 8편 · 칩 6종 카운트(전체8/산책2/쉼표1/나들이2/공공1/생활2) · 칩 360/390 2열×3줄 · 히어로 아트 78/132
· 6호 : 훅→무인 QR 3단계가 첫 사진보다 위 · 사진 6장·캡션 6개 · 한눈에 보기 7행 · '문을 지나 안으로 들어가니' 0 · '문밖에서 유리 너머로' 확인일
· 7호 : 육하원칙 6행 · 콜아웃 제목 '왜 12월 31일인가요?' · details 4개(기본 닫힘) 클릭 열기/닫기 · 가게 30곳 · 출처 7개
· 8호 : 한눈에 보기 6행 · 센터 7곳 · 출처 6개 · walk-more 7/6/1
· 전 페이지: / 로 가는 링크 0 · 로고·← 는 /portfolio/ · 금지어 0 · 나루TR 텍스트 존재
· 스크린샷: 로컬 → downloads/portfolio3-*.png, 라이브 → downloads/portfolio3-live-*.png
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
PREFIX = 'portfolio3' if MODE == 'local' else 'portfolio3-live'
PAGES = ['/portfolio/', '/portfolio/6/', '/portfolio/7/', '/portfolio/8/']
BANNED = ['트리마제', '한끼 방학돌봄', '취약층', '부끄럽', '숨길 일', '문을 지나 안으로 들어가니', 'notice-hankki']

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
    for _ in range(80):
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
    for path in PAGES + [f'/portfolio/{n}/' for n in range(1, 6)]:
        htmls[path] = fetch(BASE + path)
    for path in PAGES:
        hits = [w for w in BANNED if w in htmls[path]]
        check(f'{MODE} {path}: 금지어 0', not hits, hits)
        a_hrefs = re.findall(r'<a\b[^>]*\bhref="([^"]*)"', htmls[path])
        root_links = [h for h in a_hrefs if h in ('/', 'https://narouter.kr/', 'https://narouter.kr')]
        check(f'{MODE} {path}: "/" 로 가는 링크 0', not root_links, root_links)
        check(f'{MODE} {path}: 나루TR 텍스트 존재', '나루TR' in htmls[path])
    for n in range(1, 9):
        p = f'/portfolio/{n}/'
        h = htmls[p]
        back = re.findall(r'class="reader-back"[^>]*href="([^"]*)"', h) + re.findall(r'href="([^"]*)"[^>]*class="reader-back"', h)
        brand = re.findall(r'href="([^"]*)"[^>]*class="reader-brand"', h) + re.findall(r'class="reader-brand"[^>]*href="([^"]*)"', h)
        check(f'{MODE} {p}: ← {back[:1]} · 로고 {brand[:1]} → /portfolio/', back and back[0] == '/portfolio/' and brand and brand[0] == '/portfolio/', (back[:1], brand[:1]))

    # 2) 6·7·8 구조 검사 (원문)
    h6 = htmls['/portfolio/6/']
    pos_hook = h6.find('문 닫힌 줄 알고 돌아선 적 있으신가요?')
    pos_qr = h6.find('문이 잠긴 게 아니라, 무인 QR이에요')
    pos_img = h6.find('<img src="/assets/posts/shelter-pyeongsan-6/01-address-plate.jpg"')
    check(f'{MODE} 6호: 훅 → 무인 QR → 첫 사진 순서', -1 < pos_hook < pos_qr < pos_img, (pos_hook, pos_qr, pos_img))
    check(f'{MODE} 6호: 스포체크 3단계 문구', all(s in h6 for s in ['‘스포체크’ 앱 설치', '‘양산시 이동노동자 쉼터’ 회원가입', '문 옆 리더기 센서에 앱 QR코드 스캔']))
    check(f'{MODE} 6호: 사진 6장·캡션 6개', h6.count('walk-fig--single') == 6 and h6.count('class="pf-cap"') == 6, (h6.count('walk-fig--single'), h6.count('class="pf-cap"')))
    check(f'{MODE} 6호: 간판만 보던…문 바깥/유리 너머 문구', '간판만 보던 그곳에 올라갔는데, 문이 잠겨 있었어요. 그래서 문 바깥에서, 유리 너머로 안쪽만 담아 왔어요.' in h6)
    check(f'{MODE} 6호: 확인일 문밖에서 유리 너머로', '2026.12.21 현장 방문 · 안내판 사진 확인 · 내부는 문밖에서 유리 너머로 확인' in h6)
    check(f'{MODE} 6호: 아까운 점 하나 제목', '아까운 점 하나 — 아직 아는 분이 많지 않더라고요' in h6)
    check(f'{MODE} 6호: 한눈에 보기 7행', h6.count('<div class="pf-fact">') == 7, h6.count('<div class="pf-fact">'))
    check(f'{MODE} 6호: 이용 후기편 마무리', "다음 ‘이용 후기편’도 기대해 주세요." in h6 and '다음엔 직접 앱을 등록하고 들어가 볼게요.' in h6)
    check(f'{MODE} 6호: 문의처 2번호 보존', '055-392-3303' in h6 and '055-388-3606' in h6)

    h7 = htmls['/portfolio/7/']
    check(f'{MODE} 7호: 콜아웃 제목 왜 12월 31일인가요?', '왜 12월 31일인가요?' in h7 and '지금 먼저 확인해요' not in h7)
    check(f'{MODE} 7호: 육하원칙 6행', h7.count('pf-yukha-row') == 6 and all(f'<dt>{k}</dt>' in h7 for k in ['누가', '언제', '어디서', '무엇을', '왜', '어떻게']), h7.count('pf-yukha-row'))
    check(f'{MODE} 7호: details 4개', h7.count('<details class="pf-acc">') == 4, h7.count('<details class="pf-acc">'))
    blocks7 = re.findall(r'<details class="pf-acc">(.*?)</details>', h7, re.S)
    check(f'{MODE} 7호: 가게 30곳', len(blocks7) == 4 and sum(b.count('<li><b>') for b in blocks7) == 30, [b.count('<li><b>') for b in blocks7])
    check(f'{MODE} 7호: 정윤이네 same-address note', '같은 주소에 다른 상호도 검색되어 같은 가게인지 확인이 필요합니다' in h7)
    check(f'{MODE} 7호: 선한영향력가게 3곳', all(s in h7 for s in ['파스타하우스', '모리돈카츠 본점', '웅상온약국']))
    src7 = h7.split('class="pf-sources"')[1].split('</div>')[0]
    check(f'{MODE} 7호: 공식 출처 7개', src7.count('<li>') == 7, src7.count('<li>'))
    check(f'{MODE} 7호: 정리해 보니 엔딩', '정리해 보니' in h7 and '사장님들이 진짜 좋은 분들이 대부분이더라고요.' in h7)
    check(f'{MODE} 7호: 트리마제·틈새돌봄·청어람 없음', all(w not in h7 for w in ['트리마제', '틈새돌봄', '청어람', '한끼']))
    check(f'{MODE} 7호: walk-more → 8/6/1', all(f'href="/portfolio/{n}/"' in h7.split('class="walk-more"')[1] for n in [8, 6, 1]))
    check(f'{MODE} 7호: og:image 새 커버', 'cover-mealcard.png' in h7)

    h8 = htmls['/portfolio/8/']
    check(f'{MODE} 8호: 한눈에 보기 6행', h8.count('<div class="pf-fact">') == 6, h8.count('<div class="pf-fact">'))
    block8 = h8.split('<ul class="pf-shops">', 1)[1].split('</ul>', 1)[0]
    check(f'{MODE} 8호: 센터 7곳', block8.count('<li><b>') == 7, block8.count('<li><b>'))
    check(f'{MODE} 8호: 센터 이름 7곳', all(s in h8 for s in ['웅상지역아동센터', '서창지역아동센터', '한그루지역아동센터', '동양산홈스쿨지역아동센터', '한사랑지역아동센터', '밝은미래지역아동센터', '웅상중앙지역아동센터']))
    check(f'{MODE} 8호: 12월 16일 기준·실시간 아님 문구', '12월 16일 계획상 신규 수용 가능 인원' in h8 and '실시간으로 남은 자리가 아니에요' in h8)
    check(f'{MODE} 8호: 한사랑·밝은미래 번호 caveat', '자료별 번호 차이가 있어' in h8)
    check(f'{MODE} 8호: 청어람 남부동 웅상권 아님', '남부동 양주로 94 청어람아파트 · 웅상권 아님' in h8)
    src8 = h8.split('class="pf-sources"')[1].split('</div>')[0]
    check(f'{MODE} 8호: 공식 출처 6개', src8.count('<li>') == 6, src8.count('<li>'))
    check(f'{MODE} 8호: walk-more → 7/6/1', all(f'href="/portfolio/{n}/"' in h8.split('class="walk-more"')[1] for n in [7, 6, 1]))
    check(f'{MODE} 8호: canonical·나루TR·og', 'href="https://narouter.kr/portfolio/8/"' in h8 and 'og:image" content="https://narouter.kr/assets/posts/gapcare-8/cover-gapcare.png"' in h8)

    hi = htmls['/portfolio/']
    check(f'{MODE} index: 전체 8편 표기', '전체 8편' in hi and '전체 (8)' in hi)
    check(f'{MODE} index: 8호 카드 data-cat=life', 'href="/portfolio/8/" data-cat="life"' in hi)
    check(f'{MODE} index: 생활정보 (2)', '생활정보 (2)' in hi)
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
                a_root = pg.evaluate("() => [...document.querySelectorAll('a[href=\"/\"], a[href=\"https://narouter.kr/\"], a[href=\"https://narouter.kr\"]')].map(a => a.getAttribute('href'))")
                check(f'{tag}: 화면 내 "/" 링크 0', not a_root, a_root)

                if path == '/portfolio/':
                    info = pg.evaluate("""() => {
                      const a=document.querySelector('.pf-hero-art'); const r=a.getBoundingClientRect();
                      const chips=[...document.querySelectorAll('#pfChips .pf-chip')].map(c=>{const b=c.getBoundingClientRect();return {l:Math.round(b.left), t2:Math.round(b.top), w:Math.round(b.width)}});
                      const rows = {}; chips.forEach(c=>{rows[c.t2]=(rows[c.t2]||0)+1});
                      return {art:Math.round(r.height), rowCounts:Object.values(rows), rightMax:Math.max(...chips.map(c=>c.l+c.w)), cards:document.querySelectorAll('#pfList .pf-card').length};
                    }""")
                    check(f'{tag}: 카드 8장', info['cards'] == 8, info['cards'])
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
                    pg.evaluate("() => document.getElementById('readerScroll').scrollTop = 0")
                    pg.wait_for_timeout(150)

                if (w, MODE) == (360, 'local'):
                    name = {'/portfolio/': 'index', '/portfolio/6/': 'walk6', '/portfolio/7/': 'walk7', '/portfolio/8/': 'walk8'}[path]
                    pg.screenshot(path=f'{OUT}/{PREFIX}-{name}-360.png')
                if (w, MODE) == (1280, 'local') and path == '/portfolio/':
                    pg.screenshot(path=f'{OUT}/{PREFIX}-index-pc.png')
                if w == 360 and MODE == 'live':
                    name = {'/portfolio/': 'index', '/portfolio/6/': 'walk6', '/portfolio/7/': 'walk7', '/portfolio/8/': 'walk8'}[path]
                    pg.screenshot(path=f'{OUT}/{PREFIX}-{name}-360.png')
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
