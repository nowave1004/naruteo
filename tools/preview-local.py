#!/usr/bin/env python3
"""로컬 파일로 대문·3호 글을 390/1280 에서 미리 본다 (배포 전 눈으로 확인용)."""
import os, sys
from playwright.sync_api import sync_playwright

URL = 'file:///workspace/work/naruteo/index.html'
OUT = 'work/tmp-issue3/preview'
os.makedirs(OUT, exist_ok=True)
errors, pageerrors, failed = [], [], []

def dump(page, tag):
    page.screenshot(path=f'{OUT}/{tag}-top.png')
    page.screenshot(path=f'{OUT}/{tag}-full.png', full_page=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])

    # 모바일 390×844
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: pageerrors.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.goto(URL, wait_until='load')
    page.wait_for_timeout(1200)
    dump(page, 'm390-home')
    print('m390 hero box', page.locator('section.hero').bounding_box())
    print('m390 quick box', page.locator('.quick-menus').bounding_box())
    print('m390 h-overflow', page.evaluate('document.documentElement.scrollWidth - window.innerWidth'))

    page.locator('#walkCard3').click()
    page.wait_for_timeout(900)
    print('reader open', page.locator('#reader').is_visible(), page.inner_text('#readerTag'))
    dump(page, 'm390-reader')
    page.locator('#readerScroll').evaluate('el => el.scrollTop = 1600')
    page.wait_for_timeout(400)
    page.screenshot(path=f'{OUT}/m390-reader-mid.png')
    ctx.close()

    # PC 1280×800
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, locale='ko-KR')
    page = ctx.new_page()
    page.on('pageerror', lambda e: pageerrors.append(str(e)))
    page.goto(URL, wait_until='load')
    page.wait_for_timeout(1200)
    dump(page, 'pc1280-home')
    hb = page.locator('section.hero').bounding_box()
    qb = page.locator('.quick-menus').bounding_box()
    cb = page.locator('.hero-copy').bounding_box()
    print('pc hero', hb, '\npc quick', qb, '\npc copy', cb)
    print('pc overlap copy?', not (qb['x'] > cb['x'] + cb['width'] or qb['x'] + qb['width'] < cb['x']))
    page.locator('#walkCard3').click()
    page.wait_for_timeout(900)
    dump(page, 'pc1280-reader')
    ctx.close()
    b.close()

print('console errors', errors)
print('page errors', pageerrors)
print('failed requests', failed[:6])
