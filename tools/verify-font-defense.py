#!/usr/bin/env python3
"""나·루터 인앱 글꼴 배율 방어 검증 — 2026-12-23

사용:
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-font-defense.py local
  ... python3 tools/verify-font-defense.py live

검증 항목 (360×800 · DPR 2 · 모바일)
· local: 로컬 HTTP 200 (/portfolio/, portfolio.css?v=20261223-fontdef, 1~8호)
· live : https://narouter.kr/portfolio/ HTTP 200 · 라이브 HTML 이 ?v=20261223-fontdef 를 참조하고
         라이브 CSS 에 text-size-adjust:100% 가 실제로 내려오는지
· CSS: font-size 에 rem/em 0건 · html/body text-size-adjust:100% 존재
· 기본(100%): 가로 넘침 0 · 콘솔/페이지 에러 0 · 스크린샷 downloads/narutr-fontdef-100-360.png
· 루트 20px 시험: html font-size:20px 로 올려도 계산 글자 크기 변화 0(px 고정 확인)
· 글꼴 130% 확대 시험(WebView textZoom 모사: 모든 요소의 계산 font-size 를 ×1.3):
    가로 넘침 0 · 카드/행 내부 넘침 0 · 글자 요소가 화면/카드 밖으로 잘리지 않음
    · 스크린샷 downloads/narutr-fontdef-zoom-360.png
· 상세 페이지(/portfolio/6/) 기본 가로 넘침 0 · text-size-adjust 적용 확인
"""
import functools
import os
import sys
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PORT = 8899
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
OUT = '/workspace/downloads'
CSS_Q = '20261223-fontdef'

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(QuietHandler, directory=ROOT)
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


FONT_JS = """
(sel) => {
  const out = {};
  for (const s of sel) {
    const el = document.querySelector(s);
    out[s] = el ? getComputedStyle(el).fontSize : null;
  }
  return out;
}
"""

SCALE_JS = """
(factor) => {
  const els = Array.from(document.querySelectorAll('body *'));
  const base = [];
  for (const el of els) {
    const cs = getComputedStyle(el);
    base.push(parseFloat(cs.fontSize));
  }
  els.forEach((el, i) => {
    el.style.fontSize = (base[i] * factor).toFixed(2) + 'px';
  });
  return els.length;
}
"""

OVERFLOW_JS = """
() => {
  const vw = window.innerWidth;
  const de = document.documentElement;
  const vOver = Math.ceil(de.scrollWidth - vw);
  const textSel = '.pf-intro-title,.pf-intro-sub,.pf-eyebrow,.pf-sec-title,.pf-sec-sub,.pf-chip,' +
    '.pf-feat-badge,.pf-badge-flag,.pf-feat-title,.pf-feat-desc,.pf-feat-meta,' +
    '.pf-row-title,.pf-row-tag,.pf-row-meta,.pf-report-t,.pf-report-desc,.pf-report-btn';
  const out = [];
  for (const el of document.querySelectorAll(textSel)) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    const card = el.closest('.pf-card, .pf-chip, .pf-report, .pf-sec-head');
    const cr = card ? card.getBoundingClientRect() : null;
    const right = Math.round(r.right), bottom = Math.round(r.bottom), left = Math.round(r.left);
    const badView = right > vw + 1 || left < -1;
    let badCard = false;
    if (cr) badCard = right > Math.round(cr.right) + 1 || left < Math.round(cr.left) - 1;
    if (badView || badCard) out.push({cls: el.className, text: (el.textContent || '').trim().slice(0, 24),
      left, right, vw, cardRight: cr ? Math.round(cr.right) : null});
  }
  const cardOver = [];
  for (const c of document.querySelectorAll('.pf-feat, .pf-row')) {
    if (c.scrollWidth > c.clientWidth + 1) cardOver.push({cls: c.className, sw: c.scrollWidth, cw: c.clientWidth});
  }
  const clipped = [];
  for (const c of document.querySelectorAll('.pf-feat-title, .pf-feat-meta, .pf-row-title, .pf-row-meta, .pf-chip')) {
    const cs = getComputedStyle(c);
    if (c.scrollWidth > c.clientWidth + 1 && cs.overflow !== 'visible') clipped.push(c.className);
  }
  return {vOver, out, cardOver, clipped};
}
"""

CHECK_FONTS = ['.pf-intro-title', '.pf-intro-sub', '.pf-chip', '.pf-sec-title', '.pf-sec-sub',
               '.pf-feat-badge', '.pf-badge-flag', '.pf-feat-title', '.pf-feat-meta',
               '.pf-row-title', '.pf-row-tag', '.pf-row-meta']


def run(page_mode='base'):
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    url = BASE + '/portfolio/'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        ctx = b.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, locale='ko-KR')
        page = ctx.new_page()
        console_errs, page_errs, bad_same, cf_ignored = [], [], [], []

        def on_console(m):
            if m.type == 'error':
                loc = (m.location or {}).get('url', '')
                if 'cloudflareinsights' in loc or 'cloudflareinsights' in m.text or 'cloudflareinsights.com/cdn-cgi/rum' in m.text:
                    cf_ignored.append(m.text[:80])
                else:
                    console_errs.append(m.text[:120])

        def on_pageerr(e):
            page_errs.append(str(e)[:120])

        def on_resp(r):
            if r.status >= 400 and r.url.startswith(BASE):
                bad_same.append((r.status, r.url))

        page.on('console', on_console)
        page.on('pageerror', on_pageerr)
        page.on('response', on_resp)
        css_urls = []
        page.on('request', lambda r: css_urls.append(r.url) if 'portfolio.css' in r.url else None)

        resp = page.goto(url, wait_until='load')
        page.wait_for_timeout(1200)
        check(f'{MODE} GET /portfolio/ 200', resp is not None and resp.status == 200,
              f'status={resp.status if resp else None}')
        if MODE == 'local':
            css_resp = page.request.get(f'{BASE}/portfolio/portfolio.css?v={CSS_Q}')
            css_text = css_resp.text()
            check(f'local GET portfolio.css?v={CSS_Q} 200', css_resp.status == 200, f'status={css_resp.status}')
        else:
            css_req = [u for u in css_urls if CSS_Q in u]
            check(f'live HTML 이 ?v={CSS_Q} CSS 를 요청', len(css_req) == 1, str(css_req[:1]))
            css_resp = page.request.get(f'{BASE}/portfolio/portfolio.css?v={CSS_Q}')
            css_text = css_resp.text()
            check(f'live GET portfolio.css?v={CSS_Q} 200', css_resp.status == 200, f'status={css_resp.status}')

        check('CSS html text-size-adjust:100%', 'text-size-adjust:100%' in css_text and '-webkit-text-size-adjust:100%' in css_text)
        import re
        rel = re.findall(r'font-size:[^;}]*\b(?:rem|em)\b', css_text)
        check('CSS font-size rem/em 0건', len(rel) == 0, f'found={rel[:3]}')
        check('CSS ?v=20261222-5 잔존 0', '20261222-5' not in page.content())

        ts_html = page.evaluate("getComputedStyle(document.documentElement).webkitTextSizeAdjust")
        ts_body = page.evaluate("getComputedStyle(document.body).textSizeAdjust")
        check('계산 스타일 text-size-adjust=100%', ts_html in ('100%', '100') and ts_body in ('100%', '100'),
              f'html={ts_html} body={ts_body}')

        # ---- 기본(100%) ----
        base_over = page.evaluate(OVERFLOW_JS)
        check('기본 가로 넘침 0', base_over['vOver'] <= 0, f"scrollWidth-innerWidth={base_over['vOver']}")
        check('기본 글자 화면/카드 밖 넘침 0', len(base_over['out']) == 0, str(base_over['out'][:3]))
        check('기본 카드 내부 넘침 0', len(base_over['cardOver']) == 0, str(base_over['cardOver'][:3]))
        check('기본 글자 잘림 0', len(base_over['clipped']) == 0, str(base_over['clipped'][:3]))
        base_fonts = page.evaluate(FONT_JS, CHECK_FONTS)
        want = {'.pf-intro-title': '19px', '.pf-chip': '12.5px', '.pf-sec-title': '18px',
                '.pf-feat-badge': '10.5px', '.pf-feat-title': '15.5px', '.pf-feat-meta': '10px',
                '.pf-row-title': '16px'}
        bad_fonts = {k: (base_fonts.get(k), v) for k, v in want.items() if base_fonts.get(k) != v}
        check('기본 px 글자 크기 기준 일치', len(bad_fonts) == 0, str(bad_fonts) if bad_fonts else str(base_fonts))
        check('기본 콘솔/페이지/로컬 4xx·5xx 에러 0',
              not console_errs and not page_errs and not bad_same,
              f'console={console_errs[:2]} page={page_errs[:2]} bad={bad_same[:2]}')
        shot100 = os.path.join(OUT, 'narutr-fontdef-100-360.png')
        page.screenshot(path=shot100)
        check('기본 스크린샷 저장', os.path.exists(shot100), shot100)

        # ---- 루트 20px 시험 ----
        page.evaluate("document.documentElement.style.fontSize='20px'")
        page.wait_for_timeout(200)
        r20_fonts = page.evaluate(FONT_JS, CHECK_FONTS)
        diff20 = {k: (base_fonts[k], r20_fonts[k]) for k in CHECK_FONTS if base_fonts[k] != r20_fonts[k]}
        over20 = page.evaluate(OVERFLOW_JS)
        check('루트 font-size:20px 시험 — 글자 크기 변화 0', len(diff20) == 0, str(diff20) if diff20 else 'all identical')
        check('루트 20px 가로 넘침 0', over20['vOver'] <= 0, f"vOver={over20['vOver']}")
        page.evaluate("document.documentElement.style.fontSize=''")

        # ---- 글꼴 130% 확대 시험 (WebView textZoom 모사) ----
        n = page.evaluate(SCALE_JS, 1.3)
        page.wait_for_timeout(250)
        z_fonts = page.evaluate(FONT_JS, CHECK_FONTS)
        over130 = page.evaluate(OVERFLOW_JS)
        title130 = z_fonts.get('.pf-feat-title')
        check('130% 확대 글자 크기 적용(15.5→20.15px)', title130 == '20.15px', f'pf-feat-title={title130} (요소 {n}개)')
        check('130% 확대 가로 넘침 0', over130['vOver'] <= 0, f"scrollWidth-innerWidth={over130['vOver']}")
        check('130% 확대 글자 화면/카드 밖 넘침 0', len(over130['out']) == 0, str(over130['out'][:4]))
        check('130% 확대 카드 내부 넘침 0', len(over130['cardOver']) == 0, str(over130['cardOver'][:4]))
        check('130% 확대 글자 잘림 0', len(over130['clipped']) == 0, str(over130['clipped'][:4]))
        shotz = os.path.join(OUT, 'narutr-fontdef-zoom-360.png')
        page.screenshot(path=shotz)
        check('130% 확대 스크린샷 저장', os.path.exists(shotz), shotz)
        check('확대 시험 중 콘솔/페이지 에러 0', not console_errs and not page_errs,
              f'console={console_errs[:2]} page={page_errs[:2]}')

        ctx.close()

        # ---- 상세 페이지(/portfolio/6/) 확인 ----
        ctx2 = b.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, locale='ko-KR')
        p2 = ctx2.new_page()
        errs2 = []
        p2.on('console', lambda m: errs2.append(m.text[:120]) if (m.type == 'error' and 'cloudflareinsights' not in ((m.location or {}).get('url', '') + m.text)) else None)
        p2.on('pageerror', lambda e: errs2.append(str(e)[:120]))
        r6 = p2.goto(BASE + '/portfolio/6/', wait_until='load')
        p2.wait_for_timeout(900)
        check(f'{MODE} GET /portfolio/6/ 200', r6 is not None and r6.status == 200, f'status={r6.status if r6 else None}')
        o6 = p2.evaluate("Math.ceil(document.documentElement.scrollWidth - window.innerWidth)")
        ts6 = p2.evaluate("getComputedStyle(document.documentElement).webkitTextSizeAdjust")
        check('상세 6호 가로 넘침 0', o6 <= 0, f'scrollWidth-innerWidth={o6}')
        check('상세 6호 text-size-adjust 100%', ts6 in ('100%', '100'), ts6)
        check('상세 6호 콘솔/페이지 에러 0', not errs2, str(errs2[:2]))
        has_old6 = f'?v={CSS_Q}' in p2.content()
        check('상세 6호 새 CSS 쿼리 참조', has_old6 and '20261222-5' not in p2.content())
        ctx2.close()
        b.close()


def main():
    srv = None
    if MODE == 'local':
        srv = serve()
    try:
        run()
    finally:
        if srv:
            srv.shutdown()
    ok = sum(1 for _, p, _ in results if p)
    ng = len(results) - ok
    print(f'\n== {MODE.upper()} 결과: PASS {ok} / FAIL {ng} (총 {len(results)}) ==')
    sys.exit(0 if ng == 0 else 1)


if __name__ == '__main__':
    main()
