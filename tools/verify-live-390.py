#!/usr/bin/env python3
"""나·루터 라이브 검증 — 390×844 모바일 (2호 글 · 대문/배너 '+ 바로가기' 버튼·모달)"""
import json, os, sys
from playwright.sync_api import sync_playwright

BASE = 'https://narouter.kr/?verify=2ho'
OUT = 'downloads/naruteo-issue2'
os.makedirs(OUT, exist_ok=True)
res = {}
errors, pageerrors, failed = [], [], []

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='ko-KR',
                              permissions=['clipboard-read', 'clipboard-write'])
    page = ctx.new_page()
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: pageerrors.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(1200)

    # 1) 대문 문구
    res['title'] = page.title()
    res['hero_title'] = page.inner_text('.hero-title')
    res['hero_sub'] = page.inner_text('.hero-sub')
    res['hero_latin'] = page.inner_text('.hero-latin')
    res['h_overflow'] = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')

    # 2) 대문 포스터 우측 상단 '+ 바로가기'
    hero = page.locator('section.hero')
    hb = hero.bounding_box()
    btn = page.locator('.shortcut-btn--hero')
    bb = btn.bounding_box()
    res['hero_box'] = {k: round(v, 1) for k, v in hb.items()}
    res['hero_btn_box'] = {k: round(v, 1) for k, v in bb.items()}
    res['hero_btn_inside'] = (bb['x'] >= hb['x'] and bb['y'] >= hb['y']
                              and bb['x'] + bb['width'] <= hb['x'] + hb['width']
                              and bb['y'] + bb['height'] <= hb['y'] + hb['height'])
    res['hero_btn_right_gap'] = round(hb['x'] + hb['width'] - (bb['x'] + bb['width']), 1)
    res['hero_btn_top_gap'] = round(bb['y'] - hb['y'], 1)
    res['hero_btn_text'] = page.inner_text('.shortcut-btn--hero').strip()
    page.screenshot(path=f'{OUT}/01-home-hero-390.png')

    # 3) 버튼 → 모달
    btn.click()
    page.wait_for_selector('#modal:not([hidden])', timeout=4000)
    page.wait_for_timeout(300)
    modal_txt = page.inner_text('#modalBody')
    res['modal_open'] = page.is_visible('#modalBody')
    for key, needle in {
        'has_no_warning': '앱 설치 경고창 없이',
        'has_chrome': '홈 화면에 추가' in modal_txt and '바로가기 만들기' in modal_txt,
        'has_samsung': '현재 페이지 추가' in modal_txt and '홈 화면' in modal_txt,
        'has_iphone': '공유(□↑)' in modal_txt,
        'has_copy': 'https://narouter.kr/' in modal_txt,
    }.items():
        res[key] = bool(needle)
    res['modal_text'] = modal_txt
    res['url_after_open'] = page.url
    page.screenshot(path='downloads/naruteo-issue2-shortcut-live.png')

    # 4) 주소 복사
    page.click('[data-act="copy-url"]')
    page.wait_for_timeout(400)
    res['toast_after_copy'] = page.inner_text('#toast') if page.is_visible('#toast') else None
    try:
        res['clipboard'] = page.evaluate('navigator.clipboard.readText()')
    except Exception as e:
        res['clipboard'] = 'read-failed: %s' % e

    # 5) 닫기 → 홈 유지
    page.click('.modal-close')
    page.wait_for_timeout(400)
    res['modal_closed'] = page.locator('#modal').is_hidden()
    res['home_still_active'] = page.locator('#view-home').evaluate("el => el.classList.contains('is-active')")

    # 6) 2호 카드 → 리더
    page.locator('#walkCard2').scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    res['walk2_card_title'] = page.inner_text('#walkCard2 .walk-card-title')
    page.screenshot(path=f'{OUT}/02-home-two-cards-390.png')
    page.locator('#walkCard2').click()
    page.wait_for_selector('#reader:not([hidden])', timeout=4000)
    page.wait_for_timeout(900)
    res['reader_tag'] = page.inner_text('#readerTag')
    res['article2_visible'] = page.locator('#walkArticle2').is_visible()
    res['article1_hidden'] = page.locator('#walkArticle').is_hidden()
    res['article2_title'] = page.inner_text('#walk2-title')
    imgs = page.eval_on_selector_all('#walkArticle2 img',
        "els => els.map(e => ({src: e.getAttribute('src'), w: e.naturalWidth, h: e.naturalHeight}))")
    res['article2_images'] = imgs
    res['article2_imgs_ok'] = all(i['w'] > 0 for i in imgs) and len(imgs) == 3
    res['article2_paras'] = page.eval_on_selector_all('#walkArticle2 p', 'els => els.length')
    res['article2_para_font'] = page.eval_on_selector('#walkArticle2 > p',
        "el => getComputedStyle(el).fontSize + ' / ' + getComputedStyle(el).lineHeight")
    res['article2_has_shop_name'] = '두찜' in page.inner_text('#walkArticle2')
    res['article2_exclaim'] = page.inner_text('.walk-exclaim')
    res['reader_h_overflow'] = page.evaluate(
        "document.querySelector('#readerScroll').scrollWidth - document.querySelector('#readerScroll').clientWidth")
    page.screenshot(path=f'{OUT}/03-issue2-top-390.png')
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = 980')
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/04-issue2-photos-390.png')
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/05-issue2-ending-390.png')

    # 7) 뒤로가기 버튼 → 홈
    page.click('.reader-back')
    page.wait_for_timeout(600)
    res['reader_closed_by_back'] = page.locator('#reader').is_hidden()
    res['home_after_back'] = page.locator('#view-home').evaluate("el => el.classList.contains('is-active')")

    # 8) 1호 카드도 그대로 열리는지
    page.locator('#walkCard').scroll_into_view_if_needed()
    page.locator('#walkCard').click()
    page.wait_for_timeout(700)
    res['walk1_ok'] = page.locator('#walkArticle').is_visible() and page.locator('#walkArticle2').is_hidden()
    res['walk1_tag'] = page.inner_text('#readerTag')
    page.click('.reader-back')
    page.wait_for_timeout(500)

    # 9) 배너(뗏목) 우측 상단 바로가기 — 동네이야기 탭
    page.locator('.tabbar .tab[data-tab="board"]').click()
    page.wait_for_timeout(900)
    res['banner_visible'] = page.locator('#raftBanner').evaluate("el => getComputedStyle(el).opacity")
    res['banner_btn_visible'] = page.locator('.shortcut-btn--banner').is_visible()
    rb = page.locator('#raftBanner').bounding_box()
    sb = page.locator('.shortcut-btn--banner').bounding_box()
    res['banner_btn_box'] = {k: round(v, 1) for k, v in sb.items()}
    res['banner_btn_inside'] = (sb['x'] >= rb['x'] and sb['y'] >= rb['y']
                                and sb['x'] + sb['width'] <= rb['x'] + rb['width'])
    page.screenshot(path=f'{OUT}/06-board-banner-btn-390.png')
    page.click('.shortcut-btn--banner')
    page.wait_for_selector('#modal:not([hidden])', timeout=4000)
    page.wait_for_timeout(300)
    res['banner_modal_open'] = page.is_visible('#modalBody')
    page.screenshot(path=f'{OUT}/07-board-banner-modal-390.png')
    page.go_back()
    page.wait_for_timeout(500)
    res['modal_closed_by_browser_back'] = page.locator('#modal').is_hidden()

    # 10) 홈으로 돌아와 배너 버튼 숨김 확인
    page.locator('.tabbar .tab[data-tab="home"]').click()
    page.wait_for_timeout(700)
    res['home_banner_btn_hidden'] = page.locator('.shortcut-btn--banner').is_hidden()
    res['home_hero_btn_visible'] = page.locator('.shortcut-btn--hero').is_visible()

    # 11) 라이브 파일/해더
    page.goto('https://narouter.kr/manifest.json', wait_until='networkidle')
    res['manifest'] = page.evaluate('JSON.parse(document.body.innerText).display')
    res['console_errors'] = errors
    res['page_errors'] = pageerrors
    res['failed_requests'] = failed
    ctx.close()
    browser.close()

print(json.dumps(res, ensure_ascii=False, indent=1))
