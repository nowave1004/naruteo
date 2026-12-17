#!/usr/bin/env python3
"""2차 확인 — 헤더 바로가기 아이콘·모달(PC 줄 포함), 3호 본문 소제목/엔딩, 대문 카드 3장."""
import os
from playwright.sync_api import sync_playwright

URL = 'file:///workspace/work/naruteo/index.html'
OUT = 'work/tmp-issue3/preview'
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])

    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    page.goto(URL, wait_until='load')
    page.wait_for_timeout(900)

    # 대문 동네 산책 3장
    page.locator('#walk').scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.locator('#walk').screenshot(path=f'{OUT}/m390-walk-section.png')

    # 헤더 아이콘 → 모달
    page.locator('.icon-btn--shortcut').click()
    page.wait_for_selector('#modal:not([hidden])')
    page.wait_for_timeout(350)
    txt = page.inner_text('#modalBody')
    print('modal has PC line:', 'Ctrl+D' in txt, '| 전송, 저장 및 공유:', '전송, 저장 및 공유' in txt)
    page.screenshot(path=f'{OUT}/m390-shortcut-modal.png')

    # 모달 닫고 동네이야기 탭 → 뗏목 배너에 바로가기 버튼 없음 확인
    page.locator(".modal-close").click()
    page.wait_for_timeout(300)
    page.locator('.tabbar [data-tab="board"]').click()
    page.wait_for_timeout(900)
    print('banner shortcut btn count:', page.locator('.shortcut-btn--banner').count())
    print('header shortcut visible on board tab:', page.locator('.icon-btn--shortcut').is_visible())
    page.screenshot(path=f'{OUT}/m390-board-tab.png')

    # 3호 본문 — 소제목·엔딩
    page.locator('.tabbar [data-tab="home"]').click()
    page.wait_for_timeout(600)
    page.locator('#walkCard3').click()
    page.wait_for_timeout(800)
    box = page.locator('.walk-h3').bounding_box()
    page.locator('#readerScroll').evaluate(f'el => el.scrollTop = {box and box["y"] or 0} - 160')
    page.wait_for_timeout(400)
    page.screenshot(path=f'{OUT}/m390-reader-h3.png')
    page.locator('#walkArticle3 .walk-ending').scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    page.screenshot(path=f'{OUT}/m390-reader-ending.png')

    # 뒤로가기 → 홈
    page.go_back()
    page.wait_for_timeout(600)
    print('back to home:', page.locator('#reader').is_hidden())
    ctx.close()

    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, locale='ko-KR')
    page = ctx.new_page()
    page.goto(URL, wait_until='load')
    page.wait_for_timeout(800)
    page.locator('.icon-btn--shortcut').click()
    page.wait_for_selector('#modal:not([hidden])')
    page.wait_for_timeout(300)
    page.screenshot(path=f'{OUT}/pc1280-shortcut-modal.png')
    ctx.close()
    b.close()
print('done')
