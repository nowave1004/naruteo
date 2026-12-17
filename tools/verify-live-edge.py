#!/usr/bin/env python3
"""나·루터 라이브 보조 검증 — 리더 상단 로고 홈 복귀 · 폰 뒤로가기 · origin 표식"""
import json
from playwright.sync_api import sync_playwright

res = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('https://narouter.kr/?verify=edge', wait_until='networkidle')
    page.wait_for_timeout(800)

    # 1) 2호 열고 → 리더 상단 로고 → 홈 대문 맨 위
    page.locator('#walkCard2').click()
    page.wait_for_timeout(700)
    res['reader_open'] = page.locator('#reader').is_visible()
    page.click('.reader-brand')
    page.wait_for_timeout(600)
    res['logo_to_home'] = (page.locator('#reader').is_hidden()
                           and page.locator('#view-home').evaluate("el => el.classList.contains('is-active')")
                           and page.evaluate('window.scrollY') == 0)

    # 2) 2호 열고 → 폰 뒤로가기(브라우저 back) → 홈
    page.locator('#walkCard2').click()
    page.wait_for_timeout(600)
    page.go_back()
    page.wait_for_timeout(600)
    res['back_to_home'] = (page.locator('#reader').is_hidden()
                           and page.locator('#view-home').evaluate("el => el.classList.contains('is-active')"))

    # 3) 검색으로 2호 찾기
    page.fill('#searchInput', '토끼')
    page.wait_for_timeout(500)
    res['search_hits'] = page.inner_text('#searchResults')
    page.click('.sr-item')
    page.wait_for_timeout(700)
    res['search_opens_walk2'] = page.locator('#walkArticle2').is_visible()
    page.go_back()
    page.wait_for_timeout(400)

    # 4) origin 표식
    res['origin'] = page.evaluate("({walk1: NARUTEO.walk.origin, walk2: NARUTEO.walk2.origin, core: NARUTEO.CORE_ORIGIN})")
    page.screenshot(path='downloads/naruteo-issue2/08-search-rabbit-390.png')
    res['page_errors'] = errs
    ctx.close(); b.close()

print(json.dumps(res, ensure_ascii=False, indent=1))
