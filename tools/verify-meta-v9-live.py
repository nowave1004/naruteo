#!/usr/bin/env python3
"""나·루터 1~5호 필명·작성일 라이브 검증 — 390×844 모바일 (https://narouter.kr/?v=9)
 · #walk1~#walk5: 상단 메타(작성자·날짜)·글 하단 서명을 기대값과 대조
 · data.js/app.js ?v=20261217-9 응답 200, 콘솔·페이지 에러 0
 · #walk5 메타 스크린샷 → downloads/narouter-walk5-meta-v9.png
"""
import json, os, urllib.request
from playwright.sync_api import sync_playwright

BASE = 'https://narouter.kr/?v=9'
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'downloads'))
os.makedirs(OUT, exist_ok=True)

EXPECT = {
    'walk1': ('나·루터 지킴이', '2026.12.05', '나·루터 지킴이 · 1호 동네 산책 — 양산 덕계 · 2026.12.05'),
    'walk2': ('나·루터 뱃사공', '2026.12.09', '나·루터 뱃사공 · 2호 동네 산책 — 양산 서창 · 2026.12.09'),
    'walk3': ('나·루터 지킴이', '2026.12.12', '나·루터 지킴이 · 3호 동네 쉼표 — 양산 덕계 · 2026.12.12'),
    'walk4': ('나·루터 뱃사공', '2026.12.15', '나·루터 뱃사공 · 4호 · 경북 포항 · 2026.12.15'),
    'walk5': ('나·루터 나그네', '2026.12.17', '나·루터 나그네 · 5호 진하 나들이 · 울산 울주 진하 · 2026.12.17'),
}
ART = {'walk1': '#walkArticle', 'walk2': '#walkArticle2', 'walk3': '#walkArticle3',
       'walk4': '#walkArticle4', 'walk5': '#walkArticle5'}


def head(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (verify)'})
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read()
            return {'status': r.status, 'bytes': len(body), 'has_v9_meta': b'\xeb\x82\x98\xc2\xb7\xeb\xa3\xa8\xed\x84\xb0' in body}
    except Exception as e:
        return {'error': str(e)}


res = {'assets': {}, 'posts': {}, 'ok': True}
res['assets']['data.js?v=20261217-9'] = head('https://narouter.kr/data.js?v=20261217-9')
res['assets']['app.js?v=20261217-9'] = head('https://narouter.kr/app.js?v=20261217-9')

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    errors = []
    for pid, (author, date, sign) in EXPECT.items():
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        cons, perr = [], []
        pg.on('console', lambda m: cons.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: perr.append(str(e)))
        pg.goto(f'{BASE}#{pid}', wait_until='networkidle')
        pg.wait_for_timeout(1000)
        art = pg.locator(ART[pid])
        meta = art.locator('.walk-meta span').all_inner_texts()
        sg = art.locator('.walk-sign').inner_text()
        imgs = art.locator('img')
        loaded = [imgs.nth(i).evaluate('i => i.complete && i.naturalWidth > 0') for i in range(imgs.count())]
        entry = {
            'hash': pg.evaluate('location.hash'),
            'reader_open': pg.locator('#reader').get_attribute('hidden') is None,
            'article_visible': art.is_visible(),
            'meta': meta,
            'sign': sg,
            'meta_ok': meta[:2] == [author, date],
            'sign_ok': sg == sign,
            'img_total': imgs.count(),
            'img_loaded': sum(1 for x in loaded if x),
            'h_overflow': pg.evaluate('document.documentElement.scrollWidth - window.innerWidth'),
            'console_errors': cons,
            'page_errors': perr,
        }
        if pid == 'walk5':
            art.locator('.walk-head').screenshot(path=os.path.join(OUT, 'narouter-walk5-meta-v9.png'))
        res['posts'][pid] = entry
        if not (entry['meta_ok'] and entry['sign_ok'] and entry['reader_open']
                and entry['h_overflow'] == 0 and not cons and not perr):
            res['ok'] = False
            errors.append(pid)
        ctx.close()
    b.close()

res['failed_posts'] = errors
print(json.dumps(res, ensure_ascii=False, indent=2))
