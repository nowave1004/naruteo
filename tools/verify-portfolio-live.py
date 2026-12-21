#!/usr/bin/env python3
"""나·루터 공개 포트폴리오(/portfolio/) 검증 — 로컬·라이브 공용 (2026-12-21)

사용:
  python3 tools/verify-portfolio-live.py local    # 로컬 127.0.0.1 임시 서버 (repo 루트)
  python3 tools/verify-portfolio-live.py          # 라이브 https://narouter.kr

검증 항목
 ① 원문 HTML(curl 상당) — HTTP 200 · robots index,follow · canonical · og · 나루TR 출현
   · 포트폴리오 페이지에 잠금 게이트 흔적 0 (GATE:HEAD · gate-locked · nrGate · gate.js · gate.css)
   · 포트폴리오 안의 링크가 잠금 본진 경로(/ · /walk/…)를 가리키지 않음
 ② 새 시크릿 컨텍스트(비로그인·localStorage 비어 있음) Playwright 실측 — 360×800 · 390×844
   · 가로 넘침(scrollWidth > clientWidth) 0 · 전역 word-break: keep-all
   · 콘솔 에러 0 · 페이지 에러 0 · 4xx/5xx(이미지 404 포함) 0
   · 비번 게이트 표시 0 (html.gate-locked 없음 · #nrGate 없음 · 입장 번호 문구 없음 · 토큰 없음)
   · 게시판 분류 필터 4종(전체 5 / 동네 산책 2 / 동네 쉼표 1 / 다른 동네 나들이 2)
   · 1~5호 카드 클릭 → 본문 열림 → 목록 복귀(pf-back-btn · 브라우저 뒤로가기)
   · 상세 페이지 이미지·영상 로드(naturalWidth>0) · 콘솔·404 0 · 가로 넘침 0
 ③ 본진 잠금 유지 — / 는 여전히 html.gate-locked + #nrGate + 본문 display:none
 ④ 스크린샷 — downloads/portfolio-top-360.png (360×800 상단·게시판)
              downloads/portfolio-article-390.png (390×844 글 상세)
"""
import os
import re
import sys
import threading
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

MODE = sys.argv[1] if len(sys.argv) > 1 else 'live'
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = '/workspace/downloads' if MODE == 'live' else '/workspace/tmp/portfolio-local'
TMP = '/workspace/tmp/portfolio-verify'
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
ENV = {'LD_LIBRARY_PATH': '/workspace/.debs/root/usr/lib/x86_64-linux-gnu'}
UA = ('Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')

server = None
if MODE == 'local':
    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass
    handler = partial(QuietHandler, directory=ROOT)
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    SITE = f'http://127.0.0.1:{server.server_address[1]}'
else:
    SITE = 'https://narouter.kr'

print('SITE =', SITE, flush=True)

TITLES = [
    '차로만 지나치던 덕계 육교, 올라가 본 적 있으신가요?',
    '까악~! 서창 길가 화단에서 움직이는 하얀 솜뭉치의 정체는?',
    '덕계 평일 오후 2시, 2층 통창을 통째로 빌리는 법',
    '출장 숙박비 15만 원 ㄷㄷ… 그래도 인정한 포항의 밤',
    '남편이 가출을 했어요.',
]

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)[:400]), flush=True)


def attach(page):
    logs = {'console': [], 'pageerror': [], 'bad': []}
    page.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
    page.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
    return logs


def no_logs(name, logs):
    check(f'{name}: 콘솔 에러 0', len(logs['console']) == 0, logs['console'])
    check(f'{name}: 페이지 에러 0', len(logs['pageerror']) == 0, logs['pageerror'])
    check(f'{name}: 4xx/5xx 0 (이미지·영상 404 포함)', len(logs['bad']) == 0, logs['bad'])


def new_ctx(browser, w, h):
    # 새 시크릿 컨텍스트 — localStorage 비어 있음(게이트 통과 토큰 없음) · 비로그인
    return browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale='ko-KR', user_agent=UA)


OVERFLOW_JS = """() => {
  const de = document.documentElement;
  const root = de.scrollWidth - de.clientWidth;
  let worst = {sel: '', right: 0};
  const all = document.querySelectorAll('body *');
  for (const el of all) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.right > window.innerWidth + 0.5 && r.right > worst.right) {
      worst = {sel: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ').join('.') : ''), right: Math.round(r.right)};
    }
  }
  return {root, worst, innerWidth: window.innerWidth};
}"""

STATE_JS = """() => {
  const d = document.documentElement, b = document.body;
  let token = null;
  try { token = localStorage.getItem('narouter:gate'); } catch (e) {}
  const text = b ? b.innerText : '';
  return {
    gateLocked: d.classList.contains('gate-locked'),
    bodyDisplay: b ? getComputedStyle(b).display : null,
    nrGate: !!document.getElementById('nrGate'),
    gateAsset: !!document.querySelector('link[href*="gate.css"], script[src*="gate.js"]'),
    gateWords: /비공개 테스트 중입니다|입장 번호|입장하기/.test(text),
    token,
    wordBreak: b ? getComputedStyle(b).wordBreak : null,
    hrefs: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')),
    title: document.title,
  };
}"""


def raw_checks():
    """curl 상당 — 원문 HTML 검사"""
    for n in [''] + ['1', '2', '3', '4', '5']:
        path = f'/portfolio/{n}/' if n else '/portfolio/'
        url = SITE + path
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                status = r.status
                body = r.read().decode('utf-8')
        except Exception as e:  # noqa
            check(f'원문 {path}: HTTP 200', False, e)
            continue
        check(f'원문 {path}: HTTP 200', status == 200, status)
        cnt = body.count('나루TR')
        check(f'원문 {path}: "나루TR" 출현 ≥1 ({cnt}회)', cnt >= 1, cnt)
        check(f'원문 {path}: robots index, follow',
              '<meta name="robots" content="index, follow">' in body)
        check(f'원문 {path}: canonical {SITE.replace("http://127.0.0.1", "https://narouter.kr") if False else "https://narouter.kr"}{path}',
              f'<link rel="canonical" href="https://narouter.kr{path}">' in body)
        check(f'원문 {path}: 게이트 흔적 0 (GATE:HEAD·gate-locked·nrGate·gate.js·gate.css)',
              not re.search(r'GATE:HEAD|gate-locked|nrGate|gate\.js|gate\.css|nr-gate', body))
        check(f'원문 {path}: 잠금 링크(/ · /walk/) 0',
              not re.search(r'href="(/|https://narouter\.kr/)(walk/[^"]*)?"', body))
        if not n:
            for kw in ['나루TR', '나·루터', '양산 웅상', '덕계', '평산', '서창', '소주']:
                check(f'원문 /portfolio/: 키워드 "{kw}" 포함', kw in body)
            for t in TITLES:
                check(f'원문 /portfolio/: 1~5호 제목 포함 "{t[:14]}…"', t in body)
            check('원문 /portfolio/: og:title·og:description·canonical 존재',
                  all(x in body for x in ['property="og:title"', 'property="og:description"', 'rel="canonical"']))
        else:
            check(f'원문 /portfolio/{n}/: 제목 포함', TITLES[int(n) - 1] in body)
            check(f'원문 /portfolio/{n}/: BlogPosting JSON-LD',
                  '"@type": "BlogPosting"' in body and f'"@id": "https://narouter.kr/portfolio/{n}/"' in body)


def main():
    raw_checks()

    with sync_playwright() as p:
        browser = p.chromium.launch(args=['--no-sandbox'], env={**os.environ, **ENV})

        # ── A. 360×800 · 390×844 — 목록(/portfolio/) 첫 방문 ──
        for (w, h) in [(360, 800), (390, 844)]:
            tag = f'목록 {w}×{h}'
            ctx = new_ctx(browser, w, h)
            page = ctx.new_page()
            logs = attach(page)
            resp = page.goto(SITE + '/portfolio/', wait_until='load')
            page.wait_for_timeout(700)
            check(f'{tag}: HTTP 200', resp is not None and resp.status == 200, resp.status if resp else None)
            st = page.evaluate(STATE_JS)
            check(f'{tag}: 비번 게이트 표시 0 (gate-locked 없음)', st['gateLocked'] is False, st)
            check(f'{tag}: 비번 게이트 표시 0 (#nrGate 없음 · 게이트 문구 없음)',
                  (not st['nrGate']) and (not st['gateWords']) and (not st['gateAsset']), st)
            check(f'{tag}: 비로그인 토큰 없음(narouter:gate)', st['token'] is None, st['token'])
            check(f'{tag}: 본문 표시(body display != none)', st['bodyDisplay'] != 'none', st['bodyDisplay'])
            check(f'{tag}: 전역 word-break keep-all', st['wordBreak'] == 'keep-all', st['wordBreak'])
            ov = page.evaluate(OVERFLOW_JS)
            check(f'{tag}: 가로 넘침 0 (scrollWidth-clientWidth={ov["root"]})', ov['root'] <= 0, ov)
            check(f'{tag}: 화면 밖으로 넘는 요소 0', ov['worst']['right'] <= w, ov['worst'])
            bad_hrefs = [x for x in st['hrefs'] if not (x.startswith('/portfolio') or x.startswith('#') or x.startswith('https://narouter.kr/portfolio') or x.startswith('/assets/'))]
            check(f'{tag}: 모든 링크가 공개 /portfolio/ 안쪽(영상 내려받기 /assets/ 예외)', len(bad_hrefs) == 0, bad_hrefs)
            # 분류 칩 4종
            chips = page.eval_on_selector_all('#pfChips .pf-chip', 'els => els.map(e => e.textContent.trim())')
            check(f'{tag}: 분류 칩 = 전체 (5)·동네 산책 (2)·동네 쉼표 (1)·다른 동네 나들이 (2)',
                  chips == ['전체 (5)', '동네 산책 (2)', '동네 쉼표 (1)', '다른 동네 나들이 (2)'], chips)
            # 필터 동작
            def visible_cats():
                return page.eval_on_selector_all('#pfList .pf-card:not([hidden])', 'els => els.map(e => e.getAttribute("data-cat"))')
            check(f'{tag}: 전체 카드 5장', len(visible_cats()) == 5, visible_cats())
            page.click('#pfChips .pf-chip[data-filter="walk"]'); page.wait_for_timeout(120)
            check(f'{tag}: 필터 "동네 산책" → 2장(walk)', visible_cats() == ['walk', 'walk'], visible_cats())
            page.click('#pfChips .pf-chip[data-filter="pause"]'); page.wait_for_timeout(120)
            check(f'{tag}: 필터 "동네 쉼표" → 1장(pause)', visible_cats() == ['pause'], visible_cats())
            page.click('#pfChips .pf-chip[data-filter="trip"]'); page.wait_for_timeout(120)
            check(f'{tag}: 필터 "다른 동네 나들이" → 2장(trip)', visible_cats() == ['trip', 'trip'], visible_cats())
            check(f'{tag}: 필터 후 카운트 문구', page.inner_text('#pfCount') == '다른 동네 나들이 2편', page.inner_text('#pfCount'))
            page.click('#pfChips .pf-chip[data-filter="all"]'); page.wait_for_timeout(120)
            check(f'{tag}: 필터 "전체" 복귀 → 5장', len(visible_cats()) == 5, visible_cats())
            # 카드 클릭 → 1호 본문 → 목록 복귀(pf-back-btn)
            page.locator('#pfList .pf-card').first.scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            page.locator('#pfList .pf-card').first.click()
            page.wait_for_url('**/portfolio/1/', timeout=5000)
            page.wait_for_timeout(500)
            check(f'{tag}: 1호 카드 클릭 → /portfolio/1/ 본문 열림',
                  page.locator('.walk-article h1.walk-title').is_visible() and TITLES[0] in page.inner_text('.walk-article h1.walk-title'))
            st2 = page.evaluate(STATE_JS)
            check(f'{tag}: 상세 1호 비번 게이트 0', (not st2['gateLocked']) and (not st2['nrGate']) and (not st2['gateWords']), st2)
            ov2 = page.evaluate(OVERFLOW_JS)
            check(f'{tag}: 상세 1호 가로 넘침 0', ov2['root'] <= 0, ov2)
            page.click('.pf-back-btn')
            page.wait_for_url('**/portfolio/', timeout=5000)
            page.wait_for_timeout(300)
            check(f'{tag}: "포트폴리오 목록으로 돌아가기" → 목록 복귀', page.url.rstrip('/').endswith('/portfolio'), page.url)
            no_logs(tag, logs)
            if (w, h) == (360, 800):
                page.screenshot(path=os.path.join(OUT, 'portfolio-top-360.png'))
                print('shot ->', os.path.join(OUT, 'portfolio-top-360.png'), flush=True)
            ctx.close()

        # ── B. 모든 호(1~5) — 390×844: 카드 클릭 → 본문·이미지·영상 → 뒤로가기 ──
        for n in range(1, 6):
            tag = f'상세 {n}호 390×844'
            ctx = new_ctx(browser, 390, 844)
            page = ctx.new_page()
            logs = attach(page)
            page.goto(SITE + '/portfolio/', wait_until='load')
            page.wait_for_timeout(400)
            card = page.locator(f'#pfList .pf-card[href="/portfolio/{n}/"]')
            card.scroll_into_view_if_needed()
            page.wait_for_timeout(120)
            card.click()
            page.wait_for_url(f'**/portfolio/{n}/', timeout=5000)
            page.wait_for_timeout(400)
            st = page.evaluate(STATE_JS)
            check(f'{tag}: 본문 열림 · 제목 일치',
                  page.locator('.walk-article h1.walk-title').is_visible()
                  and TITLES[n - 1] in page.inner_text('.walk-article h1.walk-title'), page.title())
            check(f'{tag}: 비번 게이트 0', (not st['gateLocked']) and (not st['nrGate']) and (not st['gateWords']) and st['token'] is None, st)
            check(f'{tag}: word-break keep-all (본문 p)',
                  page.eval_on_selector('.walk-article p', 'e => getComputedStyle(e).wordBreak') == 'keep-all')
            bad_hrefs = [x for x in st['hrefs'] if not (x.startswith('/portfolio') or x.startswith('#') or x.startswith('https://narouter.kr/portfolio') or x.startswith('/assets/'))]
            check(f'{tag}: 모든 링크가 공개 /portfolio/ 안쪽(영상 내려받기 /assets/ 예외)', len(bad_hrefs) == 0, bad_hrefs)
            # 천천히 끝까지 스크롤하며 lazy 이미지·영상 로드
            box = page.locator('#readerScroll')
            total = page.evaluate("() => document.getElementById('readerScroll').scrollHeight")
            for y in range(0, total, 520):
                page.evaluate("(y) => document.getElementById('readerScroll').scrollTo(0, y)", y)
                page.wait_for_timeout(120)
            page.evaluate("() => document.getElementById('readerScroll').scrollTo(0, document.getElementById('readerScroll').scrollHeight)")
            page.wait_for_timeout(900)
            imgs = page.eval_on_selector_all('.walk-article img', 'els => els.map(e => ({src: e.getAttribute("src"), nw: e.naturalWidth}))')
            broken = [i for i in imgs if not i['nw']]
            check(f'{tag}: 이미지 {len(imgs)}장 모두 로드(naturalWidth>0)', len(broken) == 0, broken)
            vids = page.eval_on_selector_all('.walk-article video', 'els => els.map(e => ({poster: e.poster, rs: e.readyState}))')
            if vids:
                check(f'{tag}: 영상 {len(vids)}개 poster 로드', all(v['rs'] >= 1 for v in vids), vids)
            ov = page.evaluate(OVERFLOW_JS)
            check(f'{tag}: 가로 넘침 0 (scrollWidth-clientWidth={ov["root"]})', ov['root'] <= 0, ov)
            check(f'{tag}: 화면 밖으로 넘는 요소 0', ov['worst']['right'] <= 390, ov['worst'])
            # 공유 버튼 data-share 확인
            shares = page.eval_on_selector_all('.walk-share', 'els => els.map(e => e.getAttribute("data-share"))')
            check(f'{tag}: 공유 주소가 /portfolio/{n}/', len(shares) >= 2 and all(s == f'https://narouter.kr/portfolio/{n}/' for s in shares), shares)
            # 뒤로가기(브라우저) → 목록
            page.go_back()
            page.wait_for_url('**/portfolio/', timeout=5000)
            page.wait_for_timeout(300)
            check(f'{tag}: 브라우저 뒤로가기 → /portfolio/ 목록', page.url.rstrip('/').endswith('/portfolio'), page.url)
            no_logs(tag, logs)
            if n in (1, 5):
                check(f'{tag}: "다른 이야기 이어 보기" 링크 {len(page.eval_on_selector_all(".walk-more-card", "els => els.map(e => e.getAttribute(\"href\"))"))}개 모두 /portfolio/',
                      all(h.startswith('/portfolio/') for h in page.eval_on_selector_all('.walk-more-card', 'els => els.map(e => e.getAttribute("href"))')))
            if n == 1:
                # 대표 상세 스크린샷(390×844) — 새 컨텍스트로 글 첫 화면
                ctx2 = new_ctx(browser, 390, 844)
                p2 = ctx2.new_page()
                p2.goto(SITE + '/portfolio/1/', wait_until='load')
                p2.wait_for_timeout(900)
                p2.screenshot(path=os.path.join(OUT, 'portfolio-article-390.png'))
                print('shot ->', os.path.join(OUT, 'portfolio-article-390.png'), flush=True)
                ctx2.close()
            ctx.close()

        # ── C. 상세 페이지 360×800 가로 넘침·게이트 0 (전 호) ──
        for n in range(1, 6):
            ctx = new_ctx(browser, 360, 800)
            page = ctx.new_page()
            logs = attach(page)
            page.goto(SITE + f'/portfolio/{n}/', wait_until='load')
            page.wait_for_timeout(350)
            st = page.evaluate(STATE_JS)
            ov = page.evaluate(OVERFLOW_JS)
            check(f'상세 {n}호 360×800: 가로 넘침 0', ov['root'] <= 0, ov)
            check(f'상세 {n}호 360×800: 화면 밖 요소 0', ov['worst']['right'] <= 360, ov['worst'])
            check(f'상세 {n}호 360×800: 비번 게이트 0', (not st['gateLocked']) and (not st['nrGate']) and (not st['gateWords']), st)
            check(f'상세 {n}호 360×800: 전역 keep-all', st['wordBreak'] == 'keep-all', st['wordBreak'])
            # 로고·뒤로가기 모두 /portfolio/ 로
            check(f'상세 {n}호 360×800: 상단 ←·로고 → /portfolio/',
                  page.get_attribute('.reader-back', 'href') == '/portfolio/' and page.get_attribute('.reader-brand', 'href') == '/portfolio/')
            no_logs(f'상세 {n}호 360×800', logs)
            ctx.close()

        # ── D. 본진 잠금 유지 확인 (/ · /walk/1/ 는 여전히 비번 게이트) ──
        ctx = new_ctx(browser, 390, 844)
        page = ctx.new_page()
        for path in ['/', '/walk/1/']:
            page.goto(SITE + path, wait_until='domcontentloaded')
            page.wait_for_timeout(500)
            st = page.evaluate("""() => ({
                gateLocked: document.documentElement.classList.contains('gate-locked'),
                bodyDisplay: document.body ? getComputedStyle(document.body).display : null,
                nrGate: !!document.getElementById('nrGate'),
                gateWords: /비공개 테스트 중입니다|입장 번호/.test((document.getElementById('nrGate')||{}).innerText || '')
            })""")
            check(f'본진 {path}: 잠금 게이트 정상 유지(gate-locked · 본문 숨김 · #nrGate)',
                  st['gateLocked'] and st['bodyDisplay'] == 'none' and st['nrGate'], st)
        ctx.close()

        browser.close()

    fails = [r for r in results if not r[1]]
    print('\n===== SUMMARY =====')
    print(f'TOTAL {len(results)} · PASS {len(results) - len(fails)} · FAIL {len(fails)}')
    for name, _ok, detail in fails:
        print('  FAIL:', name, '->', str(detail)[:300])
    if server:
        server.shutdown()
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
