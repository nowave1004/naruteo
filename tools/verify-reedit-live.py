#!/usr/bin/env python3
"""나·루터 라이브 검증 — 1~4호 재편집 (390×844 모바일)
 · https://narouter.kr/?v=7 대문 카드 4장 + #walk1~#walk4 상세
 · 콘솔 에러·페이지 에러·실패 요청(중단 제외) 없음, 가로 넘침 0, 깨진 이미지 0
 · 스크린샷 → /workspace/downloads/narouter-reedit-*.png
"""
import json, os
from playwright.sync_api import sync_playwright

BASE = 'https://narouter.kr/?v=7'
OUT = '/workspace/downloads'
os.makedirs(OUT, exist_ok=True)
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

    home = ctx.new_page(); hook(home)
    home.goto(BASE, wait_until='networkidle')
    home.wait_for_timeout(1400)
    res['url'] = home.url
    res['title'] = home.title()
    res['data_ver'] = home.evaluate("document.querySelector('script[src^=\"data.js\"]').getAttribute('src')")
    for i in (1, 2, 3, 4):
        sel = '#walkCard' + ('' if i == 1 else str(i))
        box = home.locator(sel)
        res['cards'].append({
            'id': sel,
            'tag': box.locator('.walk-card-tag').inner_text(),
            'title': box.locator('.walk-card-title').inner_text(),
            'sub': box.locator('.walk-card-sub').inner_text(),
            'title_lines': box.locator('.walk-card-title').evaluate(
                "el => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight))"),
            'sub_lines': box.locator('.walk-card-sub').evaluate(
                "el => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight))"),
            'thumb_ok': box.locator('img').evaluate("i => i.complete && i.naturalWidth > 0"),
        })
    res['h_overflow'] = home.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    res['broken_imgs_home'] = home.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0).length")
    home.screenshot(path=f'{OUT}/narouter-reedit-home.png')
    home.screenshot(path=f'{OUT}/narouter-reedit-home-full.png', full_page=True)
    home.close()

    for i in (1, 2, 3, 4):
        pg = ctx.new_page(); hook(pg)
        pg.goto(f'https://narouter.kr/?v=7#walk{i}', wait_until='networkidle')
        pg.wait_for_timeout(1400)
        aid = '#walkArticle' + ('' if i == 1 else str(i))
        art = pg.locator(aid)
        res['articles'][f'walk{i}'] = {
            'open': art.is_visible() and pg.locator('#reader').get_attribute('hidden') is None,
            'reader_tag': pg.locator('#readerTag').inner_text(),
            'title': art.locator('.walk-title').inner_text().replace('\n', ' '),
            'sub': art.locator('.walk-sub').inner_text(),
            'figs': art.locator('figure').count(),
            'videos': art.locator('video').count(),
            'more_cards': art.locator('.walk-more-card').count(),
            'h3s': [h.inner_text() for h in art.locator('.walk-h3').all()],
            'h_overflow': pg.evaluate('document.documentElement.scrollWidth - window.innerWidth'),
            'broken_imgs': art.evaluate("[...document.querySelectorAll('img')].filter(i => i.complete && i.naturalWidth === 0).length"),
            'has_dozzim': '두찜' in art.inner_text(),
        }
        pg.screenshot(path=f'{OUT}/narouter-reedit-walk{i}.png')
        pg.evaluate("document.getElementById('readerScroll').scrollTop = document.getElementById('readerScroll').scrollHeight")
        pg.wait_for_timeout(700)
        pg.screenshot(path=f'{OUT}/narouter-reedit-walk{i}-end.png')
        pg.close()

    browser.close()

print(json.dumps(res, ensure_ascii=False, indent=2))
