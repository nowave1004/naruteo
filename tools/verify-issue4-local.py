#!/usr/bin/env python3
"""4호(포항 불꽃) 로컬 확인 — 390 모바일 · 1280 PC.

- 대문: 1~4호 카드 4개 (PC 2×2), 모바일 히어로 제목 한 줄
- 리더: 4호 글 본문·11초 영상·상/하단 공유하기 버튼
- 깊은 링크(#walk1~#walk4)로 바로 열리는지
- 공유 버튼: 클립보드 값 + 토스트 문구
"""
import json, os
from playwright.sync_api import sync_playwright

URL = 'file:///workspace/work/naruteo/index.html'
OUT = 'work/tmp-issue4/preview'
os.makedirs(OUT, exist_ok=True)
res = {}
errs, perrs = [], []

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])

    # ---------- 모바일 390×844 ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR',
                        permissions=['clipboard-read', 'clipboard-write'])
    page = ctx.new_page()
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: perrs.append(str(e)))
    page.goto(URL, wait_until='load')
    page.wait_for_timeout(1200)

    res['hero_title'] = page.inner_text('.hero-title')
    res['hero_title_lines'] = page.evaluate("""() => {
        const el = document.querySelector('.hero-title');
        const r = el.getClientRects()[0];
        const cs = getComputedStyle(el);
        return {h: Math.round(el.getBoundingClientRect().height),
                lh: parseFloat(cs.lineHeight), fs: cs.fontSize, w: Math.round(r.width)};
    }""")
    res['hero_sub'] = page.inner_text('.hero-sub')
    res['hero_box_h'] = round(page.locator('section.hero').bounding_box()['height'], 1)
    res['walk_section_top'] = round(page.locator('#walk').bounding_box()['y'], 1)
    res['h_overflow'] = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    res['cards'] = page.eval_on_selector_all('.walk-card', 'els => els.map(e => e.id)')
    res['card4_title'] = page.inner_text('#walkCard4 .walk-card-title')
    page.screenshot(path=f'{OUT}/m390-home.png')

    # 4호 카드 → 리더
    page.locator('#walkCard4').scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.locator('#walkCard4').click()
    page.wait_for_selector('#reader:not([hidden])', timeout=4000)
    page.wait_for_timeout(900)
    res['reader_tag'] = page.inner_text('#readerTag')
    res['walk4_visible'] = page.locator('#walkArticle4').is_visible()
    res['walk4_title'] = page.inner_text('#walk4-title')
    res['url_hash'] = page.evaluate('location.hash')
    res['walk4_imgs'] = page.eval_on_selector_all('#walkArticle4 img',
        "els => els.map(e => ({src: e.getAttribute('src').split('/').pop(), w: e.naturalWidth}))")
    res['video'] = page.eval_on_selector('#walkArticle4 video', """v => ({
        src: v.currentSrc.split('/').pop(), dur: v.duration, w: v.videoWidth, h: v.videoHeight,
        muted: v.muted, volume: v.volume, controls: v.controls,
        hasAudioTrack: (v.mozHasAudio !== undefined ? v.mozHasAudio : null)})""")
    res['video_ready'] = page.eval_on_selector('#walkArticle4 video',
        'v => new Promise(r => { if (v.readyState >= 1) r(v.readyState); else v.addEventListener("loadedmetadata", () => r(v.readyState), {once:true}); })')
    res['share_btns_walk4'] = page.eval_on_selector_all('#walkArticle4 [data-act="share"]',
        'els => els.map(e => e.textContent.trim())')
    res['share_btns_all'] = page.eval_on_selector_all('.walk-share', 'els => els.length')
    page.screenshot(path=f'{OUT}/m390-walk4-top.png')
    res['share_box_top'] = page.locator('#walkArticle4 .walk-share-row--top .walk-share').bounding_box()
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = 1500')
    page.wait_for_timeout(500)
    page.screenshot(path=f'{OUT}/m390-walk4-video.png')

    # 하단 공유 버튼 모양 (토스트 없이)
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(400)
    res['share_box_bottom'] = page.locator('#walkArticle4 .walk-share-row--bottom .walk-share').bounding_box()
    res['share_bottom_visible_clean'] = page.locator('#walkArticle4 .walk-share-row--bottom').is_visible()
    page.screenshot(path=f'{OUT}/m390-walk4-bottom-clean.png')

    # 공유 버튼 (상단)
    page.click('#walkArticle4 .walk-share-row--top [data-act="share"]')
    page.wait_for_timeout(500)
    res['toast'] = page.inner_text('#toast') if page.is_visible('#toast') else None
    try:
        res['clipboard'] = page.evaluate('navigator.clipboard.readText()')
    except Exception as e:
        res['clipboard'] = 'read-failed: %s' % e
    page.screenshot(path=f'{OUT}/m390-walk4-share-toast.png')
    # 하단 공유 버튼
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(400)
    res['share_bottom_visible'] = page.locator('#walkArticle4 .walk-share-row--bottom').is_visible()
    page.screenshot(path=f'{OUT}/m390-walk4-bottom.png')

    # 1호·2호·3호 상단/하단 버튼 존재
    res['share_counts'] = page.evaluate("""() => {
        const out = {};
        ['walk1','walk2','walk3','walk4'].forEach(id => {
            const art = document.querySelector('[data-article="'+id+'"]');
            out[id] = {
              top: !!art.querySelector('.walk-share-row--top [data-act="share"]'),
              bottom: !!art.querySelector('.walk-share-row--bottom [data-act="share"]'),
              post: [...art.querySelectorAll('[data-act="share"]')].map(b => b.dataset.post)
            };
        });
        return out;
    }""")


    # '다른 이야기 이어 보기' — 4개 글 모두 3장씩, 누르면 그 글로
    res['more_cards'] = page.evaluate("""() => {
        const out = {};
        document.querySelectorAll('.walk-more-list').forEach(box => {
            out[box.dataset.own] = [...box.querySelectorAll('.walk-more-card')].map(b => ({
                post: b.dataset.post,
                no: b.querySelector('.walk-more-no').textContent,
                name: b.querySelector('.walk-more-name').textContent.slice(0, 18),
                img: b.querySelector('img').naturalWidth
            }));
        });
        return out;
    }""")
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(400)
    res['more_box_visible'] = page.locator('#walkArticle4 .walk-more').is_visible()
    page.screenshot(path=f'{OUT}/m390-walk4-more.png')
    # 4호 → 1호 카드 이동
    page.click('#walkArticle4 .walk-more-card[data-post="walk1"]')
    page.wait_for_timeout(900)
    res['more_jump'] = {
        'reader': page.locator('#reader').is_visible(),
        'article1': page.locator('#walkArticle').is_visible(),
        'tag': page.inner_text('#readerTag'),
        'hash': page.evaluate('location.hash'),
        'scrollTop': page.evaluate("document.querySelector('#readerScroll').scrollTop"),
    }
    page.screenshot(path=f'{OUT}/m390-more-jump-walk1.png')
    page.go_back()
    page.wait_for_timeout(700)
    res['back_to_walk4'] = {'tag': page.inner_text('#readerTag'),
                            'article4': page.locator('#walkArticle4').is_visible(),
                            'hash': page.evaluate('location.hash')}

    # 뒤로가기 → 해시 정리
    page.click('.reader-back')
    page.wait_for_timeout(600)
    res['reader_closed'] = page.locator('#reader').is_hidden()
    res['hash_after_back'] = page.evaluate('location.hash')

    # 깊은 링크 직접 접속
    deep = {}
    for n in (1, 2, 3, 4):
        pg = ctx.new_page()
        pg.goto(f'{URL}#walk{n}', wait_until='load')
        pg.wait_for_timeout(900)
        deep[f'walk{n}'] = {
            'reader': pg.locator('#reader').is_visible(),
            'article': pg.locator(f'#walkArticle{n if n != 1 else ""}').is_visible(),
            'tag': pg.inner_text('#readerTag'),
            'hash': pg.evaluate('location.hash'),
            'state': pg.evaluate('history.state && history.state.v && history.state.v.id'),
        }
        if n == 4:
            pg.screenshot(path=f'{OUT}/m390-deeplink-walk4.png')
        # 뒤로가기: 리더가 닫히는지
        pg.go_back()
        pg.wait_for_timeout(500)
        deep[f'walk{n}']['closed_by_back'] = pg.locator('#reader').is_hidden()
        pg.close()
    res['deeplinks'] = deep

    ctx.close()

    # ---------- PC 1280×800 ----------
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, locale='ko-KR')
    page = ctx.new_page()
    page.on('pageerror', lambda e: perrs.append(str(e)))
    page.goto(URL, wait_until='load')
    page.wait_for_timeout(1200)
    boxes = page.eval_on_selector_all('.walk-card', """els => els.map(e => {
        const r = e.getBoundingClientRect();
        return {id: e.id, x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)};
    })""")
    res['pc_cards'] = boxes
    rows = {}
    for bx in boxes:
        rows.setdefault(bx['y'], []).append(bx['id'])
    res['pc_rows'] = rows
    res['pc_h_overflow'] = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    page.locator('#walk').screenshot(path=f'{OUT}/pc1280-walk.png')
    page.screenshot(path=f'{OUT}/pc1280-home.png')

    # PC 공유 버튼 (4호)
    page.locator('#walkCard4').click()
    page.wait_for_selector('#reader:not([hidden])', timeout=4000)
    page.wait_for_timeout(800)
    res['pc_url_hash'] = page.evaluate('location.hash')
    page.screenshot(path=f'{OUT}/pc1280-walk4-top.png')
    page.eval_on_selector('#readerScroll', 'el => el.scrollTop = el.scrollHeight')
    page.wait_for_timeout(400)
    page.screenshot(path=f'{OUT}/pc1280-walk4-bottom.png')
    ctx.close()
    b.close()

res['console_errors'] = errs
res['page_errors'] = perrs
print(json.dumps(res, ensure_ascii=False, indent=1))
