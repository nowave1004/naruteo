#!/usr/bin/env python3
"""4호 라이브 검증 — https://narouter.kr/ (PC 1280×800 · 모바일 390×844).

확인: 2×2 카드 · 모바일 대문 1줄 제목/(NA)(ROUTER) · 4호 글(사진 4·11초 영상·원음) ·
     1~4호 딥링크 직접 접속 · 공유하기(클립보드+토스트) · 다른 이야기 이어 보기 · 1호 예고 박스 제거
스크린샷: downloads/naruteo-issue4-pc.png, downloads/naruteo-issue4-mobile.png (+보조 컷)
"""
import json, os
from playwright.sync_api import sync_playwright

BASE = 'https://narouter.kr/'
OUT = 'downloads'
os.makedirs(OUT, exist_ok=True)
res = {}
errs, perrs, failed = [], [], []

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])

    # ================= PC 1280×800 =================
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, locale='ko-KR')
    page = ctx.new_page()
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: perrs.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(1500)

    res['pc_title'] = page.title()
    boxes = page.eval_on_selector_all('.walk-card', """els => els.map(e => {
        const r = e.getBoundingClientRect();
        return {id: e.id, x: Math.round(r.x), y: Math.round(r.y),
                w: Math.round(r.width), h: Math.round(r.height)};
    })""")
    res['pc_cards'] = boxes
    rows = {}
    for bx in boxes:
        rows.setdefault(bx['y'], []).append(bx['id'])
    res['pc_rows'] = rows
    res['pc_card4_title'] = page.inner_text('#walkCard4 .walk-card-title')
    res['pc_overflow'] = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    res['pc_hero_h'] = page.evaluate("Math.round(document.querySelector('section.hero').getBoundingClientRect().height)")
    page.screenshot(path=f'{OUT}/naruteo-issue4-pc.png')
    page.locator('#walk').screenshot(path=f'{OUT}/naruteo-issue4-pc-walk-cards.png')

    # PC에서 4호 글 열기
    page.locator('#walkCard4').click()
    page.wait_for_selector('#reader:not([hidden])', timeout=5000)
    page.wait_for_timeout(1200)
    res['pc_walk4_hash'] = page.evaluate('location.hash')
    res['pc_walk4_video'] = page.eval_on_selector('#walkArticle4 video',
        'v => ({dur: v.duration, w: v.videoWidth, h: v.videoHeight, muted: v.muted})')
    page.screenshot(path=f'{OUT}/naruteo-issue4-pc-walk4-top.png')
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/naruteo-issue4-pc-walk4-bottom.png')
    ctx.close()

    # ================= 모바일 390×844 =================
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR',
                        permissions=['clipboard-read', 'clipboard-write'])
    page = ctx.new_page()
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: perrs.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(1500)

    res['m_hero_title'] = page.inner_text('.hero-title')
    res['m_hero_lines'] = page.evaluate("""() => {
        const e = document.querySelector('.hero-title'), css = getComputedStyle(e);
        return {h: Math.round(e.getBoundingClientRect().height), lh: Math.round(parseFloat(css.lineHeight)),
                fs: css.fontSize, lines: Math.round(e.getBoundingClientRect().height / parseFloat(css.lineHeight))};
    }""")
    res['m_hero_sub'] = page.inner_text('.hero-sub')
    res['m_hero_h'] = page.evaluate("Math.round(document.querySelector('section.hero').getBoundingClientRect().height)")
    res['m_walk_top'] = page.evaluate("Math.round(document.querySelector('#walk').getBoundingClientRect().y)")
    res['m_overflow'] = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    res['m_cards'] = page.eval_on_selector_all('.walk-card', 'els => els.map(e => e.id)')
    res['m_card2_thumb'] = page.get_attribute('#walkCard2 img', 'src')
    res['m_card4_thumb'] = page.get_attribute('#walkCard4 img', 'src')
    # 4호 카드가 첫 화면에 보이는지 (스크롤 없이)
    res['m_card4_in_first_view'] = page.evaluate("""() => {
        const r = document.querySelector('#walkCard4').getBoundingClientRect();
        return r.top < window.innerHeight;
    }""")

    # 4호 글
    page.locator('#walkCard4').scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    page.locator('#walkCard4').click()
    page.wait_for_selector('#reader:not([hidden])', timeout=5000)
    page.wait_for_timeout(1200)
    res['m_reader_tag'] = page.inner_text('#readerTag')
    res['m_hash'] = page.evaluate('location.hash')
    res['m_walk4_title'] = page.inner_text('#walk4-title')
    res['m_walk4_imgs'] = page.eval_on_selector_all('#walkArticle4 img',
        "els => els.map(e => ({f: e.getAttribute('src').split('/').pop(), w: e.naturalWidth}))")
    res['m_walk4_video'] = page.eval_on_selector('#walkArticle4 video', """v => ({
        src: v.currentSrc.split('/').pop(), dur: v.duration, w: v.videoWidth, h: v.videoHeight,
        muted: v.muted, volume: v.volume, controls: v.controls, err: v.error && v.error.code})""")
    res['m_share_top_text'] = page.inner_text('#walkArticle4 .walk-share-row--top .walk-share')
    res['m_share_bottom_text'] = page.inner_text('#walkArticle4 .walk-share-row--bottom .walk-share')
    page.screenshot(path=f'{OUT}/naruteo-issue4-mobile.png')

    # 영상 재생 확인(오디오 트랙 포함) — 1초 재생 후 시간이 흐르는지
    res['m_play'] = page.evaluate("""() => new Promise(r => {
        const v = document.querySelector('#walkArticle4 video');
        v.muted = false;
        const t0 = v.currentTime;
        v.play().then(() => setTimeout(() => { const t = v.currentTime; v.pause();
            r({played: t > t0, t: Math.round(t * 10) / 10, dur: v.duration}); }, 1200))
          .catch(e => r({played: false, err: String(e)}));
    })""")
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = 1500')
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/naruteo-issue4-mobile-video.png')

    # 공유하기 (상단)
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = 0')
    page.wait_for_timeout(300)
    page.click('#walkArticle4 .walk-share-row--top [data-act="share"]')
    page.wait_for_timeout(600)
    res['m_toast'] = page.inner_text('#toast') if page.is_visible('#toast') else None
    try:
        res['m_clipboard'] = page.evaluate('navigator.clipboard.readText()')
    except Exception as e:
        res['m_clipboard'] = 'read-failed: %s' % e
    page.screenshot(path=f'{OUT}/naruteo-issue4-mobile-share.png')

    # 다른 이야기 이어 보기
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(500)
    res['m_more_visible'] = page.locator('#walkArticle4 .walk-more').is_visible()
    res['m_more_cards'] = page.eval_on_selector_all('#walkArticle4 .walk-more-card',
        "els => els.map(e => e.dataset.post + '|' + e.innerText.replace(/\\n/g, ' ').slice(0, 26))")
    page.screenshot(path=f'{OUT}/naruteo-issue4-mobile-more.png')
    page.click('#walkArticle4 .walk-more-card[data-post="walk2"]')
    page.wait_for_timeout(1000)
    res['m_more_jump'] = {'tag': page.inner_text('#readerTag'), 'hash': page.evaluate('location.hash'),
                          'scrollTop': page.evaluate("document.querySelector('#readerScroll').scrollTop"),
                          'article2': page.locator('#walkArticle2').is_visible()}
    # 1호 예고 박스 없음
    res['m_walknext_gone'] = page.evaluate("document.querySelectorAll('.walk-next').length") == 0
    # 1호 공유 버튼
    page.goto(BASE + '#walk1', wait_until='networkidle')
    page.wait_for_selector('#reader:not([hidden])', timeout=5000)
    page.wait_for_timeout(1000)
    res['m_walk1_tag'] = page.inner_text('#readerTag')
    res['m_walk1_share'] = page.locator('#walkArticle .walk-share').count()
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(400)
    page.screenshot(path=f'{OUT}/naruteo-issue4-mobile-walk1-bottom.png')

    # 1~4호 딥링크 직접 접속
    deep = {}
    for n in (1, 2, 3, 4):
        pg = ctx.new_page()
        pg.goto(f'{BASE}#walk{n}', wait_until='networkidle')
        pg.wait_for_timeout(1100)
        deep[f'walk{n}'] = {
            'reader': pg.locator('#reader').is_visible(),
            'tag': pg.inner_text('#readerTag'),
            'hash': pg.evaluate('location.hash'),
            'state': pg.evaluate('history.state && history.state.v && history.state.v.id'),
            'title': pg.inner_text(f'#walk{n}-title') if pg.locator(f'#walk{n}-title').count() else pg.inner_text('.walk-title'),
        }
        if n in (2, 4):
            pg.screenshot(path=f'{OUT}/naruteo-issue4-mobile-deeplink-walk{n}.png')
        pg.go_back()
        pg.wait_for_timeout(600)
        deep[f'walk{n}']['closed_by_back'] = pg.locator('#reader').is_hidden()
        pg.close()
    res['deep_links'] = deep
    ctx.close()
    b.close()

res['console_errors'] = errs
res['page_errors'] = perrs
res['failed_requests'] = failed
print(json.dumps(res, ensure_ascii=False, indent=1))
