#!/usr/bin/env python3
"""나·루터 6호 메인 카드 '눌러서 보기' 터치 유도 배지(pf-tap-cue) 검증 — 2026-12-23

사용:
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-tap-cue.py local
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-tap-cue.py live

검증 항목
· 대문 HTML: portfolio.css?v=20261223-tapcue 1회 · 옛 ?v=20261223-fontdef 0건
· 6호 메인 카드(.pf-feat href="/portfolio/6/") .pf-feat-media 안에만 .pf-tap-cue 1회
  - aria-hidden="true" · 텍스트 '눌러서 보기' · 유니코드 이모지(👆) 0건 · 13×13 SVG 손가락(라인 4 path, stroke currentColor) · 흰색
  - 7호·8호·5호 등 다른 카드에 .pf-tap-cue 0건 (페이지 전체 1개)
· CSS: .pf-feat-media position:relative · .pf-tap-cue 지정 속성 전부 · word-break:keep-all/white-space:nowrap
· 보호 구역(복원 태그 safe-20261223-tap-cue 대비): index.html·styles.css·gate.*·walk/1~5·sitemap.xml·robots.txt·
  portfolio.js·golden-buttons.*·portfolio/1~8/index.html 무변경 · 대문 보호 <head> 스니펫 무변경
· 대문 diff == 승인된 2곳(portfolio.css 쿼리 + 6호 배지 줄)뿐 · CSS diff == 승인 블록뿐 · 원본 이미지 무변경
· 6호 05-inside.jpg · 5호 8-stone-steps.jpg HTTP 200 · 원본 바이트 동일
· 360×800 DPR2 Playwright: 배지 존재·가시성·1줄 유지(텍스트 rect 1개)·높이 ~21px·우하단 8px 안착·
  SVG 13×13 렌더·흰색 stroke·클릭 통과(배지 중앙 탭 → /portfolio/6/ 이동)·가로 넘침 0·콘솔/페이지 에러 0
· 1~8호 대문 카드 --poster 프레임(object-fit contain · 50% 50% · 크림 바탕) 유지
· PC 1024 폭에서도 배지 프레임 안 유지
· 스크린샷: live → downloads/narutr-walk6-tapcue-live-360.png (6·7·8·5호 대문 영역 클립) + 6호 카드 확대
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
VERIFY_DIR = '/workspace/tmp/tapcue-verify'
PORT = 8898
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
OUT = '/workspace/downloads'
SAFE_TAG = 'safe-20261223-tap-cue'
CSS_Q_NEW = '20261223-tapcue'
CSS_Q_OLD = '20261223-fontdef'
SHELTER = 'shelter-pyeongsan-6'
JINHA = 'jinha-walk-5'
SHOT_LIVE = os.path.join(OUT, 'narutr-walk6-tapcue-live-360.png')
SHOT_CARD_LIVE = os.path.join(OUT, 'narutr-walk6-tapcue-card-live-360.png')

PROTECTED_FILES = ['index.html', 'styles.css', 'robots.txt', 'sitemap.xml',
                   'assets/gate.js', 'assets/gate.css', 'assets/intro.js', 'assets/intro.css',
                   'walk/1/index.html', 'walk/2/index.html', 'walk/3/index.html',
                   'walk/4/index.html', 'walk/5/index.html',
                   'portfolio/portfolio.js', 'portfolio/golden-buttons.css', 'portfolio/golden-buttons.js'] + \
                  [f'portfolio/{n}/index.html' for n in range(1, 9)]

BADGE_RE = re.compile(r'<span class="pf-tap-cue" aria-hidden="true">.*?</span>', re.S)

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
        return r.status, r.read()


def fetch(url):
    st, b = fetch_bytes(url)
    return st, b.decode('utf-8', errors='replace')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    return sha(open(p, 'rb').read())


def git_show(rel):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{SAFE_TAG}:{rel}'], capture_output=True, check=True).stdout


def snip_hashes(html):
    pats = {
        'robots': r'<meta name="robots"[^>]*>',
        'canonical': r'<link rel="canonical"[^>]*>',
        'title': r'<title>.*?</title>',
        'desc': r'<meta name="description"[^>]*>',
        'ldjson': r'<script type="application/ld\+json">.*?</script>',
        'viewport': r'<meta name="viewport"[^>]*>',
        'charset': r'<meta charset="utf-8">',
        'ogtitle': r'<meta property="og:title"[^>]*>',
        'ogdesc': r'<meta property="og:description"[^>]*>',
        'ogurl': r'<meta property="og:url"[^>]*>',
        'ogimage': r'<meta property="og:image"[^>]*>',
        'twcard': r'<meta name="twitter:card"[^>]*>',
        'icon': r'<link rel="icon"[^>]*>',
        'manifest': r'<link rel="manifest"[^>]*>',
        'cf': r'<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->',
    }
    out = {}
    for k, pat in pats.items():
        m = re.search(pat, html, re.S)
        out[k] = hashlib.sha256(m.group(0).encode()).hexdigest()[:16] if m else None
    return out


LAYOUT_JS = """
() => {
  const card = document.querySelector('.pf-card.pf-feat[href="/portfolio/6/"]');
  const media = card ? card.querySelector('.pf-feat-media') : null;
  const badge = card ? card.querySelector('.pf-tap-cue') : null;
  const svg = badge ? badge.querySelector('svg') : null;
  const out = {
    badgeCountAll: document.querySelectorAll('.pf-tap-cue').length,
    badgeCount6: card ? card.querySelectorAll('.pf-tap-cue').length : -1,
    overflow: Math.ceil(document.documentElement.scrollWidth - window.innerWidth),
  };
  if (!badge || !media) return out;
  const cs = getComputedStyle(badge);
  const mr = media.getBoundingClientRect();
  const br = badge.getBoundingClientRect();
  const sr = svg ? svg.getBoundingClientRect() : null;
  const scs = svg ? getComputedStyle(svg) : null;
  const textNode = Array.from(badge.childNodes).find(n => n.nodeType === 3 && n.textContent.trim());
  let textRects = 0;
  if (textNode) { const rg = document.createRange(); rg.selectNodeContents(textNode); textRects = rg.getClientRects().length; }
  out.badge = {
    text: badge.textContent.trim(),
    ariaHidden: badge.getAttribute('aria-hidden'),
    position: cs.position, zIndex: cs.zIndex, display: cs.display, alignItems: cs.alignItems, gap: cs.gap,
    paddingTop: cs.paddingTop, paddingRight: cs.paddingRight, paddingBottom: cs.paddingBottom, paddingLeft: cs.paddingLeft,
    borderRadius: cs.borderRadius, background: cs.backgroundColor, color: cs.color, fontSize: cs.fontSize,
    fontWeight: cs.fontWeight, lineHeight: cs.lineHeight, letterSpacing: cs.letterSpacing, boxShadow: cs.boxShadow,
    pointerEvents: cs.pointerEvents, backdropFilter: cs.backdropFilter || cs.webkitBackdropFilter,
    whiteSpace: cs.whiteSpace, wordBreak: cs.wordBreak,
    w: Math.round(br.width * 10) / 10, h: Math.round(br.height * 10) / 10,
    left: Math.round(br.left * 10) / 10, top: Math.round(br.top * 10) / 10,
    rightGap: Math.round((mr.right - br.right) * 10) / 10, bottomGap: Math.round((mr.bottom - br.bottom) * 10) / 10,
    inside: br.left >= mr.left - 0.5 && br.right <= mr.right + 0.5 && br.top >= mr.top - 0.5 && br.bottom <= mr.bottom + 0.5,
    mediaW: Math.round(mr.width * 10) / 10, mediaH: Math.round(mr.height * 10) / 10,
    topRatio: Math.round(((br.top - mr.top) / mr.height) * 1000) / 1000,
    textRects,
    elementAtCenter: (() => { const el = document.elementFromPoint(br.left + br.width / 2, br.top + br.height / 2); return el ? el.tagName + '.' + (el.className || '') : null; })(),
  };
  if (svg) {
    out.svg = {
      tag: svg.tagName, w: Math.round(sr.width * 10) / 10, h: Math.round(sr.height * 10) / 10,
      viewBox: svg.getAttribute('viewBox'), paths: svg.querySelectorAll('path').length,
      fill: svg.getAttribute('fill'), stroke: svg.getAttribute('stroke'),
      computedStroke: scs.stroke, computedStrokeWidth: scs.strokeWidth, display: scs.display,
      attrs: { width: svg.getAttribute('width'), height: svg.getAttribute('height') },
    };
  }
  return out;
}
"""

CARDS_JS = """
() => Array.from(document.querySelectorAll('.pf-card')).map(c => {
  const im = c.querySelector('img'); const fr = c.querySelector('.pf-feat-media, .pf-row-thumb');
  const cs = im ? getComputedStyle(im) : null; const fs = fr ? getComputedStyle(fr) : null;
  return { href: c.getAttribute('href'), frCls: fr ? fr.className : null, fit: cs ? cs.objectFit : null,
           pos: cs ? cs.objectPosition : null, bg: fs ? fs.backgroundColor : null,
           cue: c.querySelectorAll('.pf-tap-cue').length };
})
"""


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


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)

    # ---------- 1) 로컬 파일(HTML·CSS) 내용 검사 ----------
    home_path = os.path.join(ROOT, 'portfolio/index.html')
    css_path = os.path.join(ROOT, 'portfolio/portfolio.css')
    home_txt = open(home_path, encoding='utf-8').read()
    css_txt = open(css_path, encoding='utf-8').read()
    safe_home = git_show('portfolio/index.html').decode('utf-8')
    safe_css = git_show('portfolio/portfolio.css').decode('utf-8')

    check(f'대문 portfolio.css?v={CSS_Q_NEW} 1회', home_txt.count(f'/portfolio/portfolio.css?v={CSS_Q_NEW}') == 1,
          home_txt.count(f'/portfolio/portfolio.css?v={CSS_Q_NEW}'))
    check(f'대문 옛 ?v={CSS_Q_OLD} 0건', CSS_Q_OLD not in home_txt)
    check('대문 .pf-tap-cue 정확히 1개 · aria-hidden="true"', home_txt.count('class="pf-tap-cue"') == 1 and home_txt.count('<span class="pf-tap-cue" aria-hidden="true">') == 1)
    check('대문 유니코드 손가락 이모지(👆) 0건', '\U0001F446' not in home_txt)

    m6 = re.search(r'<a class="pf-card pf-feat" href="/portfolio/6/".*?</a>', home_txt, re.S)
    card6 = m6.group(0) if m6 else ''
    m7 = re.search(r'<a class="pf-card pf-feat" href="/portfolio/7/".*?</a>', home_txt, re.S)
    card7 = m7.group(0) if m7 else ''
    m_media6 = re.search(r'<span class="pf-feat-media[^"]*">(.*?)</span>\s*<span class="pf-feat-body">', card6, re.S)
    media6_inner = m_media6.group(1) if m_media6 else ''
    mb = BADGE_RE.search(media6_inner)
    badge_html = mb.group(0) if mb else ''
    check('6호 .pf-feat-media 안에 .pf-tap-cue 1개', media6_inner.count('pf-tap-cue') >= 1 and badge_html != '')
    check('7호 카드 .pf-tap-cue 0건', 'pf-tap-cue' not in card7)
    check('배지 텍스트 = 눌러서 보기', badge_html.endswith('눌러서 보기</span>'))
    msvg = re.search(r'<svg[^>]*>.*?</svg>', badge_html, re.S)
    svg_html = msvg.group(0) if msvg else ''
    check('배지 SVG width/height 13 · viewBox 0 0 24 24', 'width="13" height="13"' in svg_html and 'viewBox="0 0 24 24"' in svg_html)
    check('배지 SVG 라인( fill="none" stroke="currentColor" · path 4개 · stroke-width 2.4 )',
          'fill="none"' in svg_html and 'stroke="currentColor"' in svg_html and svg_html.count('<path ') == 4 and 'stroke-width="2.4"' in svg_html)
    check('배지 안에 다른 요소 없음(텍스트 + svg 만)', re.sub(r'<svg.*?</svg>|눌러서 보기', '', badge_html.replace('<span class="pf-tap-cue" aria-hidden="true">', '', 1)[:-len('</span>')]) == '')

    # CSS 규칙 확인
    check('CSS .pf-feat-media position:relative', re.search(r'body\.pf-home \.pf-feat-media\{[^}]*position:relative', css_txt) is not None)
    mcss = re.search(r'body\.pf-home \.pf-tap-cue\{(.*?)\}', css_txt, re.S)
    cue_css = mcss.group(1) if mcss else ''
    for needle in ['position:absolute', 'right:8px', 'bottom:8px', 'z-index:2', 'display:inline-flex', 'align-items:center', 'gap:4px',
                   'padding:4px 9px', 'border-radius:999px', 'background:rgba(15,23,42,.78)', 'color:#fff', 'font-size:10.5px',
                   'font-weight:800', 'line-height:1', 'letter-spacing:-.01em', 'box-shadow:0 3px 10px rgba(15,23,42,.22)',
                   'pointer-events:none', 'backdrop-filter:blur(4px)', '-webkit-backdrop-filter:blur(4px)',
                   'word-break:keep-all', 'white-space:nowrap']:
        check(f'CSS .pf-tap-cue "{needle}"', needle in cue_css)
    check('CSS .pf-tap-cue-ico 13×13 · flex:none', re.search(r'body\.pf-home \.pf-tap-cue-ico\{[^}]*width:13px[^}]*height:13px', css_txt) is not None and 'flex:none' in css_txt)

    # 승인된 diff 만 있는지 (로컬 모드)
    if MODE == 'local':
        img_line = '            <img src="/assets/posts/shelter-pyeongsan-6/05-inside.jpg" width="900" height="1200" alt="" loading="lazy" decoding="async">\n'
        exp_home = safe_home.replace(f'/portfolio/portfolio.css?v={CSS_Q_OLD}', f'/portfolio/portfolio.css?v={CSS_Q_NEW}', 1)
        exp_home = exp_home.replace(img_line, img_line + '            ' + badge_html + '\n', 1)
        check('local 대문 diff == 승인된 2곳(CSS 쿼리·6호 배지)만', exp_home == home_txt)
        old_block = """body.pf-home .pf-feat-media{
  display:block;width:100%;aspect-ratio:10 / 9;overflow:hidden;background:var(--pf-cream);
}
"""
        # CSS diff 는 safe_css 대비 추가 블록 + position:relative 만이어야 한다
        css_added_expected = safe_css.replace(old_block,
            """body.pf-home .pf-feat-media{
  position:relative;display:block;width:100%;aspect-ratio:10 / 9;overflow:hidden;background:var(--pf-cream);
}
/* 6호 메인 카드 터치 유도 배지 — 사진 우하단 가장자리에 조용히 얹는 얇은 알약 */
""" + 'body.pf-home .pf-tap-cue{' + cue_css + '}\n' + re.search(r'body\.pf-home \.pf-tap-cue-ico\{[^}]*\}', css_txt).group(0) + '\n', 1)
        check('local CSS diff == 승인 블록(position:relative + .pf-tap-cue + .pf-tap-cue-ico)만', css_added_expected == css_txt)
        changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
        status = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain'], capture_output=True, text=True).stdout.splitlines()
        untracked = [l[3:] for l in status if l.startswith('?? ')]
        allowed = {'portfolio/index.html', 'portfolio/portfolio.css', 'tools/verify-tap-cue.py'}
        check('local 변경 파일 범위 = 대문 · portfolio.css · verify 스크립트', set(changed) | set(untracked) <= allowed, sorted(set(changed) | set(untracked)))
        imgs = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG, '--', 'assets'], capture_output=True, text=True).stdout.strip()
        check('local 원본 이미지·에셋 무변경(assets/)', imgs == '', imgs)

    srv = serve() if MODE == 'local' else None
    try:
        # ---------- 2) HTTP 200 + 서빙 바이트 ----------
        st_home, home_live = fetch(BASE + '/portfolio/')
        check(f'{MODE} HTTP 200 /portfolio/', st_home == 200, st_home)
        check(f'{MODE} 서빙 대문 == 로컬 파일 바이트', sha(home_live.encode('utf-8')) == sha_file(home_path))
        check(f'{MODE} 서빙 대문에 .pf-tap-cue · ?v={CSS_Q_NEW}', 'class="pf-tap-cue"' in home_live and f'portfolio.css?v={CSS_Q_NEW}' in home_live)
        st_css, css_live = fetch_bytes(BASE + f'/portfolio/portfolio.css?v={CSS_Q_NEW}')
        check(f'{MODE} GET portfolio.css?v={CSS_Q_NEW} 200', st_css == 200, st_css)
        check(f'{MODE} 서빙 CSS == 로컬 파일 바이트', sha(css_live) == sha_file(css_path))

        # ---------- 3) 보호 구역 무변경 ----------
        for rel in PROTECTED_FILES:
            base = git_show(rel)
            if MODE == 'local':
                now = open(os.path.join(ROOT, rel), 'rb').read()
            else:
                url = '/' + rel
                if rel.endswith('index.html') and rel != 'index.html':
                    url = '/' + rel[:-len('index.html')]
                st2, now = fetch_bytes(BASE + url)
                if st2 != 200:
                    check(f'{MODE} 보호 무변경 {rel}', False, f'status={st2}')
                    continue
            check(f'{MODE} 보호 무변경 {rel}', sha(now) == sha(base), f'{sha(now)[:12]} vs {sha(base)[:12]}')

        b0, a0 = snip_hashes(safe_home), snip_hashes(home_live)
        diff = [k for k in b0 if a0.get(k) != b0[k]]
        check(f'{MODE} 대문 보호 <head> 스니펫 무변경(robots·canonical·title·desc·JSON-LD·og·twitter·CF)', not diff, diff)

        # 6호·5호 대표 이미지 200 · 원본 바이트 동일
        for rel in [f'assets/posts/{SHELTER}/05-inside.jpg', f'assets/posts/{JINHA}/8-stone-steps.jpg']:
            sti, ib = fetch_bytes(BASE + '/' + rel)
            check(f'{MODE} HTTP 200 {rel.split("/")[-1]} · 원본 바이트 동일', sti == 200 and sha(ib) == sha_file(os.path.join(ROOT, rel)), sti)
        check(f'{MODE} 대문 6호 카드 사진 = 05-inside.jpg 유지', f'src="/assets/posts/{SHELTER}/05-inside.jpg"' in card6)
        check(f'{MODE} 대문 5호 썸네일 = 8-stone-steps.jpg 유지', re.search(r'<a class="pf-card pf-row" href="/portfolio/5/".*?8-stone-steps\.jpg', home_live, re.S) is not None)

        # ---------- 4) Playwright 360×800 DPR2 ----------
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])

            # 4-1) 대문 레이아웃 + 스크린샷
            ctx = new_ctx(b)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': []}
            attach(pg, logs)
            pg.goto(BASE + '/portfolio/', wait_until='load')
            pg.wait_for_timeout(900)
            card_sel = '.pf-card.pf-feat[href="/portfolio/6/"]'
            pg.eval_on_selector(card_sel, 'el => el.scrollIntoView({block: "center"})')
            pg.wait_for_timeout(600)

            img0 = pg.evaluate("""() => { const c = document.querySelector('.pf-card.pf-feat[href="/portfolio/6/"]'); const im = c && c.querySelector('img'); return im ? {src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight, complete: im.complete} : null; }""")
            check(f'{MODE} 6호 카드 이미지 05-inside.jpg 로드(naturalWidth>0)', img0 is not None and img0['src'].endswith('/05-inside.jpg') and img0['complete'] and img0['nw'] > 0, img0)

            lay = pg.evaluate(LAYOUT_JS)
            bd = lay.get('badge', {})
            sv = lay.get('svg', {})
            check(f'{MODE} 페이지 전체 .pf-tap-cue 1개(6호만)', lay['badgeCountAll'] == 1 and lay['badgeCount6'] == 1, (lay['badgeCountAll'], lay['badgeCount6']))
            check(f'{MODE} 배지 가시성(폭·높이 > 0 · 텍스트 눌러서 보기 · aria-hidden)', bd.get('w', 0) > 40 and bd.get('h', 0) > 15 and bd.get('text') == '눌러서 보기' and bd.get('ariaHidden') == 'true', bd)
            check(f'{MODE} 배지 1줄 유지(텍스트 rect 1개 · white-space nowrap · word-break keep-all)',
                  bd.get('textRects') == 1 and bd.get('whiteSpace') == 'nowrap' and bd.get('wordBreak') == 'keep-all', (bd.get('textRects'), bd.get('whiteSpace'), bd.get('wordBreak')))
            check(f'{MODE} 배지 높이 ~21px(얇은 알약: 13px 아이콘 + 상하 4px)', 19.5 <= bd.get('h', 0) <= 23, bd.get('h'))
            check(f'{MODE} 배지 우하단 8px 안착 · 프레임 안 · 1줄 폭이 카드 폭 이내',
                  abs(bd.get('rightGap', -1) - 8) <= 0.6 and abs(bd.get('bottomGap', -1) - 8) <= 0.6 and bd.get('inside') is True and bd.get('w', 999) <= bd.get('mediaW', 0), (bd.get('rightGap'), bd.get('bottomGap'), bd.get('inside'), bd.get('w'), bd.get('mediaW')))
            check(f'{MODE} 배지는 프레임 하단 가장자리(상단 75% 아래) — 의자·테이블 중앙 영역 비가림', bd.get('topRatio', 0) >= 0.75, bd.get('topRatio'))
            check(f'{MODE} 배지 CSS: absolute · z-index 2 · inline-flex(absolute 블록화 → flex) · gap 4px · padding 4px 9px · radius 999px',
                  bd.get('position') == 'absolute' and bd.get('zIndex') == '2' and bd.get('display') in ('inline-flex', 'flex') and bd.get('gap') == '4px' and bd.get('paddingTop') == '4px' and bd.get('paddingRight') == '9px' and bd.get('borderRadius') == '999px',
                  {k: bd.get(k) for k in ('position', 'zIndex', 'display', 'gap', 'paddingTop', 'paddingRight', 'borderRadius')})
            check(f'{MODE} 배지 CSS: 배경 rgba(15,23,42,.78) · 흰 글자 · 10.5px/800 · letter-spacing -0.01em',
                  bd.get('background') == 'rgba(15, 23, 42, 0.78)' and bd.get('color') == 'rgb(255, 255, 255)' and bd.get('fontSize') == '10.5px' and bd.get('fontWeight') == '800' and bd.get('letterSpacing') == '-0.105px',
                  {k: bd.get(k) for k in ('background', 'color', 'fontSize', 'fontWeight', 'letterSpacing')})
            check(f'{MODE} 배지 CSS: pointer-events none · blur(4px) · box-shadow',
                  bd.get('pointerEvents') == 'none' and 'blur(4px)' in (bd.get('backdropFilter') or '') and bd.get('boxShadow', 'none') != 'none',
                  (bd.get('pointerEvents'), bd.get('backdropFilter'), bd.get('boxShadow')))
            check(f'{MODE} 배지 중앙 elementFromPoint = IMG(링크 통과 — 배지가 탭 가로채지 않음)', (bd.get('elementAtCenter') or '').startswith('IMG'), bd.get('elementAtCenter'))
            check(f'{MODE} SVG 13×13 렌더 · path 4개 · stroke 흰색 · fill none',
                  sv.get('w') == 13 and sv.get('h') == 13 and sv.get('paths') == 4 and sv.get('stroke') == 'currentColor' and sv.get('fill') == 'none' and sv.get('computedStroke') == 'rgb(255, 255, 255)' and sv.get('display') == 'block',
                  sv)

            cards = pg.evaluate(CARDS_JS)
            check(f'{MODE} 대문 8장 카드 = /portfolio/1~8/ · .pf-tap-cue 는 6호 1장만', sorted(c['href'] for c in cards) == [f'/portfolio/{i}/' for i in range(1, 9)] and [c['href'] for c in cards if c['cue']] == ['/portfolio/6/'], [(c['href'], c['cue']) for c in cards])
            check(f'{MODE} 1~8호 전 카드 --poster 프레임(object-fit contain · 50% 50% · 크림 바탕)',
                  all(c['fit'] == 'contain' and c['pos'] == '50% 50%' and c['bg'] == 'rgb(250, 246, 236)' for c in cards) and len(cards) == 8,
                  [(c['href'], c['fit'], c['pos'], c['bg']) for c in cards if not (c['fit'] == 'contain' and c['pos'] == '50% 50%' and c['bg'] == 'rgb(250, 246, 236)')])
            check(f'{MODE} 6호 feat-media--poster 2/2 · row-thumb--poster 6/6 유지',
                  home_live.count('class="pf-feat-media pf-feat-media--poster"') == 2 and home_live.count('class="pf-row-thumb pf-row-thumb--poster"') == 6)
            badges_txt = pg.evaluate("""() => { const c = document.querySelector('.pf-card.pf-feat[href="/portfolio/6/"]'); const c7 = document.querySelector('.pf-card.pf-feat[href="/portfolio/7/"]'); return { b6: c.querySelector('.pf-feat-badges').textContent.replace(/\\s+/g, ' ').trim(), b7: c7.querySelector('.pf-feat-badges').textContent.replace(/\\s+/g, ' ').trim() }; }""")
            check(f'{MODE} 기존 배지 줄 유지(6호 핫이슈·공공시설 · 1회 / 7호 히트·12.31 마감)',
                  badges_txt['b6'] == '핫이슈공공시설 · 1회' or ('핫이슈' in badges_txt['b6'] and '공공시설 · 1회' in badges_txt['b6'] and '히트' in badges_txt['b7'] and '12.31 마감' in badges_txt['b7']), badges_txt)
            check(f'{MODE} 360 가로 넘침 0', lay['overflow'] <= 0, lay['overflow'])
            check(f'{MODE} 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'], logs)

            # 스크린샷: 6·7·8·5호 대문 영역 클립
            pg.evaluate('window.scrollTo(0, 0)')
            pg.wait_for_timeout(400)
            clip = pg.evaluate("""() => {
              const ids = ['6', '7', '8', '5'];
              const rs = ids.map(i => document.querySelector('.pf-card[href="/portfolio/' + i + '/"]').getBoundingClientRect());
              const top = Math.min(...rs.map(r => r.top)) + window.scrollY - 10;
              const bottom = Math.max(...rs.map(r => r.bottom)) + window.scrollY + 10;
              return { x: 0, y: Math.max(0, top), width: 360, height: bottom - Math.max(0, top) };
            }""")
            shot_frames = SHOT_LIVE if MODE == 'live' else os.path.join(VERIFY_DIR, 'narutr-walk6-tapcue-local-360.png')
            pg.screenshot(path=shot_frames, full_page=True, clip=clip)
            check(f'{MODE} 스크린샷 저장(6·7·8·5호 대문 영역 클립)', os.path.isfile(shot_frames) and os.path.getsize(shot_frames) > 10000, (shot_frames, clip))

            # 6호 카드 확대 스크린샷 (배지 확인용)
            pg.eval_on_selector(card_sel, 'el => el.scrollIntoView({block: "center"})')
            pg.wait_for_timeout(400)
            shot_card = SHOT_CARD_LIVE if MODE == 'live' else os.path.join(VERIFY_DIR, 'narutr-walk6-tapcue-card-local-360.png')
            pg.locator(card_sel).screenshot(path=shot_card)
            check(f'{MODE} 6호 카드 확대 스크린샷 저장', os.path.isfile(shot_card) and os.path.getsize(shot_card) > 5000, shot_card)
            ctx.close()

            # 4-2) 배지 중앙 탭 → /portfolio/6/ 이동 (pointer-events:none 통과)
            ctx2 = new_ctx(b)
            pg2 = ctx2.new_page()
            logs2 = {'console': [], 'pageerror': []}
            attach(pg2, logs2)
            pg2.goto(BASE + '/portfolio/', wait_until='load')
            pg2.wait_for_timeout(700)
            pg2.eval_on_selector(card_sel, 'el => el.scrollIntoView({block: "center"})')
            pg2.wait_for_timeout(500)
            box = pg2.locator('.pf-card.pf-feat[href="/portfolio/6/"] .pf-tap-cue').bounding_box()
            if box:
                pg2.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                try:
                    pg2.wait_for_url('**/portfolio/6/', timeout=8000)
                    ok_nav = '/portfolio/6/' in pg2.url
                except Exception:
                    ok_nav = False
                check(f'{MODE} 배지 중앙 탭 → /portfolio/6/ 이동(링크 통과)', ok_nav, pg2.url)
                check(f'{MODE} 이동 후 6호 페이지 로드 · h1 존재', pg2.locator('h1').count() >= 1)
            else:
                check(f'{MODE} 배지 중앙 탭 → /portfolio/6/ 이동(링크 통과)', False, 'no box')
            check(f'{MODE} 탭 이동 중 콘솔/페이지 에러 0 (대문)', not logs2['console'], logs2['console'])
            ctx2.close()

            # 4-3) PC 1024 폭에서도 배지 프레임 안 · 1줄 유지
            ctxp = new_ctx(b, width=1024, height=900)
            ctxp.add_init_script('')
            pgp = ctxp.new_page()
            logsp = {'console': [], 'pageerror': []}
            attach(pgp, logsp)
            pgp.goto(BASE + '/portfolio/', wait_until='load')
            pgp.wait_for_timeout(700)
            pgp.eval_on_selector(card_sel, 'el => el.scrollIntoView({block: "center"})')
            pgp.wait_for_timeout(400)
            layp = pgp.evaluate(LAYOUT_JS)
            bdp = layp.get('badge', {})
            check(f'{MODE} PC 1024: 배지 프레임 안 · 우하단 8px · 1줄 · 넘침 0',
                  layp.get('badgeCountAll') == 1 and bdp.get('inside') is True and abs(bdp.get('rightGap', -1) - 8) <= 0.6 and abs(bdp.get('bottomGap', -1) - 8) <= 0.6 and bdp.get('textRects') == 1 and layp.get('overflow', 1) <= 0,
                  (bdp.get('rightGap'), bdp.get('bottomGap'), bdp.get('textRects'), layp.get('overflow')))
            check(f'{MODE} PC 1024 콘솔/페이지 에러 0', not logsp['console'] and not logsp['pageerror'], logsp)
            ctxp.close()

            b.close()

        if MODE == 'live':
            check(f'live 스크린샷 존재 {SHOT_LIVE}', os.path.isfile(SHOT_LIVE) and os.path.getsize(SHOT_LIVE) > 10000)
            check(f'live 6호 카드 스크린샷 존재 {SHOT_CARD_LIVE}', os.path.isfile(SHOT_CARD_LIVE) and os.path.getsize(SHOT_CARD_LIVE) > 5000)
    finally:
        if srv:
            srv.shutdown()

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f'\n=== {MODE.upper()} SUMMARY: {passed}/{total} PASS, {total - passed} FAIL ===', flush=True)
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
