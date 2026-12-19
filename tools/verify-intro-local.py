#!/usr/bin/env python3
"""나·루터 홈 첫 방문 배사공 해돋이 인트로(2.3초 · 쑤욱 열림 줌아웃 퇴장 · 스킵) 로컬 검증 — 2026-12-19
로컬 정적 서버(http://127.0.0.1:8899) 대상으로 4개 해상도·재방문·스킵·/walk/1/을 확인한다.
"""
import os
import sys
from playwright.sync_api import sync_playwright

BASE = os.environ.get('INTRO_BASE', 'http://127.0.0.1:8899')
OUT = os.environ.get('INTRO_OUT', '/workspace/tmp/intro-local')
os.makedirs(OUT, exist_ok=True)
ENV = {'LD_LIBRARY_PATH': '/workspace/.debs/root/usr/lib/x86_64-linux-gnu'}

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)), flush=True)


def attach(page):
    logs = {'console': [], 'pageerror': [], 'failed': [], 'bad': []}
    page.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
    page.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
    return logs


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'], env={**os.environ, **ENV})

    # ── 1. 390×844 첫 방문 → 중간 캡처 → 자동 종료 → 재방문 skip ─────────
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    logs = attach(page)
    page.goto(BASE + '/', wait_until='domcontentloaded')
    page.wait_for_timeout(120)
    st = page.evaluate("""() => {
        const ov = document.getElementById('introOverlay');
        const cs = getComputedStyle(ov);
        return {display: cs.display, opacity: cs.opacity,
                lock: document.documentElement.classList.contains('intro-lock'),
                skip: document.documentElement.classList.contains('skip-intro'),
                vb: document.getElementById('introScene').getAttribute('viewBox')};
    }""")
    check('390×844 첫 방문 인트로 표시', st['display'] != 'none' and not st['skip'] and st['lock'], st)
    page.wait_for_timeout(1300)   # ~1.4s: 해돋이 올라오는 중
    page.screenshot(path=f'{OUT}/390-mid.png')
    mid = page.evaluate("""() => {
        const ov = document.getElementById('introOverlay');
        const active = [...document.querySelectorAll('#introScene > g')].find(g => getComputedStyle(g).display !== 'none');
        const logo = active.querySelector('.js-intro-logo');
        const svg = document.getElementById('introScene');
        const vb = svg.viewBox.baseVal;
        return {opacity: getComputedStyle(ov).opacity, logoOpacity: logo.getAttribute('opacity'),
                vb: [vb.x, vb.y, vb.width, vb.height]};
    }""")
    print('  mid state:', mid)
    check('390×844 중간 해돋이 로고 표시 중', float(mid['logoOpacity'] or 0) > 0, mid)
    page.wait_for_timeout(1000)  # 2.3s + 줌아웃 0.38s 지난 뒤
    page.wait_for_timeout(500)
    after = page.evaluate("""() => {
        const ov = document.getElementById('introOverlay');
        return {display: getComputedStyle(ov).display, lock: document.documentElement.classList.contains('intro-lock'),
                seen: localStorage.getItem('narouter_intro_seen_v1'),
                scrollY: window.scrollY, bodyOverflow: getComputedStyle(document.body).overflow};
    }""")
    check('390×844 자동 종료 후 홈 표시', after['display'] == 'none' and not after['lock'], after)
    check('390×844 종료 후 스크롤 잠금 해제', after['bodyOverflow'] != 'hidden', after)
    check('390×844 seen 저장', after['seen'] == '1', after)
    page.screenshot(path=f'{OUT}/390-after.png')
    # 재방문
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(150)
    rev = page.evaluate("""() => {
        const ov = document.getElementById('introOverlay');
        return {display: getComputedStyle(ov).display, skip: document.documentElement.classList.contains('skip-intro'),
                lock: document.documentElement.classList.contains('intro-lock')};
    }""")
    check('390×844 재방문 시 인트로 0ms 스킵', rev['display'] == 'none' and rev['skip'] and not rev['lock'], rev)
    check('390×844 console error 0', len(logs['console']) == 0, logs['console'])
    check('390×844 page error 0', len(logs['pageerror']) == 0, logs['pageerror'])
    check('390×844 404/요청 실패 0', len(logs['bad']) == 0, logs['bad'])
    ctx.close()

    # ── 2~4. 각 해상도 ?intro=1 재생 확인 ────────────────────────────────
    for (w, h, mobile, name) in [(360, 640, True, '360x640'), (768, 1024, True, '768x1024'),
                                 (1440, 900, False, '1440x900')]:
        ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if w < 1000 else 1,
                                  is_mobile=mobile, has_touch=mobile)
        page = ctx.new_page()
        logs = attach(page)
        page.goto(BASE + '/?intro=1', wait_until='domcontentloaded')
        page.wait_for_timeout(150)
        st = page.evaluate("""() => {
            const ov = document.getElementById('introOverlay');
            const svg = document.getElementById('introScene');
            const active = [...document.querySelectorAll('#introScene > g')].find(g => getComputedStyle(g).display !== 'none');
            const bb = svg.getBoundingClientRect();
            const parts = {};
            for (const sel of ['.js-intro-logo', '.js-intro-boat']) {
                const r = active.querySelector(sel).getBoundingClientRect();
                parts[sel] = {x: Math.round(r.x), y: Math.round(r.y), r: Math.round(r.right), b: Math.round(r.bottom),
                              w: Math.round(r.width), h: Math.round(r.height)};
            }
            return {display: getComputedStyle(ov).display, skip: document.documentElement.classList.contains('skip-intro'),
                    vb: svg.getAttribute('viewBox'), svgBox: {w: Math.round(bb.width), h: Math.round(bb.height)},
                    activeId: active.id, parts};
        }""")
        print(' ', name, st)
        check(f'{name} ?intro=1 인트로 재생', st['display'] != 'none' and not st['skip'] and st['activeId'] == ('introSceneWide' if w >= h else 'introScenePortrait'), st)
        page.wait_for_timeout(1350)
        page.screenshot(path=f'{OUT}/{name}-mid.png')
        page.wait_for_timeout(2400)
        after = page.evaluate("""() => {
            const ov = document.getElementById('introOverlay');
            return {display: getComputedStyle(ov).display, lock: document.documentElement.classList.contains('intro-lock'),
                    scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth};
        }""")
        check(f'{name} 자동 종료', after['display'] == 'none' and not after['lock'], after)
        check(f'{name} 가로 넘침 0', after['scrollW'] <= after['innerW'] + 1, after)
        check(f'{name} console error 0', len(logs['console']) == 0, logs['console'])
        check(f'{name} page error 0', len(logs['pageerror']) == 0, logs['pageerror'])
        check(f'{name} 404 0', len(logs['bad']) == 0, logs['bad'])
        ctx.close()

    # ── 5. 건너뛰기 · ESC · 오버레이 클릭 ───────────────────────────────
    for mode in ['skip', 'esc', 'overlay']:
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        logs = attach(page)
        page.goto(BASE + '/?intro=1', wait_until='domcontentloaded')
        page.wait_for_timeout(300)
        if mode == 'skip':
            btn = page.query_selector('#introSkip')
            box = btn.bounding_box()
            label = btn.inner_text().strip()
            check('스킵 버튼 문구 = 스킵', label == '스킵', label)
            check('스킵 버튼 44px 이상', box['width'] >= 44 and box['height'] >= 44, box)
            page.click('#introSkip')
        elif mode == 'esc':
            page.keyboard.press('Escape')
        else:
            page.mouse.click(195, 300)
        page.wait_for_timeout(120)
        after = page.evaluate("""() => {
            const ov = document.getElementById('introOverlay');
            return {display: getComputedStyle(ov).display, lock: document.documentElement.classList.contains('intro-lock')};
        }""")
        check(f'{mode} 즉시 종료', after['display'] == 'none' and not after['lock'], after)
        check(f'{mode} console error 0', len(logs['console']) == 0, logs['console'])
        ctx.close()

    # ── 6. /walk/1/ 첫 방문 인트로 없음 ──────────────────────────────────
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    logs = attach(page)
    page.goto(BASE + '/walk/1/', wait_until='load')
    page.wait_for_timeout(800)
    w1 = page.evaluate("""() => ({overlay: !!document.getElementById('introOverlay'),
        introCss: !!document.querySelector('link[href*="intro.css"]'), introJs: !!document.querySelector('script[src*="intro.js"]')})""")
    check('/walk/1/ 인트로 없음', not w1['overlay'] and not w1['introCss'] and not w1['introJs'], w1)
    check('/walk/1/ console error 0', len(logs['console']) == 0, logs['console'])
    check('/walk/1/ 404 0', len(logs['bad']) == 0, logs['bad'])
    ctx.close()

    browser.close()

fail = [r for r in results if not r[1]]
print(f"\n{len(results) - len(fail)}/{len(results)} PASS")
sys.exit(1 if fail else 0)
