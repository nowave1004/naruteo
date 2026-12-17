#!/usr/bin/env python3
"""라이브 최종 스크린샷 — 이미지 디코드까지 기다린 뒤 촬영(downloads/)."""
from playwright.sync_api import sync_playwright

DEC_ALL = ('Promise.race([Promise.all([...document.images].filter(i => i.complete && i.currentSrc)'
            '.map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 3000))])')
DEC_ART = ('Promise.race([Promise.all([...document.querySelectorAll("#walkArticle3 img")]'
           '.filter(i => i.complete).map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 3000))])')

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])

    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto('https://narouter.kr/', wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate(DEC_ALL); pg.wait_for_timeout(500)
    pg.screenshot(path='downloads/naruteo-issue3-mobile.png')

    pg.locator('#walk').scroll_into_view_if_needed()
    pg.evaluate(DEC_ALL); pg.wait_for_timeout(500)
    pg.screenshot(path='downloads/naruteo-issue3-mobile-walk.png')

    pg.locator('#walkCard3').click(); pg.wait_for_timeout(1600)
    pg.evaluate(DEC_ART); pg.evaluate(DEC_ALL); pg.wait_for_timeout(500)
    pg.locator('#readerScroll').evaluate('el => el.scrollTop = 2280')
    pg.wait_for_timeout(400)
    pg.screenshot(path='downloads/naruteo-issue3-mobile-reader.png')
    ctx.close()

    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, locale='ko-KR')
    pg = ctx.new_page()
    pg.goto('https://narouter.kr/', wait_until='load')
    pg.wait_for_timeout(1200)
    pg.evaluate(DEC_ALL); pg.wait_for_timeout(500)
    pg.screenshot(path='downloads/naruteo-issue3-pc.png')
    pg.locator('#walkCard3').click(); pg.wait_for_timeout(1600)
    pg.evaluate(DEC_ART); pg.evaluate(DEC_ALL); pg.wait_for_timeout(500)
    pg.locator('#readerScroll').evaluate('el => el.scrollTop = 1120')
    pg.wait_for_timeout(400)
    pg.screenshot(path='downloads/naruteo-issue3-pc-reader.png')
    ctx.close()
    b.close()
print('screenshots done')
