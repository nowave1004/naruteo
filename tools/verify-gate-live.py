#!/usr/bin/env python3
"""나·루터 임시 오픈 준비 PIN 잠금 게이트 + 매 방문 해돋이 인트로 라이브 검증 — 2026-12-20
https://narouter.kr 대상 (390×844)
 · 잠금 상태: / · /walk/5/ · /walk/1~4 → 게이트가 화면 전체를 덮고 본문 display:none, 콘솔·페이지 에러 0, 404 0
 · 잠금 중 인트로·본문 비노출(게이트 뒤에서 인트로 재생 안 함) · 가로 넘침 0
 · 틀린 번호(00000000): '입장 번호가 맞지 않습니다' + 흔들림, 잠금 유지
 · 보기/숨기기 토글 · Enter 제출
 · 해제 경로: localStorage 'narouter:gate' = 해시 토큰 저장 후 새로고침 → 게이트 사라짐
   - 홈: 해돋이 인트로가 바로 재생(스킵 버튼·2.3초 자동 종료·잔여 transform 0) → 홈 표시
   - 같은 컨텍스트에서 새로고침 #2: 인트로 다시 재생(매 방문 재생) · 콘솔·페이지 에러 0
   - /walk/5/: 게이트 없이 글 본문 정상 표시(인트로 없음) · 콘솔·페이지 에러 0
 · 평문 PIN은 스크립트에 없다 — gate.js·HTML에는 SHA-256 해시(16진 64자)만 있는지 확인
 · downloads/narouter-gate-locked.png — 잠금 홈(390×844) 스크린샷
"""
import hashlib
import os
import sys
from playwright.sync_api import sync_playwright

SITE = os.environ.get('GATE_SITE', 'https://narouter.kr')
ENV = {'LD_LIBRARY_PATH': '/workspace/.debs/root/usr/lib/x86_64-linux-gnu'}
OUT = '/workspace/downloads'
TMP = '/workspace/tmp/gate-live'
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
UA = ('Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36')
VW, VH = 390, 844
HASH = 'ac4fea6e3a1dce99ffc9c2e091d5c27f72586770eea8efa8e37faca233039f3e'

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


def no_logs(name, logs):
    check(f'{name}: 콘솔 에러 0', len(logs['console']) == 0, logs['console'])
    check(f'{name}: 페이지 에러 0', len(logs['pageerror']) == 0, logs['pageerror'])
    check(f'{name}: 4xx/5xx 0', len(logs['bad']) == 0, logs['bad'])


def new_ctx(browser):
    return browser.new_context(viewport={'width': VW, 'height': VH}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale='ko-KR', user_agent=UA)


STATE_JS = """() => {
  const d = document.documentElement;
  const g = document.getElementById('nrGate');
  const ov = document.getElementById('introOverlay');
  const body = document.body;
  const out = {
    gateLocked: d.classList.contains('gate-locked'),
    skipIntro: d.classList.contains('skip-intro'),
    introLock: d.classList.contains('intro-lock'),
    gate: !!g,
    bodyDisplay: body ? getComputedStyle(body).display : null,
    token: null,
    overlay: !!ov,
    overlayDisplay: ov ? getComputedStyle(ov).display : null,
    gateCss: !!document.querySelector('link[href*="gate.css"]'),
    gateJs: !!document.querySelector('script[src*="gate.js"]'),
  };
  try { out.token = localStorage.getItem('narouter:gate'); } catch (e) {}
  if (g) {
    const r = g.getBoundingClientRect();
    out.rect = [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)];
    out.position = getComputedStyle(g).position;
    out.title = (document.getElementById('nrGateTitle') || {}).textContent || '';
    out.sub = (document.getElementById('nrGateSub') || {}).textContent || '';
    out.pill = (g.querySelector('.nr-gate-pill') || {}).textContent || '';
    out.btn = (document.getElementById('nrGateBtn') || {}).textContent || '';
    const inp = document.getElementById('nrGateInput');
    out.inputType = inp ? inp.type : null;
    out.inputMode = inp ? inp.getAttribute('inputmode') : null;
    out.msg = (document.getElementById('nrGateMsg') || {}).textContent || '';
    out.msgOpacity = document.getElementById('nrGateMsg') ? getComputedStyle(document.getElementById('nrGateMsg')).opacity : null;
    out.shake = document.getElementById('nrGateField') ? document.getElementById('nrGateField').classList.contains('is-shake') : null;
  }
  return out;
}"""

INTRO_STATE_JS = """() => {
  const ov = document.getElementById('introOverlay');
  if (!ov) return {overlay: false};
  const cs = getComputedStyle(ov);
  const active = [...document.querySelectorAll('#introScene > g')].find(g => getComputedStyle(g).display !== 'none');
  const logo = active ? active.querySelector('.js-intro-logo') : null;
  return {overlay: true, display: cs.display, opacity: parseFloat(cs.opacity),
          leaving: ov.classList.contains('is-leaving'), done: ov.classList.contains('is-done'),
          logoOpacity: logo ? parseFloat(logo.getAttribute('opacity') || '0') : null,
          skipBtn: !!document.getElementById('introSkip'),
          transform: ov.style.transform || '',
          introLock: document.documentElement.classList.contains('intro-lock')};
}"""


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'], env={**os.environ, **ENV})

    # ── 1. 잠금 홈 ────────────────────────────────────────────────
    ctx = new_ctx(browser)
    page = ctx.new_page()
    logs = attach(page)
    page.goto(SITE + '/', wait_until='domcontentloaded')
    page.wait_for_timeout(200)
    st = page.evaluate(STATE_JS)
    check('라이브 홈: 잠금(gate-locked · 본문 display:none)', st['gateLocked'] and st['bodyDisplay'] == 'none', st)
    check('라이브 홈: 게이트 전체 화면(fixed 390×844)', st['gate'] and st['position'] == 'fixed' and st['rect'] == [0, 0, VW, VH], st.get('rect'))
    check('라이브 홈: 게이트 문구', st['title'] == '비공개 테스트 중입니다' and st['sub'] == '입장 번호를 입력해 주세요'
          and '오픈 준비 중' in st['pill'] and st['btn'] == '입장하기', st)
    check('라이브 홈: type=password · inputmode=numeric', st['inputType'] == 'password' and st['inputMode'] == 'numeric', st)
    check('라이브 홈: gate.css·gate.js 로드', st['gateCss'] and st['gateJs'], st)
    check('라이브 홈: 잠금 중 인트로 숨김', st['skipIntro'] and not st['introLock'] and st['overlayDisplay'] == 'none', st)
    check('라이브 홈: 잠금 중 토큰 없음', st['token'] is None, st['token'])
    check('라이브 홈: 가로 넘침 0', page.evaluate('document.documentElement.scrollWidth - window.innerWidth') <= 0)
    page.screenshot(path=os.path.join(OUT, 'narouter-gate-locked.png'))
    page.screenshot(path=os.path.join(TMP, 'home-locked.png'))
    # 평문 PIN 없음 — 참조한 gate.js·HTML엔 SHA-256 해시만
    js_src = page.evaluate("() => fetch('/assets/gate.js?v=20261220-1').then(r => r.text())")
    check('gate.js: SHA-256 해시 상수 1개만 대조(평문 PIN 미저장)', js_src.count(HASH) == 1 and len(js_src) > 500, len(js_src))
    html_src = page.evaluate("() => fetch('/').then(r => r.text())")
    check('홈 HTML: GATE:HEAD 해시 1개 · gate.css/js 연결', html_src.count(HASH) == 1 and 'GATE:HEAD' in html_src and '/assets/gate.js' in html_src)
    no_logs('라이브 홈 잠금', logs)

    # ── 2. 틀린 번호 ─────────────────────────────────────────────
    page.fill('#nrGateInput', '00000000')
    page.keyboard.press('Enter')
    page.wait_for_timeout(400)
    st = page.evaluate(STATE_JS)
    check('라이브 틀린 번호: 오류 문구 표시', st['msg'] == '입장 번호가 맞지 않습니다' and st['msgOpacity'] == '1', st)
    check('라이브 틀린 번호: 흔들림 + 잠금 유지 + 토큰 없음', st['shake'] and st['gateLocked'] and st['gate'] and st['token'] is None, st)
    page.screenshot(path=os.path.join(TMP, 'home-wrong.png'))
    # 보기/숨기기
    page.click('#nrGateEye')
    t1 = page.evaluate("() => ({type: document.getElementById('nrGateInput').type, label: document.getElementById('nrGateEye').textContent})")
    check('라이브 보기 토글: text · 숨기기', t1 == {'type': 'text', 'label': '숨기기'}, t1)
    page.click('#nrGateEye')
    t2 = page.evaluate("() => ({type: document.getElementById('nrGateInput').type, label: document.getElementById('nrGateEye').textContent})")
    check('라이브 숨기기 토글: password · 보기', t2 == {'type': 'password', 'label': '보기'}, t2)
    no_logs('라이브 홈 잠금(상호작용 후)', logs)
    ctx.close()

    # ── 3. /walk/5/ · /walk/1~4 잠금 ─────────────────────────────
    ctx = new_ctx(browser)
    page = ctx.new_page()
    logs = attach(page)
    page.goto(SITE + '/walk/5/', wait_until='domcontentloaded')
    page.wait_for_timeout(200)
    st = page.evaluate(STATE_JS)
    check('라이브 /walk/5/: 잠금 · 게이트 전체 화면 · 본문 숨김', st['gateLocked'] and st['bodyDisplay'] == 'none' and st['gate'] and st['rect'] == [0, 0, VW, VH], st)
    check('라이브 /walk/5/: 인트로 없음', not st['overlay'])
    page.screenshot(path=os.path.join(TMP, 'walk5-locked.png'))
    no_logs('라이브 /walk/5/ 잠금', logs)
    for n in range(1, 5):
        page.goto(f'{SITE}/walk/{n}/', wait_until='domcontentloaded')
        page.wait_for_timeout(120)
        st = page.evaluate(STATE_JS)
        check(f'라이브 /walk/{n}/ 잠금', st['gateLocked'] and st['bodyDisplay'] == 'none' and st['gate'] and st['rect'] == [0, 0, VW, VH], st)
    no_logs('라이브 /walk/1~4 잠금', logs)
    ctx.close()

    # ── 4. 해제(토큰 + 새로고침) 홈: 인트로 재생 → 새로고침 #2 또 재생 ──
    ctx = new_ctx(browser)
    page = ctx.new_page()
    logs = attach(page)
    page.goto(SITE + '/', wait_until='domcontentloaded')
    page.wait_for_timeout(150)
    check('라이브 해제 전: 잠금', page.evaluate("() => document.documentElement.classList.contains('gate-locked')"))
    page.evaluate("(h) => localStorage.setItem('narouter:gate', h)", HASH)
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(150)
    st = page.evaluate(STATE_JS)
    check('라이브 해제 #1: 게이트 없음 · 본문 표시', (not st['gateLocked']) and (not st['gate']) and st['bodyDisplay'] != 'none' and st['token'] == HASH, st)
    iv = page.evaluate(INTRO_STATE_JS)
    check('라이브 해제 #1: 인트로 즉시 표시(스킵 버튼 있음)', iv['overlay'] and iv['display'] != 'none' and not iv['done'] and iv['introLock'] and iv['skipBtn'], iv)
    page.wait_for_timeout(1000)
    iv_mid = page.evaluate(INTRO_STATE_JS)
    check('라이브 해제 #1: 해돋이 재생 중(로고 상승)', 0 < iv_mid['logoOpacity'] <= 1, iv_mid)
    page.screenshot(path=os.path.join(TMP, 'home-intro-mid.png'))
    page.wait_for_timeout(2000)
    iv_end = page.evaluate(INTRO_STATE_JS)
    check('라이브 해제 #1: 자동 종료(쑤욱 열림) · 잔여 transform 0', iv_end['display'] == 'none' and iv_end['done'] and not iv_end['introLock'] and iv_end['transform'] == '', iv_end)
    hv = page.evaluate("() => { const h = document.querySelector('.site-header'); return h ? Math.round(h.getBoundingClientRect().height) : 0; }")
    check('라이브 해제 #1: 홈 헤더 정상 표시', hv > 0, hv)
    page.screenshot(path=os.path.join(TMP, 'home-after-intro.png'))
    no_logs('라이브 해제 #1(홈)', logs)

    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(150)
    st2 = page.evaluate(STATE_JS)
    iv2 = page.evaluate(INTRO_STATE_JS)
    check('라이브 해제 #2(새로고침): 게이트 없음', (not st2['gateLocked']) and (not st2['gate']), st2)
    check('라이브 해제 #2(새로고침): 인트로 다시 재생 시작(매 방문)', iv2['overlay'] and iv2['display'] != 'none' and not iv2['done'] and iv2['introLock'] and not st2['skipIntro'], iv2)
    page.wait_for_timeout(1000)
    iv2_mid = page.evaluate(INTRO_STATE_JS)
    check('라이브 해제 #2: 해돋이 재생 중', 0 < iv2_mid['logoOpacity'] <= 1, iv2_mid)
    page.wait_for_timeout(2000)
    iv2_end = page.evaluate(INTRO_STATE_JS)
    check('라이브 해제 #2: 자동 종료', iv2_end['display'] == 'none' and iv2_end['done'], iv2_end)
    no_logs('라이브 해제 #2(홈)', logs)
    ctx.close()

    # ── 5. 해제 /walk/5/ ─────────────────────────────────────────
    ctx = new_ctx(browser)
    page = ctx.new_page()
    logs = attach(page)
    page.goto(SITE + '/walk/5/', wait_until='domcontentloaded')
    page.wait_for_timeout(120)
    page.evaluate("(h) => localStorage.setItem('narouter:gate', h)", HASH)
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(300)
    st = page.evaluate(STATE_JS)
    check('라이브 /walk/5/ 해제: 게이트 없음 · 리더 본문 표시', (not st['gateLocked']) and (not st['gate']) and st['bodyDisplay'] != 'none', st)
    rd = page.evaluate("() => { const r = document.querySelector('.reader'); const a = document.querySelector('.walk-article h1.walk-title'); return {visible: r && getComputedStyle(r).display !== 'none', title: a ? a.textContent.trim() : null, h: a ? Math.round(a.getBoundingClientRect().height) : 0}; }")
    check('라이브 /walk/5/ 해제: 글 제목 정상 표시', rd['visible'] and rd['title'] == '남편이 가출을 했어요.' and rd['h'] > 0, rd)
    check('라이브 /walk/5/ 해제: 인트로 없음', page.evaluate("() => !document.getElementById('introOverlay')"))
    page.screenshot(path=os.path.join(TMP, 'walk5-unlocked.png'))
    no_logs('라이브 /walk/5/ 해제', logs)
    ctx.close()

    browser.close()

passed = sum(1 for _, ok, _ in results if ok)
print(f'\n==== {passed}/{len(results)} PASS ====')
sys.exit(0 if passed == len(results) else 1)
