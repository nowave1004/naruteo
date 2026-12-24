#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""나·루터 대문 핫이슈(6호)·히트(7호) v3 시그니처 프레임 배포 검증 (2026-12-24)

사용:
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-hothit.py local
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-hothit.py live

승인 목업: downloads/narutr-home-360-hothit-v3-preview.png  ("어우 야 이건 머 무조건 ㄱㄱ다")
복원점:   safe-20261224-hothit-frame (6aedb27)

검증 항목
· 변경 범위 == 승인 그대로 (portfolio/index.html CSS 버전 1줄 · portfolio/portfolio.css v3 블록 추가 ·
  신규 파생 SVG 2개 · tools/build-card-horizon.py · tools/verify-hothit.py) — 그 외 전부 무변경
· 원본 자산 무변경(바이트 SHA-256): assets/hero.svg · assets/board-banner.svg ·
  assets/posts/shelter-pyeongsan-6/05-inside.jpg · assets/posts/mealcare-7/cover-mealcard.png
· 파생 SVG 2개 == 원본과 글자 하나까지 같고 사공 그룹 translate(-210/-220)·opacity 0.58 · 부두 +20 만 다름
· HTTP 200: /portfolio/ · /portfolio/portfolio.css?v=20261224-hothit · card-horizon-boat.svg · card-horizon-raft.svg
  (live 는 서빙 바이트 == 로컬 파일 바이트 · Content-Type image/svg+xml)
· Playwright 360×800 DPR2 (일반 + 130% 글꼴 확대) · 412×915 DPR2 (일반)
  - 콘솔/페이지 에러 0 · 4xx/5xx 0 · 가로 넘침 0 · 이미지 로드 · 텍스트 넘침/잘림 0
  - 6호: 배경 #FDFAF2 + card-horizon-boat.svg(center bottom / 100% auto) · flex 중앙 ·
    padding 12px 8px calc(22% + 12px) · 사진 cover 50% 52% · radius 12px · filter · 라디얼 마스크
    · 터치 배지 9px·2.5px 6.5px·opacity .94·수평선(산) 위 · 아이콘 10px · 1줄 · 프레임 안
  - 7호: 배경 #FDFAF2 + card-horizon-raft.svg · 포스터 height 100% · contain · 3:4 비율 유지 ·
    rotate(-3deg) · radius 6px · 그림자 · filter saturate(0.97) · 프레임 안(잘림 0) · 산과 겹침 0
  - 두 카드 높이 같음 · 다른 카드(다른 소식 더보기 5장) 스타일 무변경 · 상세 1~8호 무변경
· 스크린샷: local → /workspace/tmp/hothit-verify/*.png
  live → downloads/narutr-hothit-live-360.png · downloads/narutr-hothit-live-360-130.png
"""
import functools
import hashlib
import os
import re
import subprocess
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = '/workspace/downloads'
VERIFY_DIR = '/workspace/tmp/hothit-verify'
PORT = 8895
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
Q = '20261224-hothit'
SAFE_TAG = 'safe-20261224-hothit-frame'
CSS_OLD_HOME = '/portfolio/portfolio.css?v=20261224-meal7b'
CSS_NEW = '/portfolio/portfolio.css?v=20261224-hothit'

ORIG_SVGS = {
    'hero.svg': 'card-horizon-boat.svg',
    'board-banner.svg': 'card-horizon-raft.svg',
}
NEVER_MODIFY = ['assets/hero.svg', 'assets/board-banner.svg',
                'assets/posts/shelter-pyeongsan-6/05-inside.jpg',
                'assets/posts/mealcare-7/cover-mealcard.png']
PROTECTED_FILES = NEVER_MODIFY + [
    'index.html', 'styles.css', 'robots.txt', 'sitemap.xml',
    'portfolio/1/index.html', 'portfolio/2/index.html', 'portfolio/3/index.html',
    'portfolio/4/index.html', 'portfolio/5/index.html',
    'portfolio/6/index.html', 'portfolio/7/index.html', 'portfolio/8/index.html',
    'portfolio/portfolio.js', 'portfolio/golden-buttons.css', 'portfolio/golden-buttons.js',
    'walk/1/index.html', 'walk/2/index.html', 'walk/3/index.html',
    'walk/4/index.html', 'walk/5/index.html',
    'assets/posts/mealcare-7/cover-mealcard.svg',
    'assets/posts/gapcare-8/cover-gapcare.png',
    'assets/posts/jinha-walk-5/8-stone-steps.jpg',
    'assets/posts/seochang-rabbit-2/thumb-mystery.jpg',
    'assets/posts/deokgye-walk-1/overpass-blur.jpg',
    'assets/posts/deokgye-mcd-3/window-seat.jpg',
    'assets/posts/pohang-fireworks-4/thumb-homigot.jpg',
]
ALLOWED_CHANGED = {'portfolio/index.html', 'portfolio/portfolio.css',
                   'tools/build-card-horizon.py', 'tools/verify-hothit.py',
                   'assets/card-horizon-boat.svg', 'assets/card-horizon-raft.svg'}

# portfolio.css 에 새로 들어가는 v3 블록의 앵커(기존 규칙 끝) — 이 뒤에 정확히 이 블록만 붙는다
CSS_ANCHOR = "/* 7호(급식카드) 표지는 세로 포스터 — 잘림 0: 통째로 담는다(contain + 크림 바탕) */\nbody.pf-home .pf-feat-media--poster img{object-fit:contain;object-position:50% 50%}"
CSS_ADDED = """
/* ----- 2026-12-24 추천 피드 v3 시그니처 프레임 (6호 핫이슈·7호 히트) — 수평선 바탕 + 사진/포스터
   · 6호: card-horizon-boat.svg(나룻배) 위에 사진을 라운드·가장자리 페이드로 얹고, 터치 배지는 수평선 위로 올림
   · 7호: card-horizon-raft.svg(뗏목) 위에 세로 포스터를 -3° 살짝 기울여 그림자와 함께
   · href 한정 선택자라 다른 카드(1~5·8호)와 상세 페이지에는 영향 0. */
body.pf-home .pf-feat[href="/portfolio/6/"] .pf-feat-media,
body.pf-home .pf-feat[href="/portfolio/7/"] .pf-feat-media{
  display:flex;align-items:center;justify-content:center;
  padding:12px 8px calc(22% + 12px) 8px;box-sizing:border-box;overflow:hidden;
  background-color:#FDFAF2;background-repeat:no-repeat;background-position:center bottom;background-size:100% auto;
}
body.pf-home .pf-feat[href="/portfolio/6/"] .pf-feat-media{background-image:url("/assets/card-horizon-boat.svg")}
body.pf-home .pf-feat[href="/portfolio/7/"] .pf-feat-media{background-image:url("/assets/card-horizon-raft.svg")}
body.pf-home .pf-feat[href="/portfolio/6/"] .pf-feat-media img{
  width:100%;height:100%;object-fit:cover;object-position:50% 52%;
  border-radius:12px;
  filter:saturate(0.84) contrast(0.93) sepia(0.08);
  -webkit-mask-image:radial-gradient(ellipse 96% 94% at 50% 50%, #000 76%, transparent 100%);
  mask-image:radial-gradient(ellipse 96% 94% at 50% 50%, #000 76%, transparent 100%);
}
body.pf-home .pf-feat[href="/portfolio/7/"] .pf-feat-media img{
  width:auto;height:100%;max-width:96%;object-fit:contain;
  border-radius:6px;transform:rotate(-3deg);
  box-shadow:0 4px 10px rgba(31,42,68,.14);
  filter:saturate(0.97);
}
body.pf-home .pf-feat[href="/portfolio/6/"] .pf-tap-cue{
  bottom:calc(22% + 10px);right:8px;font-size:9px;padding:2.5px 6.5px;opacity:.94;
}
body.pf-home .pf-feat[href="/portfolio/6/"] .pf-tap-cue-ico{width:10px;height:10px}"""

SHOT_LIVE_360 = os.path.join(OUT, 'narutr-hothit-live-360.png')
SHOT_LIVE_130 = os.path.join(OUT, 'narutr-hothit-live-360-130.png')

PAGES = ['/portfolio/', '/portfolio/6/', '/portfolio/7/']

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''), flush=True)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(QuietHandler, directory=ROOT)
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def fetch_bytes(url):
    req = urllib.request.Request(url, headers={'Cache-Control': 'no-cache', 'User-Agent': 'narutr-verify/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read(), r.headers.get('Content-Type', '')


def fetch(url):
    st, b, ct = fetch_bytes(url)
    return st, b.decode('utf-8', errors='replace'), ct


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git_show(rel):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{SAFE_TAG}:{rel}'], capture_output=True, check=True).stdout


def derive(src, dx):
    a = '<g opacity="0.46">'
    assert src.count(a) == 1
    out = src.replace(a, f'<g opacity="0.58" transform="translate({dx} 0)">')
    p = '  <g>\n    <g fill="#3A455D">'
    assert out.count(p) == 1
    return out.replace(p, '  <g transform="translate(20 0)">\n    <g fill="#3A455D">')


GENERIC_OVERFLOW_JS = """() => {
  const out = [];
  const vw = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > vw) out.push('doc scrollWidth ' + document.documentElement.scrollWidth + ' > ' + vw);
  document.querySelectorAll('body *').forEach(el => {
    if (el.classList.contains('sr-only')) return;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed') return;
      out.push('outside viewport: ' + el.tagName + '.' + el.className + ' left=' + Math.round(r.left) + ' right=' + Math.round(r.right));
    }
    if (el.scrollWidth > el.clientWidth + 2 && el.children.length === 0 && el.textContent.trim().length) {
      out.push('text overflow: ' + el.tagName + '.' + el.className + ' ' + el.scrollWidth + '>' + el.clientWidth);
    }
  });
  return out.slice(0, 20);
}"""

SCALE_JS = """(factor) => {
  const els = Array.from(document.querySelectorAll('body *'));
  const base = [];
  for (const el of els) base.push(parseFloat(getComputedStyle(el).fontSize));
  els.forEach((el, i) => { el.style.setProperty('font-size', (base[i] * factor).toFixed(2) + 'px', 'important'); });
  return els.length;
}"""

TEXT_OVERFLOW_JS = """() => {
  const vw = window.innerWidth;
  const vOver = Math.max(0, document.documentElement.scrollWidth - vw);
  const sel = '.pf-feat-title, .pf-feat-desc, .pf-feat-meta, .pf-feat-badge, .pf-badge-flag, .pf-tap-cue, .pf-row-title, .pf-row-tag, .pf-row-meta';
  const out = [];
  const clipped = [];
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    const box = el.closest('.pf-card');
    const br = box ? box.getBoundingClientRect() : null;
    if (r.right > vw + 1 || r.left < -1) out.push({cls: el.className, text: (el.textContent || '').trim().slice(0, 16)});
    else if (br && (r.right > br.right + 1 || r.left < br.left - 1)) out.push({cls: el.className, text: (el.textContent || '').trim().slice(0, 16)});
    const cs = getComputedStyle(el);
    if (el.scrollWidth > el.clientWidth + 1 && cs.overflow !== 'visible') clipped.push(el.className);
  }
  const cardOver = [];
  for (const c of document.querySelectorAll('.pf-feat, .pf-row')) {
    if (c.scrollWidth > c.clientWidth + 1) cardOver.push({cls: c.className, sw: c.scrollWidth, cw: c.clientWidth});
  }
  return {vOver, out, clipped, cardOver};
}"""

FRAME_JS = """() => {
  const q = s => document.querySelector(s);
  const r = el => { const b = el.getBoundingClientRect(); return {l: b.left, t: b.top, rt: b.right, b: b.bottom, w: b.width, h: b.height}; };
  const out = {};
  for (const n of ['6', '7']) {
    const card = q(`.pf-card.pf-feat[href="/portfolio/${n}/"]`);
    const m = card.querySelector('.pf-feat-media');
    const img = m.querySelector('img');
    const cs = getComputedStyle(m), ics = getComputedStyle(img);
    const mr = r(m), ir = r(img), cr = r(card);
    // 배경 SVG: 100% auto → 높이 = 폭 × 430/1200, 바닥 정렬. 산 능선 꼭대기는 viewBox y≈211.
    const bgH = mr.w * 430 / 1200;
    const mountainTop = mr.b - bgH * (1 - 211 / 430);
    const waterTop = mr.b - bgH * (1 - 299 / 430);
    out[n] = {
      cardH: Math.round(cr.h), cardW: Math.round(cr.w),
      mediaW: Math.round(mr.w), mediaH: Math.round(mr.h),
      mediaTop: Math.round(mr.t), mediaBottom: Math.round(mr.b),
      display: cs.display, align: cs.alignItems, justify: cs.justifyContent,
      padTop: cs.paddingTop, padRight: cs.paddingRight, padBottom: cs.paddingBottom, padLeft: cs.paddingLeft,
      boxSizing: cs.boxSizing, overflow: cs.overflow,
      bgColor: cs.backgroundColor, bgImage: cs.backgroundImage, bgRepeat: cs.backgroundRepeat,
      bgPos: cs.backgroundPosition, bgSize: cs.backgroundSize,
      imgW: Math.round(ir.w), imgH: Math.round(ir.h), imgRatio: +(ir.w / ir.h).toFixed(3),
      imgInside: ir.l >= mr.l - 0.5 && ir.rt <= mr.rt + 0.5 && ir.t >= mr.t - 0.5 && ir.b <= mr.b + 0.5,
      imgTopGap: Math.round(ir.t - mr.t), imgBottomGap: Math.round(mr.b - ir.b),
      imgLeftGap: Math.round(ir.l - mr.l), imgRightGap: Math.round(mr.rt - ir.rt),
      fit: ics.objectFit, pos: ics.objectPosition, radius: ics.borderRadius,
      filter: ics.filter, transform: ics.transform, boxShadow: ics.boxShadow,
      maxWidth: ics.maxWidth, width: ics.width, height: ics.height,
      cssW: parseFloat(ics.width), cssH: parseFloat(ics.height),
      mask: ics.maskImage || ics.webkitMaskImage || 'none',
      mountainTop: Math.round(mountainTop), waterTop: Math.round(waterTop),
      aria: card.getAttribute('aria-label'),
      title: (card.querySelector('.pf-feat-title') || {}).textContent,
      badges: (card.querySelector('.pf-feat-badges') || {}).textContent.replace(/\\s+/g, ' ').trim(),
    };
  }
  const cue = q('.pf-feat[href="/portfolio/6/"] .pf-tap-cue');
  const ccs = getComputedStyle(cue);
  const ccr = r(cue);
  const ico = cue.querySelector('svg');
  const icr = ico ? r(ico) : null;
  const m6 = r(q('.pf-feat[href="/portfolio/6/"] .pf-feat-media'));
  const bgH6 = m6.w * 430 / 1200;
  const mountainTop6 = m6.b - bgH6 * (1 - 211 / 430);
  out.cue = {
    text: cue.textContent.trim(),
    fs: ccs.fontSize, pad: ccs.padding, opacity: ccs.opacity, bottom: ccs.bottom, right: ccs.right,
    w: Math.round(ccr.w), h: Math.round(ccr.h),
    oneLine: ccr.h < 26,
    insideMedia: ccr.l >= m6.l - 0.5 && ccr.rt <= m6.rt + 0.5 && ccr.t >= m6.t - 0.5 && ccr.b <= m6.b + 0.5,
    aboveMountain: ccr.b <= mountainTop6 + 0.5,
    gapToMountain: Math.round(mountainTop6 - ccr.b),
    icoW: icr ? Math.round(icr.w) : null, icoH: icr ? Math.round(icr.h) : null,
    icoPaths: ico ? ico.querySelectorAll('path').length : 0,
  };
  // 다른 카드(다른 소식 더보기)는 v3 규칙 영향 0 — 프레임 규칙이 안 걸리는지 확인
  const rows = [...document.querySelectorAll('.pf-row')];
  out.rows = rows.map(row => {
    const th = row.querySelector('.pf-row-thumb');
    const img = th.querySelector('img');
    const tcs = getComputedStyle(th), ics = getComputedStyle(img);
    return {bg: tcs.backgroundColor, bgImg: tcs.backgroundImage, fit: ics.objectFit, radius: tcs.borderRadius, disp: tcs.display};
  });
  out.hotCount = document.querySelectorAll('.pf-badge-hot').length;
  out.hitCount = document.querySelectorAll('.pf-badge-hit').length;
  out.featCount = document.querySelectorAll('.pf-feat').length;
  out.rowCount = rows.length;
  return out;
}"""


def new_ctx(b, width=360, height=800):
    ctx = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR')
    if MODE == 'local':
        ctx.route('https://static.cloudflareinsights.com/**', lambda route: route.fulfill(status=200, content_type='application/javascript', body=''))
        ctx.route('https://cloudflareinsights.com/**', lambda route: route.fulfill(status=204, body=''))
    return ctx


def attach(page, logs):
    def on_console(m):
        if m.type == 'error':
            loc = (m.location or {}).get('url', '')
            if 'cloudflareinsights' in loc or 'cloudflareinsights' in m.text:
                return
            logs['console'].append(m.text[:140])
    page.on('console', on_console)
    page.on('pageerror', lambda e: logs['pageerror'].append(str(e)[:140]))
    page.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 and r.url.startswith(BASE) else None)


def scroll_cards(pg):
    pg.evaluate("() => { const el=document.querySelector('.pf-sec--top'); window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 64); }")
    pg.wait_for_timeout(350)


def check_frame(tag, fr, allow_130=False):
    c6, c7, cue = fr['6'], fr['7'], fr['cue']
    check(f'{tag}: 추천 피드 카드 2장(6·7호) · 다른 소식 6장 유지', fr['featCount'] == 2 and fr['rowCount'] == 6 and fr['hotCount'] == 1 and fr['hitCount'] == 1,
          (fr['featCount'], fr['rowCount'], fr['hotCount'], fr['hitCount']))
    check(f'{tag}: 6호·7호 카드 높이 같음(그리드 정렬)', c6['cardH'] == c7['cardH'], (c6['cardH'], c7['cardH']))
    check(f'{tag}: 6·7호 프레임 = flex 중앙 · padding 12px 8px calc(22%+12px) 8px · border-box · overflow hidden',
          c6['display'] == 'flex' and c6['align'] == 'center' and c6['justify'] == 'center' and c6['boxSizing'] == 'border-box' and c6['overflow'] == 'hidden'
          and c6['padTop'] == '12px' and c6['padRight'] == '8px' and c6['padLeft'] == '8px'
          and c7['display'] == 'flex' and c7['align'] == 'center' and c7['justify'] == 'center' and c7['boxSizing'] == 'border-box' and c7['overflow'] == 'hidden'
          and c7['padTop'] == '12px' and c7['padRight'] == '8px' and c7['padLeft'] == '8px',
          {k: (c6[k], c7[k]) for k in ('display', 'padTop', 'padBottom', 'padRight')})
    expect_pad_b = round(c6['mediaW'] * 0.22 + 12, 1)
    check(f'{tag}: padding-bottom == 22% + 12px', abs(float(c6['padBottom'][:-2]) - expect_pad_b) <= 0.6, (c6['padBottom'], expect_pad_b))
    check(f'{tag}: 6호 배경 = #FDFAF2(rgb(253, 250, 242)) + card-horizon-boat.svg · no-repeat · center bottom · 100% auto',
          c6['bgColor'] == 'rgb(253, 250, 242)' and 'card-horizon-boat.svg' in c6['bgImage'] and c6['bgRepeat'] == 'no-repeat'
          and c6['bgPos'] in ('50% 100%', 'center bottom') and c6['bgSize'] == '100% auto',
          (c6['bgColor'], c6['bgImage'][-40:], c6['bgRepeat'], c6['bgPos'], c6['bgSize']))
    check(f'{tag}: 7호 배경 = #FDFAF2 + card-horizon-raft.svg · no-repeat · center bottom · 100% auto',
          c7['bgColor'] == 'rgb(253, 250, 242)' and 'card-horizon-raft.svg' in c7['bgImage'] and c7['bgRepeat'] == 'no-repeat'
          and c7['bgPos'] in ('50% 100%', 'center bottom') and c7['bgSize'] == '100% auto',
          (c7['bgColor'], c7['bgImage'][-40:], c7['bgRepeat'], c7['bgPos'], c7['bgSize']))
    check(f'{tag}: 6호 사진 cover · 50% 52% · radius 12px · filter(saturate .84 · contrast .93 · sepia .08) · 라디얼 마스크',
          c6['fit'] == 'cover' and c6['pos'] == '50% 52%' and c6['radius'] == '12px'
          and 'saturate(0.84)' in c6['filter'] and 'contrast(0.93)' in c6['filter'] and 'sepia(0.08)' in c6['filter']
          and 'radial-gradient' in c6['mask'] and '76%' in c6['mask'] and '100%' in c6['mask'],
          (c6['fit'], c6['pos'], c6['radius'], c6['filter'], c6['mask'][:70]))
    check(f'{tag}: 6호 사진 프레임 안 · 위 12px · 아래 22%+12px 띠 비움 · 프레임 폭 꽉 참',
          c6['imgInside'] and c6['imgTopGap'] == 12 and abs(c6['imgLeftGap'] - 8) <= 1 and abs(c6['imgRightGap'] - 8) <= 1
          and abs(c6['imgW'] - (c6['mediaW'] - 16)) <= 2,
          {k: c6[k] for k in ('imgW', 'imgH', 'imgTopGap', 'imgBottomGap', 'imgLeftGap', 'imgRightGap')})
    exp_h = c7['mediaH'] - 12 - float(c7['padBottom'][:-2])
    check(f'{tag}: 7호 포스터 height 100% · contain · 3:4 비율 유지 · width auto · max-width 96%',
          c7['fit'] == 'contain' and c7['cssW'] < c7['mediaW'] - 16 and c7['maxWidth'] != 'none'
          and abs((c7['cssW'] / c7['cssH']) - 0.75) <= 0.01 and abs(c7['cssH'] - exp_h) <= 2,
          {k: c7[k] for k in ('cssW', 'cssH', 'fit', 'width', 'maxWidth', 'imgTopGap', 'imgBottomGap')})
    check(f'{tag}: 7호 포스터 -3deg 회전 · radius 6px · 그림자 · filter saturate(0.97)',
          c7['transform'].startswith('matrix(') and abs(float(c7['transform'][7:-1].split(',')[1]) - (-0.052336)) <= 0.002
          and c7['radius'] == '6px' and 'rgba(31, 42, 68, 0.14)' in c7['boxShadow'] and c7['filter'] == 'saturate(0.97)',
          (c7['transform'], c7['radius'], c7['boxShadow'][:60], c7['filter']))
    check(f'{tag}: 7호 포스터 프레임 안(잘림 0) · 수평선 산과 겹침 0(포스터 아래 끝이 산 위)',
          c7['imgInside'] and c7['imgBottomGap'] >= 0, {k: c7[k] for k in ('imgInside', 'imgTopGap', 'imgBottomGap')})
    check(f'{tag}: 7호 포스터 바닥(y={c7["imgBottomGap"]}) — 산 능선 위 · 물 위 아님',
          (c7['mediaBottom'] - c7['imgBottomGap']) <= c7['mountainTop'] + 2 and (c7['mediaBottom'] - c7['imgBottomGap']) <= c7['waterTop'],
          {'posterBottomY': round(c7['mediaBottom'] - c7['imgBottomGap']), 'mountainTop': c7['mountainTop'], 'waterTop': c7['waterTop']})
    exp_fs = '11.7px' if allow_130 else '9px'
    check(f'{tag}: 터치 배지 = 눌러서 보기 · {"9px(130%→11.7px)" if allow_130 else "9px"} · 2.5px 6.5px · opacity .94 · right 8px · bottom calc(22%+10px)',
          cue['text'] == '눌러서 보기' and cue['fs'] == exp_fs and cue['pad'] == '2.5px 6.5px' and cue['opacity'] == '0.94'
          and cue['right'] == '8px' and abs(float(cue['bottom'][:-2]) - (c6['mediaH'] * 0.22 + 10)) <= 0.8,
          {k: cue[k] for k in ('text', 'fs', 'pad', 'opacity', 'right', 'bottom', 'h', 'w')})
    check(f'{tag}: 터치 배지 1줄 · 프레임 안 · 산 능선 위(수평선 안 가림) · 손가락 아이콘 10×10',
          cue['oneLine'] and cue['insideMedia'] and cue['aboveMountain'] and cue['icoW'] == 10 and cue['icoH'] == 10 and cue['icoPaths'] >= 4,
          {k: cue[k] for k in ('oneLine', 'insideMedia', 'aboveMountain', 'gapToMountain', 'icoW', 'icoH', 'icoPaths')})
    check(f'{tag}: 카드 문구·aria-label·배지 유지(6호 핫이슈/공공시설·1회 · 7호 히트/교체 안내)',
          c6['title'] == '평산동 이동노동자 간이쉼터' and '핫이슈' in c6['badges'] and '공공시설 · 1회' in c6['badges']
          and c7['title'] == '희망양산 급식카드 재발급 안내' and '히트' in c7['badges'] and '교체 안내' in c7['badges']
          and c6['aria'] == '6호 공공시설 전문 읽기 — 평산동 이동노동자 간이쉼터'
          and c7['aria'] == '7호 생활정보 전문 읽기 — 희망양산 급식카드 재발급 안내',
          (c6['title'], c6['badges'], c7['title'], c7['badges']))
    ok_rows = all(row['bg'] == 'rgb(250, 246, 236)' and row['bgImg'] == 'none' and row['disp'] == 'block' for row in fr['rows'])
    check(f'{tag}: 다른 소식 더보기 5장 무변경(크림 바탕 · 배경 이미지 없음 · block)', ok_rows, fr['rows'][0] if fr['rows'] else None)


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)

    # ---------- 1) 로컬 diff 범위 · 원본 무변경 · 파생 SVG ----------
    home_now = open(os.path.join(ROOT, 'portfolio/index.html'), encoding='utf-8').read()
    home_safe = git_show('portfolio/index.html').decode('utf-8')
    exp_home = home_safe.replace(CSS_OLD_HOME, CSS_NEW)
    check('local 대문 diff == portfolio.css 버전 쿼리 1줄뿐', exp_home == home_now and CSS_OLD_HOME not in home_now and CSS_NEW in home_now)

    css_now = open(os.path.join(ROOT, 'portfolio/portfolio.css'), encoding='utf-8').read()
    css_safe = git_show('portfolio/portfolio.css').decode('utf-8')
    check('local portfolio.css diff == 추가한 v3 프레임 블록뿐(기존 규칙 무변경)',
          css_safe.replace(CSS_ANCHOR, CSS_ANCHOR + CSS_ADDED, 1) == css_now,
          '' if css_safe.replace(CSS_ANCHOR, CSS_ANCHOR + CSS_ADDED, 1) == css_now else '내용 불일치')

    for rel in PROTECTED_FILES:
        base = git_show(rel)
        now = open(os.path.join(ROOT, rel), 'rb').read()
        check(f'local 보호 무변경 {rel}', sha(now) == sha(base), f'{sha(now)[:12]} vs {sha(base)[:12]}')

    for src_name, dst_name in ORIG_SVGS.items():
        src = open(os.path.join(ROOT, 'assets', src_name), encoding='utf-8').read()
        dst = open(os.path.join(ROOT, 'assets', dst_name), encoding='utf-8').read()
        dx = -210 if 'boat' in dst_name else -220
        check(f'local 파생 {dst_name} == {src_name} 파생 규칙 그대로(사공 translate({dx} 0) · opacity 0.58 · 부두 +20)',
              dst == derive(src, dx))
        check(f'local {src_name} 원본 == safe 태그 바이트 동일', sha(src.encode('utf-8')) == sha(git_show(f'assets/{src_name}')))

    if MODE == 'local':
        changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
        status = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain'], capture_output=True, text=True).stdout.splitlines()
        untracked = [l[3:] for l in status if l.startswith('?? ')]
        allc = set(changed) | set(untracked)
        check('local 변경 파일 범위 == 승인 파일 6개뿐', allc <= ALLOWED_CHANGED, sorted(allc))
        check('local 변경 핵심 파일 포함', {'portfolio/index.html', 'portfolio/portfolio.css', 'assets/card-horizon-boat.svg', 'assets/card-horizon-raft.svg'} <= allc, sorted(allc))

    srv = serve() if MODE == 'local' else None
    try:
        # ---------- 2) HTTP 200 · 서빙 바이트 · 문구 ----------
        qs = f'?v={Q}' if MODE == 'live' else ''
        htmls = {}
        for path in PAGES:
            st, h, ct = fetch(BASE + path + qs)
            htmls[path] = h
            check(f'{MODE} HTTP {st} {path}{qs}', st == 200, st)
            local_bytes = open(os.path.join(ROOT, path.lstrip('/'), 'index.html'), 'rb').read()
            check(f'{MODE} 서빙 {path} == 로컬 파일 바이트', sha(h.encode('utf-8')) == sha(local_bytes))

        hi = htmls['/portfolio/']
        check(f'{MODE} 대문 CSS 링크 {CSS_NEW}', CSS_NEW in hi and CSS_OLD_HOME not in hi)
        check(f'{MODE} 대문 추천 피드 6·7호 href 유지', 'class="pf-card pf-feat" href="/portfolio/6/"' in hi and 'class="pf-card pf-feat" href="/portfolio/7/"' in hi)
        for n in ['6', '7']:
            check(f'{MODE} 대문 {n}호 카드 마크업 무변경',
                  all(s in hi for s in (['/assets/posts/shelter-pyeongsan-6/05-inside.jpg', 'pf-tap-cue', '핫이슈', 'pf-badge-hot'] if n == '6' else ['/assets/posts/mealcare-7/cover-mealcard.png', '히트', 'pf-badge-hit', '교체 안내'])))

        stc, css_srv, ct_css = fetch(BASE + '/portfolio/portfolio.css' + (f'?v={Q}' if MODE == 'live' else ''))
        check(f'{MODE} HTTP {stc} portfolio.css?v={Q} == 로컬 바이트', stc == 200 and sha(css_srv.encode('utf-8')) == sha(css_now.encode('utf-8')), stc)
        check(f'{MODE} portfolio.css v3 블록 문구 내려옴',
              'card-horizon-boat.svg' in css_srv and 'card-horizon-raft.svg' in css_srv and 'radial-gradient(ellipse 96% 94% at 50% 50%, #000 76%, transparent 100%)' in css_srv
              and 'rotate(-3deg)' in css_srv and 'calc(22% + 10px)' in css_srv)

        for name, dst, dx in [('card-horizon-boat.svg', 'hero.svg', -210), ('card-horizon-raft.svg', 'board-banner.svg', -220)]:
            stv, vb, ctv = fetch_bytes(BASE + '/assets/' + name)
            local_b = open(os.path.join(ROOT, 'assets', name), 'rb').read()
            check(f'{MODE} HTTP {stv} /assets/{name} · image/svg+xml · 바이트 일치', stv == 200 and sha(vb) == sha(local_b) and 'svg' in ctv, (stv, ctv))
            check(f'{MODE} {name} 사공 -210/-220 · opacity 0.58 · 부두 +20 · 원본 파생 그대로',
                  vb.decode('utf-8') == derive(git_show(f'assets/{dst}').decode('utf-8'), dx))

        for rel in NEVER_MODIFY:
            sti, ib, _ = fetch_bytes(BASE + '/' + rel)
            check(f'{MODE} HTTP {sti} 원본 {rel.split("/")[-1]} == safe 태그 바이트', sti == 200 and sha(ib) == sha(git_show(rel)), sti)

        # ---------- 3) Playwright 360×800 DPR2 · 412×915 DPR2 ----------
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])

            for width, height, label in [(360, 800, '360×800'), (412, 915, '412×915')]:
                ctx = new_ctx(b, width, height)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(BASE + '/portfolio/' + qs, wait_until='load')
                pg.wait_for_timeout(900)
                tag = f'{MODE} {label} /portfolio/'
                check(f'{tag}: 콘솔 에러 0', not logs['console'], logs['console'])
                check(f'{tag}: 페이지 에러 0', not logs['pageerror'], logs['pageerror'])
                check(f'{tag}: 4xx/5xx 0', not logs['bad'], logs['bad'])
                ov = pg.evaluate(GENERIC_OVERFLOW_JS)
                check(f'{tag}: 가로 넘침·텍스트 넘침 0', not ov, ov)
                imgs = pg.evaluate("() => [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
                check(f'{tag}: 이미지 로드', not imgs, imgs)

                # 배경 SVG 로드 확인 — CSS 배경은 document.images 에 안 잡히므로 Image() 로 직접 확인
                bg_ok = pg.evaluate("""() => Promise.all(['/assets/card-horizon-boat.svg','/assets/card-horizon-raft.svg'].map(u => new Promise(res => { const i=new Image(); i.onload=()=>res([u, i.naturalWidth, i.naturalHeight]); i.onerror=()=>res([u, 0, 0]); i.src=u; })))""")
                check(f'{tag}: 배경 SVG 2장 로드(viewBox 1200×430 비율)', all(w > 0 and h > 0 and abs(w / h - 1200 / 430) < 0.02 for _, w, h in bg_ok), bg_ok)

                fr = pg.evaluate(FRAME_JS)
                check_frame(tag, fr)

                scroll_cards(pg)
                shot = os.path.join(VERIFY_DIR, f'hothit-{MODE}-{width}.png') if MODE == 'local' else (SHOT_LIVE_360 if width == 360 else os.path.join(OUT, 'narutr-hothit-live-412.png'))
                pg.screenshot(path=shot)
                check(f'{tag}: 스크린샷 저장', os.path.isfile(shot) and os.path.getsize(shot) > 10000, shot)
                ctx.close()

            # ---------- 4) 130% 글꼴 확대 (360×800 DPR2) ----------
            ctx = new_ctx(b, 360, 800)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            attach(pg, logs)
            pg.goto(BASE + '/portfolio/' + qs, wait_until='load')
            pg.wait_for_timeout(800)
            n_el = pg.evaluate(SCALE_JS, 1.3)
            pg.wait_for_timeout(350)
            tag = f'{MODE} 130% 360×800'
            to = pg.evaluate(TEXT_OVERFLOW_JS)
            check(f'{tag}: 스케일 적용(요소 {n_el}개)', n_el > 50, n_el)
            check(f'{tag}: 가로 넘침 0', to['vOver'] <= 0, to['vOver'])
            check(f'{tag}: 글자 화면/카드 밖 넘침 0', len(to['out']) == 0, str(to['out'][:4]))
            check(f'{tag}: 카드 내부 넘침 0', len(to['cardOver']) == 0, str(to['cardOver'][:4]))
            check(f'{tag}: 글자 잘림 0', len(to['clipped']) == 0, str(to['clipped'][:4]))
            check(f'{tag}: 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
            frz = pg.evaluate(FRAME_JS)
            check_frame(tag, frz, allow_130=True)
            scroll_cards(pg)
            shot = os.path.join(VERIFY_DIR, 'hothit-local-360-130.png') if MODE == 'local' else SHOT_LIVE_130
            pg.screenshot(path=shot)
            check(f'{tag}: 스크린샷 저장', os.path.isfile(shot) and os.path.getsize(shot) > 10000, shot)
            ctx.close()

            # ---------- 5) 상세 6·7호 회귀(프레임 규칙 영향 0) ----------
            for path in ['/portfolio/6/', '/portfolio/7/']:
                ctx = new_ctx(b, 360, 800)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(BASE + path + qs, wait_until='load')
                pg.wait_for_timeout(800)
                tag2 = f'{MODE} 360×800 {path}'
                check(f'{tag2}: 콘솔/페이지/4xx 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
                ov2 = pg.evaluate(GENERIC_OVERFLOW_JS)
                check(f'{tag2}: 가로 넘침 0', not ov2, ov2)
                hdr = pg.evaluate("() => document.body.className")
                check(f'{tag2}: body.pf-home 아님(대문 전용 규칙 영향 0)', 'pf-home' not in (hdr or ''), hdr)
                ctx.close()
            b.close()

        if MODE == 'live':
            check('live 스크린샷 narutr-hothit-live-360.png', os.path.isfile(SHOT_LIVE_360) and os.path.getsize(SHOT_LIVE_360) > 10000, SHOT_LIVE_360)
            check('live 스크린샷 narutr-hothit-live-360-130.png', os.path.isfile(SHOT_LIVE_130) and os.path.getsize(SHOT_LIVE_130) > 10000, SHOT_LIVE_130)
    finally:
        if srv:
            srv.shutdown()

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f'\n=== {MODE.upper()} SUMMARY: {passed}/{total} PASS, {total - passed} FAIL ===', flush=True)
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
