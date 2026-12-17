#!/usr/bin/env python3
"""나·루터 라이브 검증 — 3호 게시 + 레이아웃(헤더 바로가기 · 포스터 안 퀵메뉴) PC/모바일."""
import json, os
from playwright.sync_api import sync_playwright

BASE = 'https://narouter.kr/?verify=3ho'
res = {}
errors, pageerrors, failed = [], [], []

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])

    # ---------- 모바일 390×844 ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR',
                        permissions=['clipboard-read', 'clipboard-write'])
    page = ctx.new_page()
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: pageerrors.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(1400)

    m = {}
    m['title'] = page.title()
    m['h_overflow'] = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    hero = page.locator('section.hero').bounding_box()
    quick = page.locator('.quick-menus').bounding_box()
    copy = page.locator('.hero-copy').bounding_box()
    m['hero'] = {k: round(v, 1) for k, v in hero.items()}
    m['quick'] = {k: round(v, 1) for k, v in quick.items()}
    m['copy'] = {k: round(v, 1) for k, v in copy.items()}
    m['quick_inside_hero'] = (quick['x'] >= hero['x'] and quick['y'] >= hero['y']
                              and quick['x'] + quick['width'] <= hero['x'] + hero['width'] + 1
                              and quick['y'] + quick['height'] <= hero['y'] + hero['height'])
    m['quick_below_copy'] = quick['y'] >= copy['y'] + copy['height'] - 2
    m['quick_count'] = page.locator('.quick-menus > *').count()
    m['quick_labels'] = [page.locator('.quick-menus > *').nth(i).inner_text().strip() for i in range(5)]
    m['search_to_hero_gap'] = round(hero['y'] - (page.locator('.search-box').bounding_box()['y']
                                                + page.locator('.search-box').bounding_box()['height']), 1)
    hd = page.locator('.header-right').bounding_box()
    sc = page.locator('.icon-btn--shortcut').bounding_box()
    m['header'] = {k: round(v, 1) for k, v in hd.items()}
    m['shortcut_icon'] = {k: round(v, 1) for k, v in sc.items()}
    m['shortcut_aria'] = page.get_attribute('.icon-btn--shortcut', 'aria-label')
    m['banner_shortcut_leftover'] = page.locator('.shortcut-btn').count()
    m['walk_cards'] = page.locator('.walk-card').count()
    m['walk3_tag'] = page.inner_text('#walkCard3 .walk-card-tag')
    m['walk3_title'] = page.inner_text('#walkCard3 .walk-card-title')
    page.screenshot(path='downloads/naruteo-issue3-mobile.png')

    # 헤더 아이콘 → 모달(PC 안내 포함)
    page.locator('.icon-btn--shortcut').click()
    page.wait_for_selector('#modal:not([hidden])')
    page.wait_for_timeout(300)
    t = page.inner_text('#modalBody')
    m['modal_open'] = page.is_visible('#modalBody')
    for k, needle in {'m_has_android': '홈 화면에 추가' in t, 'm_has_samsung': '현재 페이지 추가' in t,
                      'm_has_iphone': '공유(□↑)' in t,
                      'm_has_pc': '전송, 저장 및 공유' in t and 'Ctrl+D' in t,
                      'm_has_copy': 'https://narouter.kr/' in t}.items():
        m[k] = bool(needle)
    page.locator('.modal-close').click()
    page.wait_for_timeout(250)

    # 3호 글 열기 — 사진·영상 로드 확인
    page.locator('#walkCard3').click()
    page.wait_for_timeout(1200)
    m['reader_open'] = page.locator('#reader').is_visible()
    m['reader_tag'] = page.inner_text('#readerTag')
    m['reader_title'] = page.inner_text('#walk3-title').replace('\n', ' ')
    m['reader_photos'] = page.locator('#walkArticle3 .walk-fig img').count()
    m['reader_photo_broken'] = page.evaluate(
        "[...document.querySelectorAll('#walkArticle3 img')].filter(i => !i.complete || i.naturalWidth === 0).length")
    m['video_ready'] = page.evaluate(
        "(() => { const v = document.querySelector('#walkArticle3 video');"
        " return v ? {w: v.videoWidth, h: v.videoHeight, dur: Math.round(v.duration * 10) / 10,"
        " ready: v.readyState} : null; })()")
    m['h3'] = page.inner_text('#walkArticle3 .walk-h3')
    m['ending'] = page.inner_text('#walkArticle3 .walk-ending')
    m['origin_walk3'] = page.evaluate('window.D && D.walk3 ? D.walk3.origin : null')
    page.locator('#readerScroll').evaluate('el => el.scrollTop = 2200')
    page.wait_for_timeout(500)
    page.screenshot(path='downloads/naruteo-issue3-mobile-reader.png')

    # 상단 로고 → 홈 복귀 / 뒤로가기
    page.locator('.reader-brand').click()
    page.wait_for_timeout(600)
    m['logo_home'] = page.locator('#reader').is_hidden() and page.evaluate('window.scrollY') == 0
    page.locator('#walkCard3').click()
    page.wait_for_timeout(600)
    page.go_back()
    page.wait_for_timeout(600)
    m['back_to_home'] = page.locator('#reader').is_hidden()

    # 검색으로 3호 찾기
    page.fill('#searchInput', '찍먹')
    page.wait_for_timeout(500)
    m['search_walk3'] = '혹시 평일 오후 2시' in page.inner_text('#searchResults')
    res['mobile'] = m
    ctx.close()

    # ---------- PC 1280×800 ----------
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, locale='ko-KR')
    page = ctx.new_page()
    page.on('pageerror', lambda e: pageerrors.append('pc:' + str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(1400)
    d = {}
    hero = page.locator('section.hero').bounding_box()
    quick = page.locator('.quick-menus').bounding_box()
    copy = page.locator('.hero-copy').bounding_box()
    d['hero'] = {k: round(v, 1) for k, v in hero.items()}
    d['quick'] = {k: round(v, 1) for k, v in quick.items()}
    d['quick_top_right'] = (quick['x'] > hero['x'] + hero['width'] / 2
                            and quick['y'] < hero['y'] + hero['height'] / 2)
    d['quick_inside_hero'] = (quick['x'] + quick['width'] <= hero['x'] + hero['width'] + 1
                              and quick['y'] + quick['height'] <= hero['y'] + hero['height'])
    d['quick_no_copy_overlap'] = quick['x'] >= copy['x'] + copy['width'] - 4
    d['one_row'] = len({round(page.locator('.quick-menus > *').nth(i).bounding_box()['y'], 1) for i in range(5)}) == 1
    d['walk_cards'] = page.locator('.walk-card').count()
    d['walk3_full_row'] = page.evaluate(
        "(() => { const a = document.querySelectorAll('.walk-card');"
        " const c = a[2].getBoundingClientRect(), p = a[0].getBoundingClientRect();"
        " return Math.round(c.width) > Math.round(p.width); })()")
    page.screenshot(path='downloads/naruteo-issue3-pc.png')
    page.locator('.icon-btn--shortcut').click()
    page.wait_for_selector('#modal:not([hidden])')
    page.wait_for_timeout(300)
    d['modal_pc_line'] = 'Ctrl+D' in page.inner_text('#modalBody')
    page.locator('.modal-close').click()
    page.wait_for_timeout(250)
    page.locator('#walkCard3').click()
    page.wait_for_timeout(1200)
    d['reader_open'] = page.locator('#reader').is_visible()
    d['reader_photos'] = page.locator('#walkArticle3 .walk-fig img').count()
    page.screenshot(path='downloads/naruteo-issue3-pc-reader.png')
    res['pc'] = d
    ctx.close()
    b.close()

res['console_errors'] = errors
res['page_errors'] = pageerrors
res['failed_requests'] = [u for u in failed if 'favicon' not in u][:8]
print(json.dumps(res, ensure_ascii=False, indent=1))
