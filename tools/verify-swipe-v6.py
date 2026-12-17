#!/usr/bin/env python3
"""나·루터 좌우 탭 스와이프 v6 검증 — 모바일 390×844.

사용: python3 tools/verify-swipe-v6.py [URL]
기본 URL: https://narouter.kr/?v=6
확인: 홈→동네이야기 68px 가벼운 드래그 · 동네이야기→맛집지도 빠른 플릭 ·
      세로 스크롤 · pointercancel 처리 · 콘솔/페이지 에러 없음
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'https://narouter.kr/?v=6'
OUT = 'downloads/naruteo-swipe-v6'
os.makedirs(OUT, exist_ok=True)
res = {}
errs, perrs, failed = [], [], []


def active_tab(page):
    return page.evaluate("(document.querySelector('.tabbar .tab.is-active') || {}).dataset ? document.querySelector('.tabbar .tab.is-active').dataset.tab : null")


def swipe(cdp, x0, y0, x1, y1, ms=250, steps=8):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y0}]})
    t0 = time.time()
    for i in range(1, steps + 1):
        target = t0 + (ms / 1000.0) * (i / steps)
        wait = target - time.time()
        if wait > 0:
            time.sleep(wait)
        x = x0 + (x1 - x0) * i / steps
        y = y0 + (y1 - y0) * i / steps
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]})
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})


with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    page = ctx.new_page()
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: perrs.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.goto(BASE, wait_until='networkidle')
    page.wait_for_timeout(1500)
    cdp = ctx.new_cdp_session(page)

    res['url'] = page.url
    res['title'] = page.title()
    res['scripts'] = page.evaluate("Array.from(document.querySelectorAll('script[src]')).map(s => s.getAttribute('src'))")
    res['css'] = page.evaluate("(document.querySelector('link[rel=stylesheet]') || {}).getAttribute ? document.querySelector('link[rel=stylesheet]').getAttribute('href') : null")
    res['start_tab'] = active_tab(page)
    res['h_overflow'] = page.evaluate('document.documentElement.scrollWidth - window.innerWidth')

    # 1) 홈 → 동네이야기: 68px 가벼운 드래그 (천천히 320ms)
    swipe(cdp, 320, 420, 252, 424, ms=320, steps=8)
    page.wait_for_timeout(700)
    res['after_light_drag_68px'] = active_tab(page)
    page.screenshot(path=f'{OUT}/01-after-light-drag.png')

    # 2) 동네이야기 → 맛집지도: 빠른 플릭 (50px, ~70ms)
    swipe(cdp, 320, 420, 270, 422, ms=70, steps=4)
    page.wait_for_timeout(700)
    res['after_fast_flick_50px'] = active_tab(page)
    page.screenshot(path=f'{OUT}/02-after-fast-flick.png')

    # 3) 세로 스크롤 — 맛집지도 탭 유지, scrollY 증가
    before = page.evaluate('window.scrollY')
    swipe(cdp, 200, 640, 200, 480, ms=260, steps=8)
    page.wait_for_timeout(600)
    res['vertical_scroll'] = {'before': before, 'after': page.evaluate('window.scrollY'), 'tab': active_tab(page)}

    # 4) 작은 가로 드래그(24px, 빠르지 않게) — 넘어가지 않고 스냅 복귀
    swipe(cdp, 200, 420, 176, 421, ms=260, steps=6)
    page.wait_for_timeout(600)
    res['small_drag_24px_tab'] = active_tab(page)

    # 5) pointercancel — 충분히 민 뒤 캔슬되면 정상 판정(다음 탭으로), 살짝 민 뒤 캔슬이면 복귀
    cancel_ok = page.evaluate("""() => {
      function fire(type, x, y, id) {
        var t = document.elementFromPoint(x, y) || document.body;
        t.dispatchEvent(new PointerEvent(type, {bubbles:true, cancelable:true, clientX:x, clientY:y, pointerId:id, pointerType:'touch', isPrimary:true, buttons:1}));
      }
      var st = document.getElementById('app');
      fire('pointerdown', 320, 420, 51);
      for (var i=1;i<=8;i++) fire('pointermove', 320 - 68*i/8, 420, 51);
      fire('pointercancel', 252, 420, 51);
      return true;
    }""")
    page.wait_for_timeout(700)
    res['pointercancel_68px_tab'] = active_tab(page)

    page.evaluate("""() => {
      function fire(type, x, y, id) {
        var t = document.elementFromPoint(x, y) || document.body;
        t.dispatchEvent(new PointerEvent(type, {bubbles:true, cancelable:true, clientX:x, clientY:y, pointerId:id, pointerType:'touch', isPrimary:true, buttons:1}));
      }
      fire('pointerdown', 200, 420, 52);
      for (var i=1;i<=4;i++) fire('pointermove', 200 - 10*i/4, 420, 52);
      fire('pointercancel', 190, 420, 52);
      return true;
    }""")
    page.wait_for_timeout(700)
    res['pointercancel_10px_tab'] = active_tab(page)
    page.screenshot(path=f'{OUT}/03-final.png')

    res['console_errors'] = errs
    res['page_errors'] = perrs
    res['request_failed'] = failed
    print(json.dumps(res, ensure_ascii=False, indent=1))
    ctx.close()
    b.close()
