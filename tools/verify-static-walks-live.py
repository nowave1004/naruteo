#!/usr/bin/env python3
"""나·루터 /walk/{n}/ 정적 페이지 라이브 검증 — 390×844 모바일
 · JS 없이 HTML 에 제목·OG·필명·날짜·본문이 들어 있는지(curl) + 브라우저 렌더 확인
 · 디자인(리더 바·카드·이미지·영상)·공유 버튼(클립보드)·뒤로가기·이어보기 링크
 · 대문 카드 클릭 → /walk/{n}/, 예전 #walk{n} → /walk/{n}/ 리다이렉트
"""
import json
import os
import urllib.request
from playwright.sync_api import sync_playwright

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'downloads'))
os.makedirs(OUT, exist_ok=True)
SITE = 'https://narouter.kr'

EXPECT = {
    '1': ('차로만 지나치던 덕계 육교, 올라가 본 적 있으신가요?', '나·루터 지킴이', '2026.12.05',
          'https://narouter.kr/assets/posts/deokgye-walk-1/overpass-blur.jpg'),
    '5': ('남편이 가출을 했어요.', '나·루터 나그네', '2026.12.17',
          'https://narouter.kr/assets/posts/jinha-walk-5/thumb-auto-tent.jpg'),
}

res = {'raw_html': {}, 'pages': {}, 'home': {}, 'ok': True}


def raw(n):
    with urllib.request.urlopen(urllib.request.Request(f'{SITE}/walk/{n}/', headers={'User-Agent': 'Mozilla/5.0'}), timeout=45) as r:
        body = r.read().decode('utf-8')
    t, a, d, img = EXPECT[n]
    return {
        'status': r.status,
        'bytes': len(body),
        'title_in_html': f'<title>{t} — 나·루터</title>' in body,
        'og_title': f'<meta property="og:title" content="{t}">' in body,
        'og_image': f'<meta property="og:image" content="{img}">' in body,
        'og_url': f'<meta property="og:url" content="{SITE}/walk/{n}/">' in body,
        'canonical': f'<link rel="canonical" href="{SITE}/walk/{n}/">' in body,
        'author_in_html': a in body,
        'date_in_html': d in body,
        'paragraphs': body.count('<p>'),
        'jsonld': '"@type": "BlogPosting"' in body,
        'img_tags': body.count('<img '),
    }


for n in EXPECT:
    res['raw_html'][n] = raw(n)
    if not all(res['raw_html'][n].values() if k != 'bytes' else True for k in res['raw_html'][n]):
        res['ok'] = False

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR',
                        permissions=['clipboard-read', 'clipboard-write'])
    for n, (title, author, date, img) in EXPECT.items():
        pg = ctx.new_page()
        cons, perr = [], []
        pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: perr.append(str(e)))
        pg.goto(f'{SITE}/walk/{n}/', wait_until='networkidle')
        pg.wait_for_timeout(800)
        art = pg.locator('article.walk-article')
        # 본문 끝까지 내리며 lazy 이미지 모두 불러오게
        for frac in (0.25, 0.5, 0.75, 1.0):
            pg.evaluate(f"document.getElementById('readerScroll').scrollTo(0, document.getElementById('readerScroll').scrollHeight*{frac})")
            pg.wait_for_timeout(450)
        imgs = art.locator('img')
        total = imgs.count()
        loaded = sum(1 for i in range(total) if imgs.nth(i).evaluate('i => i.complete && i.naturalWidth > 0'))
        pg.evaluate("document.getElementById('readerScroll').scrollTo(0,0)")
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(OUT, f'narouter-walk{n}-static-top.png'))
        d = {
            'title': pg.title(),
            'h1': art.locator('h1.walk-title').inner_text(),
            'meta': art.locator('.walk-meta span').all_inner_texts(),
            'reader_tag': pg.locator('.reader-tag').inner_text(),
            'back_href': pg.locator('a.reader-back').get_attribute('href'),
            'brand_href': pg.locator('a.reader-brand').get_attribute('href'),
            'more_hrefs': pg.locator('a.walk-more-card').evaluate_all('a => a.map(x => x.getAttribute("href"))'),
            'imgs': [total, loaded],
            'video': art.locator('video').count(),
            'overflow': pg.evaluate('document.documentElement.scrollWidth - window.innerWidth'),
            'bar_h': round(pg.locator('.reader-bar').bounding_box()['height'], 1),
            'console_errors': cons, 'page_errors': perr,
        }
        pg.locator('[data-share]').first.click()
        pg.wait_for_timeout(400)
        try:
            d['clipboard'] = pg.evaluate('navigator.clipboard.readText()')
        except Exception as e:
            d['clipboard'] = 'ERR ' + str(e)
        d['toast'] = pg.locator('#toast').inner_text()
        # 이어보기 카드 클릭 → 그 글 페이지
        pg.locator('a.walk-more-card').first.click()
        pg.wait_for_load_state('networkidle')
        pg.wait_for_timeout(400)
        d['more_click_url'] = pg.url
        d['more_click_h1'] = pg.locator('h1.walk-title').inner_text()
        if d['h1'] != title or d['meta'][:2] != [author, date] or d['clipboard'] != f'{SITE}/walk/{n}/' \
                or d['overflow'] != 0 or cons or perr or loaded < total - 0:
            res['ok'] = False
            d['flags'] = 'check'
        res['pages'][n] = d
        pg.close()

    # 대문 → 카드 클릭, 예전 해시 리다이렉트
    pg = ctx.new_page()
    pg.goto(f'{SITE}/?v=10', wait_until='networkidle')
    pg.wait_for_timeout(700)
    res['home']['cards'] = pg.locator('a.walk-card').evaluate_all('a => a.map(x => [x.id, x.getAttribute("href")])')
    pg.locator('#walkCard5').click()
    pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(400)
    res['home']['card5_click'] = {'url': pg.url, 'h1': pg.locator('h1.walk-title').inner_text()}
    pg.goto(f'{SITE}/?v=10#walk1', wait_until='networkidle'); pg.wait_for_timeout(900)
    res['home']['hash_redirect'] = {'url': pg.url, 'h1': pg.locator('h1.walk-title').inner_text()}
    for k in ('card5_click', 'hash_redirect'):
        if not res['home'][k]['url'].endswith('/walk/5/' if k == 'card5_click' else '/walk/1/'):
            res['ok'] = False
    b.close()

print(json.dumps(res, ensure_ascii=False, indent=1))
