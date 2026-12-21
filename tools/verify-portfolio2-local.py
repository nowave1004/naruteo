#!/usr/bin/env python3
"""나·루터 공개 포트폴리오 2단계 로컬 검증 — /portfolio/ · /portfolio/6/ · /portfolio/7/ (2026-12-21)

· 로컬 http.server(127.0.0.1:8899, work/naruteo 루트)를 띄워 Playwright 로 360×800 · 390×844 · 1280×800 확인
· 페이지마다: 콘솔 에러 0 · 페이지 에러 0 · 4xx/5xx 0 · 가로/텍스트 넘침 0 · lazy 이미지 끝까지 스크롤 후 전부 로드
· /portfolio/ 목록: 카드 7장 · 분류 칩이 화면 안 · 360/390 은 2열×3줄 균형 · 1280 은 한 줄 · 히어로 아트 높이(78/132px)
  · 필터 6종(전체·동네 산책·동네 쉼표·다른 동네 나들이·공공시설·생활정보) 각각 기대 편수와 일치
· 스크린샷 저장: downloads/portfolio2-top-360.png · portfolio2-pc-1280.png · portfolio2-shelter-360.png · portfolio2-mealcard-360.png

실행: LD_LIBRARY_PATH=/workspace/.debs/root/usr/lib/x86_64-linux-gnu python3 tools/verify-portfolio2-local.py
"""
import functools
import os
import sys
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = '/workspace/downloads'
PORT = 8899
BASE = f'http://127.0.0.1:{PORT}'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def start_server():
    handler = functools.partial(Quiet, directory=ROOT)
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)), flush=True)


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
    for _ in range(60):
        if has_reader:
            done = pg.evaluate("""() => { const b=document.getElementById('readerScroll'); const before=b.scrollTop; b.scrollTop = before + 500; return b.scrollTop === before || b.scrollTop + b.clientHeight >= b.scrollHeight - 1; }""")
        else:
            done = pg.evaluate("""() => { const before=window.scrollY; window.scrollTo(0, before + 600); return window.scrollY === before || innerHeight + window.scrollY >= document.body.scrollHeight - 1; }""")
        pg.wait_for_timeout(100)
        if done:
            break
    pg.wait_for_timeout(500)


def main():
    import playwright.sync_api as pw  # noqa
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    start_server()
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        for w, h, dsf, mob in [(360, 800, 2, True), (390, 844, 2, True), (1280, 800, 1, False)]:
            ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf,
                                is_mobile=mob, has_touch=mob, locale='ko-KR')
            for path in ['/portfolio/', '/portfolio/6/', '/portfolio/7/']:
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
                tag = f'{w} {path}'
                check(f'{tag}: 콘솔 에러 0', not logs['console'], logs['console'])
                check(f'{tag}: 페이지 에러 0', not logs['pageerror'], logs['pageerror'])
                check(f'{tag}: 4xx/5xx 0', not logs['bad'], logs['bad'])
                ov = pg.evaluate(OVERFLOW_JS)
                check(f'{tag}: 가로 넘침·텍스트 넘침 0', not ov, ov)
                imgs = pg.evaluate("() => [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
                check(f'{tag}: 이미지 로드', not imgs, imgs)
                if path == '/portfolio/':
                    info = pg.evaluate("""() => {
                      const a=document.querySelector('.pf-hero-art'); const r=a.getBoundingClientRect();
                      const chips=[...document.querySelectorAll('#pfChips .pf-chip')].map(c=>{const b=c.getBoundingClientRect();return {t:c.textContent.trim(), l:Math.round(b.left), t2:Math.round(b.top), w:Math.round(b.width)}});
                      const rows = {}; chips.forEach(c=>{rows[c.t2]=(rows[c.t2]||0)+1});
                      return {art:Math.round(r.height), chips, rowCounts:Object.values(rows), rightMax:Math.max(...chips.map(c=>c.l+c.w)), cards:document.querySelectorAll('#pfList .pf-card').length};
                    }""")
                    check(f'{tag}: 카드 7장', info['cards'] == 7, info['cards'])
                    check(f'{tag}: 칩이 화면 안에', info['rightMax'] <= w, info['rightMax'])
                    if w < 600:
                        check(f'{tag}: 칩 2열×3줄 균형', info['rowCounts'] == [2, 2, 2], info['rowCounts'])
                        check(f'{tag}: 히어로 아트 78px', info['art'] == 78, info['art'])
                    else:
                        check(f'{tag}: 칩 한 줄', info['rowCounts'] == [6], info['rowCounts'])
                        check(f'{tag}: 히어로 아트 132px', info['art'] == 132, info['art'])
                    for f, expect in [('walk', 2), ('pause', 1), ('trip', 2), ('public', 1), ('life', 1), ('all', 7)]:
                        pg.click(f'#pfChips .pf-chip[data-filter="{f}"]')
                        pg.wait_for_timeout(80)
                        shown = pg.evaluate("() => document.querySelectorAll('#pfList .pf-card:not([hidden])').length")
                        cnt = pg.inner_text('#pfCount')
                        check(f'{tag}: 필터 {f} → {expect}편', shown == expect and str(expect) in cnt, (shown, cnt))
                    pg.click('#pfChips .pf-chip[data-filter="all"]')
                if (w, path) == (360, '/portfolio/'):
                    pg.screenshot(path=f'{OUT}/portfolio2-top-360.png')
                if (w, path) == (1280, '/portfolio/'):
                    pg.screenshot(path=f'{OUT}/portfolio2-pc-1280.png')
                if (w, path) == (360, '/portfolio/6/'):
                    pg.screenshot(path=f'{OUT}/portfolio2-shelter-360.png')
                if (w, path) == (360, '/portfolio/7/'):
                    pg.screenshot(path=f'{OUT}/portfolio2-mealcard-360.png')
                pg.close()
            ctx.close()
        b.close()
    fails = [n for n, ok in results if not ok]
    print('TOTAL', len(results), 'PASS', len(results) - len(fails), 'FAIL', len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
