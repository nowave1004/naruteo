#!/usr/bin/env python3
"""나·루터 1~4호 재편집 로컬 검증 — 390×844 모바일
 · 대문 카드 4장 제목/부제(1~2줄), 각 호 상세(#walk1~#walk4) 본문·사진·영상 수
 · 콘솔 에러·페이지 에러 없음 확인(동영상 중단 abort는 제외)
 · 스크린샷 → downloads/naruteo-reedit/
"""
import json, os, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath('.')
OUT = 'downloads/naruteo-reedit'
os.makedirs(OUT, exist_ok=True)
PORT = 8792

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
Handler.log_message = lambda *a, **k: None
class Q(socketserver.TCPServer):
    allow_reuse_address = True
srv = Q(('127.0.0.1', PORT), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

res = {'cards': [], 'articles': {}, 'console_errors': [], 'page_errors': [], 'failed_requests': []}

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR')

    def hook(pg):
        pg.on('console', lambda m: res['console_errors'].append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: res['page_errors'].append(str(e)))
        pg.on('requestfailed', lambda r: None if (r.failure or '').find('ABORTED') >= 0
              else res['failed_requests'].append(f"{r.url} :: {r.failure}"))

    # ---- 대문 ----
    home = ctx.new_page(); hook(home)
    home.goto(f'http://127.0.0.1:{PORT}/index.html?v=7', wait_until='networkidle')
    home.wait_for_timeout(1000)
    for i in (1, 2, 3, 4):
        sel = '#walkCard' + ('' if i == 1 else str(i))
        box = home.locator(sel)
        res['cards'].append({
            'id': sel,
            'aria': box.get_attribute('aria-label'),
            'tag': box.locator('.walk-card-tag').inner_text(),
            'title': box.locator('.walk-card-title').inner_text(),
            'sub': box.locator('.walk-card-sub').inner_text(),
            'title_lines': box.locator('.walk-card-title').evaluate(
                "el => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight))"),
            'sub_lines': box.locator('.walk-card-sub').evaluate(
                "el => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight))"),
        })
    res['h_overflow'] = home.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    home.locator('#walk').scroll_into_view_if_needed(); home.wait_for_timeout(500)
    home.screenshot(path=f'{OUT}/01-home-walk-cards.png')
    home.close()

    # ---- 각 호 상세 (각각 새 페이지) ----
    for i in (1, 2, 3, 4):
        pg = ctx.new_page(); hook(pg)
        pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=7#walk{i}', wait_until='networkidle')
        pg.wait_for_timeout(1100)
        aid = '#walkArticle' + ('' if i == 1 else str(i))
        art = pg.locator(aid)
        paras = [t.inner_text() for t in art.locator('p').all() if t.get_attribute('class') in (None, 'walk-ending', 'walk-exclaim')]
        res['articles'][f'walk{i}'] = {
            'visible': art.is_visible(),
            'reader_open': pg.locator('#reader').get_attribute('hidden') is None,
            'reader_tag': pg.locator('#readerTag').inner_text(),
            'eyebrow': art.locator('.walk-eyebrow').inner_text(),
            'title': art.locator('.walk-title').inner_text().replace('\n', ' '),
            'sub': art.locator('.walk-sub').inner_text(),
            'paras': paras,
            'figs': art.locator('figure').count(),
            'videos': art.locator('video').count(),
            'more_cards': art.locator('.walk-more-card').count(),
            'h3s': [h.inner_text() for h in art.locator('.walk-h3').all()],
            'h_overflow': pg.evaluate('document.documentElement.scrollWidth - window.innerWidth'),
            'img_broken': art.evaluate("[...document.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth === 0).length"),
            'body_has_dozzim': '두찜' in art.inner_text(),
        }
        pg.screenshot(path=f'{OUT}/02-walk{i}-top.png')
        pg.evaluate("document.getElementById('readerScroll').scrollTop = document.getElementById('readerScroll').scrollHeight")
        pg.wait_for_timeout(600)
        pg.screenshot(path=f'{OUT}/02-walk{i}-ending.png')
        pg.close()

    browser.close()

srv.shutdown()
print(json.dumps(res, ensure_ascii=False, indent=2))
