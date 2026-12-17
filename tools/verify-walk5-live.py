#!/usr/bin/env python3
"""나·루터 5호(#walk5) 라이브 검증 — 390×844 모바일 (https://narouter.kr)
 · 대문 ?v=8: 동네 산책 카드 5장·5호 제목/부제/썸네일/링크
 · #walk5: 본문 문단·사진 9장 실제 로드, 공유 버튼(클립보드/토스트), 이어보기 카드 4장
 · 콘솔·페이지 에러 0, 가로 넘침 0, data/app.js?v=20261217-8 응답 200
 · 스크린샷 → downloads/narouter-walk5-home.png, downloads/narouter-walk5-detail.png
"""
import json, os, urllib.request
from playwright.sync_api import sync_playwright

HOME = 'https://narouter.kr/?v=8'
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'downloads'))
os.makedirs(OUT, exist_ok=True)

res = {'assets': {}, 'cards': [], 'walk5': {}, 'errors': {}}


def head(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (verify)'})
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read()
            return {'status': r.status, 'bytes': len(body), 'has_walk5': b'walk5' in body}
    except Exception as e:
        return {'error': str(e)}


res['assets']['data.js?v=20261217-8'] = head('https://narouter.kr/data.js?v=20261217-8')
res['assets']['app.js?v=20261217-8'] = head('https://narouter.kr/app.js?v=20261217-8')
res['assets']['thumb-auto-tent.jpg'] = head('https://narouter.kr/assets/posts/jinha-walk-5/thumb-auto-tent.jpg')
res['assets']['4-convenience-yasik.jpg'] = head('https://narouter.kr/assets/posts/jinha-walk-5/4-convenience-yasik.jpg')

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR',
                        permissions=['clipboard-read', 'clipboard-write'])
    con, perr, failed = [], [], []

    def hook(pg):
        pg.on('console', lambda m: con.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: perr.append(str(e)))
        pg.on('requestfailed', lambda r: None if (r.failure or '').find('ABORTED') >= 0
              else failed.append(f'{r.url} :: {r.failure}'))

    home = ctx.new_page(); hook(home)
    home.goto(HOME, wait_until='networkidle')
    home.wait_for_timeout(1200)
    for i in (1, 2, 3, 4, 5):
        sel = '#walkCard' + ('' if i == 1 else str(i))
        c = home.locator(sel)
        res['cards'].append({
            'id': sel,
            'tag': c.locator('.walk-card-tag').inner_text(),
            'title': c.locator('.walk-card-title').inner_text(),
            'sub': c.locator('.walk-card-sub').inner_text(),
            'thumb': c.locator('img').get_attribute('src'),
            'thumb_loaded': c.locator('img').evaluate('i => i.complete && i.naturalWidth > 0'),
        })
    res['home_h_overflow'] = home.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    # 대문 캡처는 5호 카드가 화면 가운데 오도록 스크롤 (탭바에 가리지 않게)
    home.evaluate("document.getElementById('walkCard5').scrollIntoView({block:'center'})")
    home.wait_for_timeout(700)
    home.screenshot(path=os.path.join(OUT, 'narouter-walk5-home.png'))

    # 카드 눌러 상세로 (사용자 동선)
    home.locator('#walkCard5').click()
    home.wait_for_timeout(900)
    res['click_open'] = {
        'reader_visible': home.locator('#reader').get_attribute('hidden') is None,
        'tag': home.locator('#readerTag').inner_text(),
        'hash': home.evaluate('location.hash'),
        'walk5_visible': home.locator('#walkArticle5').is_visible(),
    }
    home.locator('#walkArticle5 .walk-share').first.click()
    home.wait_for_timeout(600)
    try:
        clip = home.evaluate('navigator.clipboard.readText()')
    except Exception as e:
        clip = f'ERR {e}'
    res['share_top'] = {'clipboard': clip,
                        'toast': home.locator('#toast').inner_text() if home.locator('#toast').is_visible() else ''}
    home.close()

    pg = ctx.new_page(); hook(pg)
    pg.goto('https://narouter.kr/?v=8#walk5', wait_until='networkidle')
    pg.wait_for_timeout(1400)
    art = pg.locator('#walkArticle5')
    art.evaluate("el => el.scrollIntoView()")
    pg.wait_for_timeout(600)
    paras = [t.inner_text() for t in art.locator('p').all()
             if t.get_attribute('class') in (None, 'walk-ending', 'walk-exclaim')]
    res['walk5'] = {
        'visible': art.is_visible(),
        'reader_tag': pg.locator('#readerTag').inner_text(),
        'eyebrow': art.locator('.walk-eyebrow').inner_text(),
        'title': art.locator('.walk-title').inner_text(),
        'sub': art.locator('.walk-sub').inner_text(),
        'meta': art.locator('.walk-meta').inner_text().replace('\n', ' | '),
        'para_count': len(paras),
        'first_para': paras[0] if paras else '',
        'last_para': paras[-1] if paras else '',
        'convenience_para': [x for x in paras if '편의점 털음' in x],
        'figs': art.locator('figure').count(),
        'imgs': [i.get_attribute('src') for i in art.locator('figure img').all()],
        'imgs_broken': art.evaluate("[...document.querySelectorAll('#walkArticle5 figure img')].filter(i => i.complete && i.naturalWidth === 0).length"),
        'share_buttons': art.locator('.walk-share').count(),
        'more_cards': art.locator('.walk-more-card').count(),
        'more_titles': [t.inner_text().replace('\n', ' / ') for t in art.locator('.walk-more-card').all()],
        'h_overflow': pg.evaluate('document.documentElement.scrollWidth - window.innerWidth'),
    }
    # 사진9(마지막 사진)까지 스크롤해 로드 여부 확인 후 상단 화면 캡처
    pg.evaluate("document.getElementById('readerScroll').scrollTop = 0")
    pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT, 'narouter-walk5-detail.png'))
    pg.evaluate("document.getElementById('readerScroll').scrollTop = document.getElementById('readerScroll').scrollHeight * 0.45")
    pg.wait_for_timeout(700)
    res['walk5']['imgs_broken_after_scroll'] = art.evaluate("[...document.querySelectorAll('#walkArticle5 figure img')].filter(i => i.complete && i.naturalWidth === 0).length")
    pg.evaluate("document.getElementById('readerScroll').scrollTop = document.getElementById('readerScroll').scrollHeight")
    pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, 'narouter-walk5-detail-ending.png'))
    res['walk5']['imgs_broken_end'] = art.evaluate("[...document.querySelectorAll('#walkArticle5 figure img')].filter(i => i.complete && i.naturalWidth === 0).length")
    pg.close()

    res['errors'] = {'console': con, 'page': perr, 'requestfailed': failed}
    b.close()

print(json.dumps(res, ensure_ascii=False, indent=2))
