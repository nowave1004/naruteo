#!/usr/bin/env python3
"""나·루터 5호(#walk5) 로컬 검증 — 390×844 모바일
 · 대문 카드 5장(1~4호 그대로 + 5호 신규) 제목/부제/썸네일
 · #walk5 딥링크로 바로 열림, 본문 문단·사진 8장, 공유 버튼, 이어보기 카드 4장
 · 콘솔·페이지 에러 없음, 이미지 깨짐 없음, 가로 오버플로 없음
 · 스크린샷 → downloads/narouter-walk5-local/
"""
import json, os, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath('.')
OUT = 'downloads/narouter-walk5-local'
os.makedirs(OUT, exist_ok=True)
PORT = 8793

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
Handler.log_message = lambda *a, **k: None
class Q(socketserver.TCPServer):
    allow_reuse_address = True
srv = Q(('127.0.0.1', PORT), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

res = {'cards': [], 'walk5': {}, 'console_errors': [], 'page_errors': [], 'failed': []}

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR',
                        permissions=['clipboard-read', 'clipboard-write'])

    def hook(pg):
        pg.on('console', lambda m: res['console_errors'].append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: res['page_errors'].append(str(e)))
        pg.on('requestfailed', lambda r: None if (r.failure or '').find('ABORTED') >= 0
              else res['failed'].append(f"{r.url} :: {r.failure}"))

    home = ctx.new_page(); hook(home)
    home.goto(f'http://127.0.0.1:{PORT}/index.html?v=8', wait_until='networkidle')
    home.wait_for_timeout(900)
    for i in (1, 2, 3, 4, 5):
        sel = '#walkCard' + ('' if i == 1 else str(i))
        c = home.locator(sel)
        res['cards'].append({
            'id': sel,
            'tag': c.locator('.walk-card-tag').inner_text(),
            'title': c.locator('.walk-card-title').inner_text(),
            'sub': c.locator('.walk-card-sub').inner_text(),
            'thumb': c.locator('img').get_attribute('src'),
            'thumb_ok': c.locator('img').evaluate('i => i.complete && i.naturalWidth > 0'),
        })
    res['cards_h_overflow'] = home.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    home.locator('#walk').scroll_into_view_if_needed(); home.wait_for_timeout(400)
    home.screenshot(path=f'{OUT}/01-home-cards.png')
    # 5호 카드 눌러 열기 (클릭 경로도 확인)
    home.locator('#walkCard5').click()
    home.wait_for_timeout(800)
    res['click_open'] = {
        'reader_visible': home.locator('#reader').get_attribute('hidden') is None,
        'tag': home.locator('#readerTag').inner_text(),
        'hash': home.evaluate('location.hash'),
        'walk5_visible': home.locator('#walkArticle5').is_visible(),
        'walk4_hidden': home.locator('#walkArticle4').get_attribute('hidden') is not None,
    }
    # 공유하기 → 클립보드 + 토스트
    home.locator('#walkArticle5 .walk-share').first.click()
    home.wait_for_timeout(600)
    try:
        clip = home.evaluate('navigator.clipboard.readText()')
    except Exception as e:
        clip = f'ERR {e}'
    res['share'] = {'clipboard': clip, 'toast': home.locator('#toast').inner_text() if home.locator('#toast').is_visible() else ''}
    home.close()

    # ---- #walk5 딥링크 ----
    pg = ctx.new_page(); hook(pg)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?v=8#walk5', wait_until='networkidle')
    pg.wait_for_timeout(1100)
    art = pg.locator('#walkArticle5')
    paras = [t.inner_text() for t in art.locator('p').all()
             if t.get_attribute('class') in (None, 'walk-ending', 'walk-exclaim')]
    res['walk5'] = {
        'visible': art.is_visible(),
        'reader_open': pg.locator('#reader').get_attribute('hidden') is None,
        'reader_tag': pg.locator('#readerTag').inner_text(),
        'eyebrow': art.locator('.walk-eyebrow').inner_text(),
        'title': art.locator('.walk-title').inner_text(),
        'sub': art.locator('.walk-sub').inner_text(),
        'meta': art.locator('.walk-meta').inner_text().replace('\n', ' | '),
        'paras': paras,
        'figs': art.locator('figure').count(),
        'imgs': [i.get_attribute('src') for i in art.locator('figure img').all()],
        'imgs_broken': art.evaluate("[...document.querySelectorAll('#walkArticle5 figure img')].filter(i => i.complete && i.naturalWidth === 0).length"),
        'share_buttons': art.locator('.walk-share').count(),
        'more_cards': art.locator('.walk-more-card').count(),
        'more_titles': [t.inner_text().replace('\n', ' / ') for t in art.locator('.walk-more-card').all()],
        'h_overflow': pg.evaluate('document.documentElement.scrollWidth - window.innerWidth'),
    }
    pg.screenshot(path=f'{OUT}/02-walk5-top.png')
    pg.evaluate("document.getElementById('readerScroll').scrollTop = document.getElementById('readerScroll').scrollHeight")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f'{OUT}/03-walk5-ending.png')
    pg.close()

    # ---- 기존 1~4호 회귀 확인 ----
    res['regress'] = {}
    for i in (1, 2, 3, 4):
        q = ctx.new_page(); hook(q)
        q.goto(f'http://127.0.0.1:{PORT}/index.html?v=8#walk{i}', wait_until='networkidle')
        q.wait_for_timeout(800)
        aid = '#walkArticle' + ('' if i == 1 else str(i))
        res['regress'][f'walk{i}'] = {
            'visible': q.locator(aid).is_visible(),
            'figs': q.locator(aid).locator('figure').count(),
            'tag': q.locator('#readerTag').inner_text(),
        }
        q.close()

    b.close()

srv.shutdown()
print(json.dumps(res, ensure_ascii=False, indent=2))
