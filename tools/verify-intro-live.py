#!/usr/bin/env python3
"""나·루터 홈 첫 방문 배사공 해돋이 인트로(2.8초) 라이브 전수 검증 — 2026-12-19
https://narouter.kr 대상
 · 390×844 첫 방문: 인트로 표시 → ~1.4s 해돋이 중간 캡처 → 2.8s+ 자동 종료 → 홈 표시 → 재방문(새로고침) 스킵
 · 360×640 · 768×1024 · 1440×900: ?intro=1 재생·잘림 없음·자동 종료
 · 건너뛰기 버튼(44px+) 클릭 즉시 종료 · ESC·오버레이 클릭 즉시 종료
 · /walk/1/ 첫 방문: 인트로 없음
 · 콘솔 에러 0 · 페이지 에러 0 · 404 0 · 가로 넘침 0
 · downloads/narouter-intro-live-2026-12-19.png — 모바일 해돋이 중간 + PC 와이드 해돋이 + 종료 후 홈 3컷 나란히
"""
import os
import sys
from PIL import Image
from playwright.sync_api import sync_playwright

SITE = os.environ.get('INTRO_SITE', 'https://narouter.kr')
ENV = {'LD_LIBRARY_PATH': '/workspace/.debs/root/usr/lib/x86_64-linux-gnu'}
OUT = '/workspace/downloads'
TMP = '/workspace/tmp/intro-live'
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
UA = ('Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)), flush=True)


def attach(page):
    logs = {'console': [], 'pageerror': [], 'bad': []}
    page.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
    page.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
    return logs


STATE_JS = """() => {
  const ov = document.getElementById('introOverlay');
  const svg = document.getElementById('introScene');
  const res = {hasOverlay: !!ov, skip: document.documentElement.classList.contains('skip-intro'),
               lock: document.documentElement.classList.contains('intro-lock')};
  if (!ov || !svg) return res;
  res.display = getComputedStyle(ov).display;
  res.opacity = getComputedStyle(ov).opacity;
  res.vb = svg.getAttribute('viewBox');
  const active = [...svg.querySelectorAll(':scope > g')].find(g => getComputedStyle(g).display !== 'none');
  res.activeId = active ? active.id : null;
  const vw = window.innerWidth, vh = window.innerHeight;
  const box = sel => {
    const el = active && active.querySelector(sel);
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return {x: Math.round(r.x), y: Math.round(r.y), r: Math.round(r.right), b: Math.round(r.bottom),
            inside: r.x >= -1 && r.y >= -1 && r.right <= vw + 1 && r.bottom <= vh + 1};
  };
  res.logo = box('.js-intro-logo');
  res.boat = box('.js-intro-boat');
  res.pier = box('.js-intro-pier');
  const logo = active && active.querySelector('.js-intro-logo');
  res.logoOpacity = logo ? parseFloat(logo.getAttribute('opacity') || '0') : null;
  const vb = svg.viewBox.baseVal;
  res.vbAspect = vb && vb.height ? +(vb.width / vb.height).toFixed(3) : null;
  res.screenAspect = +(vw / vh).toFixed(3);
  return res;
}"""


def bounds_ok(st):
    return all(st.get(k) and st[k]['inside'] for k in ('logo', 'boat', 'pier'))


shots = {}
with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'], env={**os.environ, **ENV})

    # ── 1. 390×844 첫 방문 ───────────────────────────────────────────────
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              user_agent=UA, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    logs = attach(page)
    resp = page.goto(SITE + '/', wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(150)
    st = page.evaluate(STATE_JS)
    check('390×844 홈 HTTP 200', resp and resp.status == 200, resp and resp.status)
    check('390×844 첫 방문 인트로 표시', st.get('display') != 'none' and not st['skip'] and st['lock'], st)
    check('390×844 세로 구도', st.get('activeId') == 'introScenePortrait', st.get('activeId'))
    check('390×844 첫 프레임 잘림 없음', bounds_ok(st), st)
    page.wait_for_timeout(1250)   # 약 1.4s — 해돋이 올라오는 중
    mid = page.evaluate(STATE_JS)
    print('  mid:', mid, flush=True)
    check('390×844 1.4s 해돋이 로고 표시 중', (mid.get('logoOpacity') or 0) > 0.2, mid.get('logoOpacity'))
    check('390×844 1.4s 잘림 없음', bounds_ok(mid), mid)
    page.screenshot(path=f'{TMP}/mobile-mid.png')
    shots['mobile_mid'] = f'{TMP}/mobile-mid.png'
    page.wait_for_timeout(1750 + 550)   # 2.8s + 페이드 0.45s 경과
    after = page.evaluate("""() => {
        const ov = document.getElementById('introOverlay');
        return {display: getComputedStyle(ov).display, lock: document.documentElement.classList.contains('intro-lock'),
                seen: localStorage.getItem('narouter_intro_seen_v1'),
                bodyOverflow: getComputedStyle(document.body).overflow,
                scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
                title: document.title};
    }""")
    check('390×844 2.8s+ 자동 종료 후 홈 표시', after['display'] == 'none' and not after['lock'], after)
    check('390×844 종료 후 스크롤 잠금 해제', after['bodyOverflow'] != 'hidden', after)
    check('390×844 seen 저장', after['seen'] == '1', after)
    check('390×844 홈 가로 넘침 0', after['scrollW'] <= after['innerW'] + 1, after)
    page.screenshot(path=f'{TMP}/mobile-after.png')
    shots['mobile_after'] = f'{TMP}/mobile-after.png'
    # 홈 이미지 깨짐 0 — lazy 이미지를 eager로 바꿔 모두 로드한 뒤 확인(앞선 검증과 같은 방식)
    page.evaluate("() => { for (const im of document.querySelectorAll('img')) im.loading = 'eager'; }")
    page.wait_for_timeout(1500)
    broken = page.evaluate("() => [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.currentSrc || i.src)")
    check('390×844 홈 이미지 깨짐 0', len(broken) == 0, broken[:5])
    # 2번째 방문(새로고침) — 인트로 0ms
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(120)
    rev = page.evaluate(STATE_JS)
    check('390×844 재방문(새로고침) 인트로 안 뜸', rev.get('display') == 'none' and rev['skip'] and not rev['lock'], rev)
    check('390×844 console error 0', len(logs['console']) == 0, logs['console'])
    check('390×844 page error 0', len(logs['pageerror']) == 0, logs['pageerror'])
    check('390×844 404/요청 실패 0', len(logs['bad']) == 0, logs['bad'])
    ctx.close()

    # ── 2~4. 해상도별 ?intro=1 ───────────────────────────────────────────
    for (w, h, mobile, name, expect_scene) in [
        (360, 640, True, '360x640', 'introScenePortrait'),
        (768, 1024, True, '768x1024', 'introScenePortrait'),
        (1440, 900, False, '1440x900', 'introSceneWide'),
    ]:
        ctx = browser.new_context(viewport={'width': w, 'height': h},
                                  device_scale_factor=2 if mobile else 1,
                                  user_agent=UA if mobile else None,
                                  is_mobile=mobile, has_touch=mobile)
        page = ctx.new_page()
        logs = attach(page)
        resp = page.goto(SITE + '/?intro=1', wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(150)
        st = page.evaluate(STATE_JS)
        print(' ', name, st, flush=True)
        check(f'{name} HTTP 200', resp and resp.status == 200, resp and resp.status)
        check(f'{name} ?intro=1 재생', st.get('display') != 'none' and not st['skip'] and st.get('activeId') == expect_scene, st)
        check(f'{name} viewBox 비율 일치', st.get('vbAspect') and abs(st['vbAspect'] - st['screenAspect']) < 0.02,
              (st.get('vbAspect'), st.get('screenAspect')))
        check(f'{name} 시작 프레임 잘림 없음', bounds_ok(st), st)
        page.wait_for_timeout(1250)
        mid = page.evaluate(STATE_JS)
        check(f'{name} 해돋이 중 잘림 없음', bounds_ok(mid), mid)
        check(f'{name} 해돋이 로고 표시 중', (mid.get('logoOpacity') or 0) > 0.2, mid.get('logoOpacity'))
        if name == '1440x900':
            page.screenshot(path=f'{TMP}/pc-mid.png')
            shots['pc_mid'] = f'{TMP}/pc-mid.png'
        else:
            page.screenshot(path=f'{TMP}/{name}-mid.png')
        page.wait_for_timeout(1750 + 550)
        af = page.evaluate("""() => {
            const ov = document.getElementById('introOverlay');
            return {display: getComputedStyle(ov).display, lock: document.documentElement.classList.contains('intro-lock'),
                    scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth};
        }""")
        check(f'{name} 자동 종료', af['display'] == 'none' and not af['lock'], af)
        check(f'{name} 가로 넘침 0', af['scrollW'] <= af['innerW'] + 1, af)
        check(f'{name} console error 0', len(logs['console']) == 0, logs['console'])
        check(f'{name} page error 0', len(logs['pageerror']) == 0, logs['pageerror'])
        check(f'{name} 404 0', len(logs['bad']) == 0, logs['bad'])
        ctx.close()

    # ── 5. 건너뛰기 버튼 · ESC · 오버레이 클릭 즉시 종료 ─────────────────
    for mode in ['skip', 'esc', 'overlay']:
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                                  user_agent=UA, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        logs = attach(page)
        page.goto(SITE + '/?intro=1', wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(300)
        if mode == 'skip':
            box = page.query_selector('#introSkip').bounding_box()
            check('건너뛰기 버튼 44px 이상 · safe-area 안', box['width'] >= 44 and box['height'] >= 44
                  and box['x'] + box['width'] <= 390 and box['y'] + box['height'] <= 844, box)
            page.click('#introSkip')
        elif mode == 'esc':
            page.keyboard.press('Escape')
        else:
            page.mouse.click(195, 300)
        page.wait_for_timeout(120)
        af = page.evaluate("""() => {
            const ov = document.getElementById('introOverlay');
            return {display: getComputedStyle(ov).display, lock: document.documentElement.classList.contains('intro-lock')};
        }""")
        check(f'{mode} 즉시 종료', af['display'] == 'none' and not af['lock'], af)
        check(f'{mode} console error 0', len(logs['console']) == 0, logs['console'])
        ctx.close()

    # ── 6. /walk/1/ 첫 방문 인트로 없음 ──────────────────────────────────
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                              user_agent=UA, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    logs = attach(page)
    resp = page.goto(SITE + '/walk/1/', wait_until='load', timeout=60000)
    page.wait_for_timeout(600)
    w1 = page.evaluate("""() => ({
        overlay: !!document.getElementById('introOverlay'),
        introCss: !!document.querySelector('link[href*="intro.css"]'),
        introJs: !!document.querySelector('script[src*="intro.js"]'),
        lock: document.documentElement.classList.contains('intro-lock'),
        title: document.title})""")
    check('/walk/1/ HTTP 200', resp and resp.status == 200, resp and resp.status)
    check('/walk/1/ 첫 방문에도 인트로 없음', not w1['overlay'] and not w1['introCss'] and not w1['introJs'] and not w1['lock'], w1)
    check('/walk/1/ console error 0', len(logs['console']) == 0, logs['console'])
    check('/walk/1/ page error 0', len(logs['pageerror']) == 0, logs['pageerror'])
    check('/walk/1/ 404 0', len(logs['bad']) == 0, logs['bad'])
    ctx.close()

    browser.close()

# ── 3컷 나란히: 모바일 해돋이 중간 + PC 와이드 해돋이 + 종료 후 홈 ────────
if all(k in shots for k in ('mobile_mid', 'pc_mid', 'mobile_after')):
    H = 900
    gap = 24
    panels = []
    for k in ('mobile_mid', 'pc_mid', 'mobile_after'):
        im = Image.open(shots[k]).convert('RGB')
        w = int(round(im.width * H / im.height))
        panels.append(im.resize((w, H), Image.LANCZOS))
    total_w = sum(im.width for im in panels) + gap * (len(panels) - 1)
    canvas = Image.new('RGB', (total_w, H), '#1F2A44')
    x = 0
    for im in panels:
        canvas.paste(im, (x, 0))
        x += im.width + gap
    dst = os.path.join(OUT, 'narouter-intro-live-2026-12-19.png')
    canvas.save(dst, optimize=True)
    print('screenshot:', dst, canvas.size, flush=True)

fail = [r for r in results if not r[1]]
print(f"\n{len(results) - len(fail)}/{len(results)} PASS", flush=True)
sys.exit(1 if fail else 0)
