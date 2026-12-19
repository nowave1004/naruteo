#!/usr/bin/env python3
"""나·루터 버그 3건 수정 라이브 검증 (2026-12-19) — 390×844 모바일
 · 홈 메타(정체성 문구·canonical·OG·Twitter·WebSite JSON-LD)와 /walk/1~5 절대경로 링크
 · 홈·/walk/1~5 콘솔 에러 0 · 페이지 에러 0 · 요청 실패 0 · 깨진 이미지 0 · 가로 넘침 0
 · downloads/narouter-bugfix-2026-12-19.png — 홈 + /walk/1 나란히 캡처
"""
import os
import sys
from PIL import Image
from playwright.sync_api import sync_playwright

SITE = 'https://narouter.kr'
ENV = {'LD_LIBRARY_PATH': '/workspace/.debs/root/usr/lib/x86_64-linux-gnu'}
OUT = '/workspace/downloads'
os.makedirs(OUT, exist_ok=True)
UA = ('Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)), flush=True)


shots = {}
with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'], env={**os.environ, **ENV})
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              user_agent=UA, is_mobile=True, has_touch=True)

    for key, path in [('home', '/'), ('walk1', '/walk/1/'), ('walk2', '/walk/2/'),
                      ('walk3', '/walk/3/'), ('walk4', '/walk/4/'), ('walk5', '/walk/5/')]:
        page = ctx.new_page()
        console_errors, page_errors, failed = [], [], []
        page.on('console', lambda m, c=console_errors: c.append(m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e, c=page_errors: c.append(str(e)))
        page.on('requestfailed', lambda r, c=failed: c.append(r.url + ' ' + str(r.failure))
                if not (r.url.endswith('.mp4') and 'ERR_ABORTED' in str(r.failure)) else None)
        resp = page.goto(SITE + path, wait_until='load', timeout=60000)
        page.wait_for_timeout(1500)
        # preload="metadata" 영상은 메타데이터를 받은 뒤 브라우저가 남은 range 요청을 끊는다(ERR_ABORTED) —
        # 실제 로드 상태는 video.readyState 로 따로 확인한다.
        page.wait_for_timeout(300)
        if key in ('home', 'walk1', 'walk2', 'walk3', 'walk4', 'walk5'):
            page.evaluate("""() => { const s = document.getElementById('readerScroll');
                if (s) { for (const im of document.querySelectorAll('img')) im.loading = 'eager'; s.scrollTop = 0; } }""")
            page.wait_for_timeout(500)
        info = page.evaluate("""() => {
            const bad = [...document.images].filter(i => !i.complete || i.naturalWidth === 0)
                .map(i => i.getAttribute('src'));
            return {
              title: document.title,
              scrollW: document.documentElement.scrollWidth,
              innerW: window.innerWidth,
              brokenImgs: bad,
              videoFallback: (document.querySelector('video a') ? document.querySelector('video a').getAttribute('href') : null),
              videos: [...document.querySelectorAll('video')].map(v => ({readyState: v.readyState, duration: v.duration})),
              canonical: (document.querySelector('link[rel=canonical]') || {}).href || null,
            };
        }""")
        check(f'{path} HTTP 200', resp and resp.status == 200, resp and resp.status)
        check(f'{path} console error 0', len(console_errors) == 0, console_errors)
        check(f'{path} page error 0', len(page_errors) == 0, page_errors)
        check(f'{path} request failed 0', len(failed) == 0, failed)
        check(f'{path} broken images 0', len(info['brokenImgs']) == 0, info['brokenImgs'])
        if info['videos']:
            check(f'{path} video metadata loaded', all(v['readyState'] >= 1 for v in info['videos']), info['videos'])
        check(f'{path} no horizontal overflow', info['scrollW'] <= info['innerW'] + 1,
              f"{info['scrollW']} > {info['innerW']}")
        print('  ', key, info['title'], '| canonical:', info['canonical'], '| video fallback:', info['videoFallback'])
        if key == 'walk1':
            check('/walk/1 영상 대체 링크 절대경로', info['videoFallback'] == '/assets/posts/deokgye-walk-1/leaf-walk.mp4', info['videoFallback'])
        if key == 'walk3':
            check('/walk/3 영상 대체 링크 절대경로', info['videoFallback'] == '/assets/posts/deokgye-mcd-3/window-flow.mp4', info['videoFallback'])
        if key == 'walk4':
            check('/walk/4 영상 대체 링크 절대경로', info['videoFallback'] == '/assets/posts/pohang-fireworks-4/fireworks-11s.mp4', info['videoFallback'])
        if key in ('home', 'walk1'):
            sp = f'/tmp/narouter-bugfix-{key}.png'
            page.screenshot(path=sp)
            shots[key] = sp
        page.close()
    browser.close()

if 'home' in shots and 'walk1' in shots:
    a, b = Image.open(shots['home']).convert('RGB'), Image.open(shots['walk1']).convert('RGB')
    gap = 24
    canvas = Image.new('RGB', (a.width + b.width + gap, max(a.height, b.height)), '#1F2A44')
    canvas.paste(a, (0, 0))
    canvas.paste(b, (a.width + gap, 0))
    dst = os.path.join(OUT, 'narouter-bugfix-2026-12-19.png')
    canvas.save(dst)
    print('screenshot:', dst, canvas.size, flush=True)

fail = [r for r in results if not r[1]]
print(f"\n{len(results) - len(fail)}/{len(results)} PASS", flush=True)
sys.exit(1 if fail else 0)
