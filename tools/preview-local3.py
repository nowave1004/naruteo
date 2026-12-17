#!/usr/bin/env python3
"""3차 확인 — 360/768 폭, 검색으로 3호 찾기, PC 3호 카드 한 줄 차지."""
import os
from playwright.sync_api import sync_playwright

URL = 'file:///workspace/work/naruteo/index.html'
OUT = 'work/tmp-issue3/preview'
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    for w, h, tag in [(360, 800, 'm360'), (768, 900, 't768')]:
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                            is_mobile=w < 600, has_touch=w < 600, locale='ko-KR')
        page = ctx.new_page()
        page.goto(URL, wait_until='load')
        page.wait_for_timeout(900)
        print(tag, 'h-overflow', page.evaluate('document.documentElement.scrollWidth - window.innerWidth'))
        print(tag, 'header right box', page.locator('.header-right').bounding_box())
        print(tag, 'quick box', page.locator('.quick-menus').bounding_box())
        page.screenshot(path=f'{OUT}/{tag}-home.png')
        ctx.close()

    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, locale='ko-KR')
    page = ctx.new_page()
    page.goto(URL, wait_until='load')
    page.wait_for_timeout(900)
    page.locator('#walk').screenshot(path=f'{OUT}/pc1280-walk.png')
    # 검색: '창가'
    page.fill('#searchInput', '창가')
    page.wait_for_timeout(500)
    print('search 창가 ->', page.inner_text('#searchResults'))
    page.fill('#searchInput', '쉼표')
    page.wait_for_timeout(400)
    print('search 쉼표 ->', page.inner_text('#searchResults'))
    page.click('.sr-item')
    page.wait_for_timeout(700)
    print('opened article:', page.locator('#walkArticle3').is_visible(), page.inner_text('#readerTag'))
    page.screenshot(path=f'{OUT}/pc1280-search-walk3.png')
    ctx.close()
    b.close()
print('done')
