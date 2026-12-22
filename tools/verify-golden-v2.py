#!/usr/bin/env python3
"""나·루터 대문 6건 + 황금 단추 V2 묶음 배포 검증 — 2026-12-22

사용:
  LD_LIBRARY_PATH=/workspace/.debs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/libs \
    python3 tools/verify-golden-v2.py local
  ... python3 tools/verify-golden-v2.py live

검증 항목
· HTTP 200: 대문 1 + 글 8 + PNG 6 + WAV 3 = 18
· 보호 구역 SHA-256: index.html·styles.css·assets/gate.js·assets/gate.css·walk/1~5/index.html·sitemap.xml·robots.txt
  (작업 전 /workspace/tmp/golden-v2-verify/protected-before.sha256 와 대조 · live 는 받아온 바이트와 대조)
· 9개 포트폴리오 페이지 보호 <head> 스니펫(robots·canonical·title·description·JSON-LD·og·twitter·Cloudflare) 무변경
· Cloudflare Web Analytics 스니펫 9/9 유지(token b90117b29c1e4747830e18148e3f5b4d)
· 대문 6건: 새 소개 문구 3줄(옛 소개 삭제) · `나루터 추천 피드` · 6호 `핫이슈` / 7호 `히트` 배지 · `다른 소식 더보기` ·
  `#EFEADF` 제보·요청 박스 · 순서(추천 피드 → 다른 소식 더보기 → 제보 띠)
· 상세 1~8호: 황금 단추 V2 반응 바 3종(like·empathy·followup)·효과음 토글·가짜 숫자 없음(0부터)
· 360×800 / 1280×800: 가로 스크롤 0 · 콘솔 에러 0 · 깨진 이미지 0
· /portfolio/6/ 클릭: 0→1 · 1→0 복귀 · 감사 문구 교체 · 카드 3장 높이 차이 0px · 바 높이 불변 ·
  새로고침 유지(localStorage) · 효과음 토글 기본 OFF→ON 저장 · 효과음 동작(선택 시만·취소 무음·중첩 방지) ·
  prefers-reduced-motion 무애니메이션
· 라이브 스크린샷 4장(downloads/golden-v2-home-360.png · golden-v2-home-full-360.png ·
  golden-v2-home-1280.png · golden-v2-reaction-360.png)
"""
import functools
import hashlib
import json
import os
import re
import struct
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
VERIFY_DIR = '/workspace/tmp/golden-v2-verify'
OUT_FINAL = '/workspace/downloads'
OUT_LOCAL = os.path.join(VERIFY_DIR, 'local-shots')
PORT = 8897
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
PREFIX = 'golden-v2' if MODE == 'live' else 'local-golden-v2'
SHOT_DIR = OUT_FINAL if MODE == 'live' else OUT_LOCAL

OLD_INTRO = '덕계·평산·서창·소주. 직접 가 보고, 확인한 것만 적는 동네 기록이에요.'
EYEBROW = '우리 동네 이야기'
MAIN_TITLE = '우리가 미처 몰랐던 동네의 작은 이야기'
SUB_TITLE = '익숙한 거리에도 새로운 이야기가 있습니다. 오늘도 우리 동네를 조금 더 가까이 들여다봅니다.'
SEC_TOP_OLD = '지금 먼저 볼 글'
SEC_TOP_NEW = '나루터 추천 피드'
SEC_FEED_OLD = '다른 글 보기'
SEC_FEED_NEW = '다른 소식 더보기'
REPORT_T = '나·루터 게시글 요청 · 동네 소식 제보'
REPORT_D = '우리 동네에서 꼭 알아야 할 소식이 있나요? 제보·취재 요청을 보내 주시면 직접 확인해 기록합니다.'
REPORT_B = '제보·요청 보내기'
MAILTO = 'mailto:narutr.desk@gmail.com'
OLD_SERIES = '시 예산 공공시설, 직접 가서 봅니다'
CF_TOKEN = 'b90117b29c1e4747830e18148e3f5b4d'

THANKS = {
    'like': ('좋아요', '좋아요 감사합니다.', 'like-tok.wav'),
    'empathy': ('공감해요', '공감해 주셔서 감사합니다.', 'empathy-ttiring.wav'),
    'followup': ('후속 기사 원해요!', '후속 기사, 꼭 챙겨 볼게요.', 'followup-ppyorong.wav'),
}
OFF_MSG = '눌러보세요.'
ICONS = ['like-off.png', 'like-on.png', 'empathy-off.png', 'empathy-on.png', 'followup-off.png', 'followup-on.png']
SOUNDS = ['like-tok.wav', 'empathy-ttiring.wav', 'followup-ppyorong.wav']

PROTECTED_FILES = [
    ('index.html', '/'),
    ('styles.css', '/styles.css'),
    ('assets/gate.js', '/assets/gate.js'),
    ('assets/gate.css', '/assets/gate.css'),
    ('walk/1/index.html', '/walk/1/index.html'),
    ('walk/2/index.html', '/walk/2/index.html'),
    ('walk/3/index.html', '/walk/3/index.html'),
    ('walk/4/index.html', '/walk/4/index.html'),
    ('walk/5/index.html', '/walk/5/index.html'),
    ('sitemap.xml', '/sitemap.xml'),
    ('robots.txt', '/robots.txt'),
]

results = []


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def start_server():
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)[:400]), flush=True)


def fetch_bytes(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 narouter-verify', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


def fetch(url):
    st, data = fetch_bytes(url)
    return st, data.decode('utf-8', errors='replace')


def sha256_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def snip_hashes(html):
    pats = {
        'robots': r'<meta name="robots"[^>]*>',
        'canonical': r'<link rel="canonical"[^>]*>',
        'naver': r'<meta name="naver-site-verification"[^>]*>',
        'google': r'<meta name="google-site-verification"[^>]*>',
        'cf': r'<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->',
        'title': r'<title>.*?</title>',
        'desc': r'<meta name="description"[^>]*>',
        'ldjson': r'<script type="application/ld\+json">.*?</script>',
        'viewport': r'<meta name="viewport"[^>]*>',
        'charset': r'<meta charset="utf-8">',
        'ogtitle': r'<meta property="og:title"[^>]*>',
        'ogurl': r'<meta property="og:url"[^>]*>',
        'ogimage': r'<meta property="og:image"[^>]*>',
        'twcard': r'<meta name="twitter:card"[^>]*>',
    }
    out = {}
    for k, pat in pats.items():
        m = re.search(pat, html, re.S)
        out[k] = hashlib.sha256(m.group(0).encode()).hexdigest()[:16] if m else None
    return out


OVERFLOW_JS = """() => {
  const out = [];
  const vw = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > vw) out.push('doc scrollWidth ' + document.documentElement.scrollWidth + ' > ' + vw);
  document.querySelectorAll('body *').forEach(el => {
    if (el.closest('.sr-only')) return;
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > vw + 1 || r.left < -1)) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed') return;
      out.push('outside viewport: ' + el.tagName + '.' + el.className + ' left=' + Math.round(r.left) + ' right=' + Math.round(r.right));
    }
    if (el.scrollWidth > el.clientWidth + 2 && el.children.length === 0 && el.textContent.trim().length && !el.closest('.gb-msg')) {
      out.push('text overflow: ' + el.tagName + '.' + el.className + ' ' + el.scrollWidth + '>' + el.clientWidth);
    }
  });
  return out.slice(0, 20);
}"""


def scroll_home_all(pg):
    for _ in range(60):
        done = pg.evaluate("""() => { const before = window.scrollY; window.scrollTo(0, before + 600); return window.scrollY === before || innerHeight + window.scrollY >= document.body.scrollHeight - 1; }""")
        pg.wait_for_timeout(60)
        if done:
            break
    pg.wait_for_timeout(350)


def scroll_reader_all(pg):
    for _ in range(90):
        done = pg.evaluate("""() => { const b=document.getElementById('readerScroll'); if(!b) return true; const before=b.scrollTop; b.scrollTop = before + 500; return b.scrollTop === before || b.scrollTop + b.clientHeight >= b.scrollHeight - 1; }""")
        pg.wait_for_timeout(60)
        if done:
            break
    pg.wait_for_timeout(350)


def attach_logs(pg):
    logs = {'console': [], 'pageerror': [], 'bad': []}
    pg.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
    pg.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
    return logs


def new_ctx(b, **kwargs):
    ctx = b.new_context(**kwargs)
    if MODE == 'local':
        # 로컬(http://127.0.0.1)에서는 Cloudflare 비콘 RUM 전송이 CORS로 막혀 콘솔에 잡히므로,
        # 로컬 검증에서만 비콘 응답을 빈 200으로 대체한다(라이브 검증은 실제 비콘 그대로).
        ctx.route('https://static.cloudflareinsights.com/**', lambda route: route.fulfill(status=200, content_type='application/javascript', body=''))
        ctx.route('https://cloudflareinsights.com/**', lambda route: route.fulfill(status=204, body=''))
    return ctx


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)
    os.makedirs(SHOT_DIR, exist_ok=True)
    if MODE == 'local':
        start_server()

    before_protected = {}
    for line in open(os.path.join(VERIFY_DIR, 'protected-before.sha256'), encoding='utf-8'):
        h, p = line.split()
        before_protected[p] = h
    page_before = json.load(open(os.path.join(VERIFY_DIR, 'page-protected-before.json'), encoding='utf-8'))

    # ---------- 1) HTTP 200: 대문 1 + 글 8 ----------
    st, home_html = fetch(BASE + '/portfolio/')
    check(f'{MODE} HTTP 200 /portfolio/', st == 200, st)
    detail_html = {}
    for n in range(1, 9):
        st, h = fetch(BASE + f'/portfolio/{n}/')
        detail_html[n] = h
        check(f'{MODE} HTTP 200 /portfolio/{n}/', st == 200, st)

    # ---------- 2) 자산: PNG 6 + WAV 3 HTTP 200 · 형식 ----------
    png_ok = True
    for name in ICONS:
        st, b = fetch_bytes(BASE + f'/portfolio/assets/golden-buttons/icons/{name}')
        check(f'{MODE} HTTP 200 icon {name}', st == 200, st)
        if not (b[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', b[16:24]) == (512, 512) and b[25] == 6):
            png_ok = False
            check(f'{MODE} PNG 512×512 RGBA {name}', False, (b[:8], b[16:26]))
    check(f'{MODE} PNG 6개 모두 512×512 RGBA', png_ok)
    wav_ok = True
    for name in SOUNDS:
        st, b = fetch_bytes(BASE + f'/portfolio/assets/golden-buttons/sounds/{name}')
        check(f'{MODE} HTTP 200 sound {name}', st == 200, st)
        if not (b[:4] == b'RIFF' and b[8:12] == b'WAVE'):
            wav_ok = False
            check(f'{MODE} WAV RIFF {name}', False, b[:12])
    check(f'{MODE} WAV 3개 모두 RIFF/WAVE', wav_ok)

    # ---------- 3) 보호 구역 SHA-256 ----------
    for rel, urlpath in PROTECTED_FILES:
        if MODE == 'local':
            h = sha256_file(os.path.join(ROOT, rel))
            ok = h == before_protected.get(rel)
            check(f'{MODE} 보호 SHA-256 무변경 {rel}', ok, (h, before_protected.get(rel)))
        else:
            st, b = fetch_bytes(BASE + urlpath)
            h = hashlib.sha256(b).hexdigest()
            ok = st == 200 and h == before_protected.get(rel)
            check(f'{MODE} 보호 SHA-256 무변경(라이브) {urlpath}', ok, (st, h, before_protected.get(rel)))
    # root protected meta strings (whole-file hash already covers, explicit double-check)
    root_html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    check(f'{MODE} root index.html 네이버·구글 소유확인 메타 유지', 'name="naver-site-verification"' in root_html and 'name="google-site-verification"' in root_html)
    for rel in ['index.html'] + [f'walk/{i}/index.html' for i in range(1, 6)]:
        s = open(os.path.join(ROOT, rel), encoding='utf-8').read()
        check(f'{MODE} {rel} noindex, follow 유지', '<meta name="robots" content="noindex, follow">' in s)
    check(f'{MODE} robots.txt Allow: / 유지', open(os.path.join(ROOT, 'robots.txt'), encoding='utf-8').read().strip().startswith('User-agent') and 'Allow: /' in open(os.path.join(ROOT, 'robots.txt'), encoding='utf-8').read())

    # ---------- 4) 9개 포트폴리오 페이지: 보호 스니펫 무변경 + Cloudflare 9/9 ----------
    pages_html = {'portfolio/index.html': home_html}
    for n in range(1, 9):
        pages_html[f'portfolio/{n}/index.html'] = detail_html[n]
    for p, h in pages_html.items():
        now = snip_hashes(h)
        old = page_before[p]
        diff = [k for k in old if not k.endswith('_v') and now.get(k) != old.get(k)]
        check(f'{MODE} 보호 스니펫 무변경 {p}', not diff, diff)
    cf_ok = 0
    for p, h in pages_html.items():
        if h.count('<!-- Cloudflare Web Analytics -->') == 1 and h.count(CF_TOKEN) == 1 and h.count('static.cloudflareinsights.com/beacon.min.js') == 1:
            cf_ok += 1
    check(f'{MODE} Cloudflare Web Analytics 스니펫 9/9 유지', cf_ok == 9, cf_ok)

    # ---------- 5) 대문 6건 정적 검사 ----------
    check(f'{MODE} 대문 옛 소개 문구 삭제', OLD_INTRO not in home_html)
    check(f'{MODE} 대문 새 eyebrow', f'<p class="pf-eyebrow">{EYEBROW}</p>' in home_html)
    check(f'{MODE} 대문 새 메인 제목', f'<h1 class="pf-intro-title">{MAIN_TITLE}</h1>' in home_html)
    check(f'{MODE} 대문 새 보조 문구', f'<p class="pf-intro-sub">{SUB_TITLE}</p>' in home_html)
    check(f'{MODE} 섹션 제목 교체: {SEC_TOP_NEW}', f'>{SEC_TOP_NEW}</h2>' in home_html and SEC_TOP_OLD not in home_html)
    check(f'{MODE} 섹션 제목 교체: {SEC_FEED_NEW}', f'>{SEC_FEED_NEW}</h2>' in home_html and f'>{SEC_FEED_OLD}</h2>' not in home_html)
    # 카드 블록
    c6 = re.search(r'<a class="pf-card pf-feat[^"]*" href="/portfolio/6/".*?</a>', home_html, re.S)
    c7 = re.search(r'<a class="pf-card pf-feat[^"]*" href="/portfolio/7/".*?</a>', home_html, re.S)
    c6 = c6.group(0) if c6 else ''
    c7 = c7.group(0) if c7 else ''
    check(f'{MODE} 6호 카드 핫이슈 배지(pf-badge-hot)', 'pf-badge-hot' in c6 and '>핫이슈</span>' in c6)
    check(f'{MODE} 7호 카드 히트 배지(pf-badge-hit)', 'pf-badge-hit' in c7 and '>히트</span>' in c7)
    check(f'{MODE} 배지가 썸네일(media) 뒤 본문(body) 안', bool(re.search(r'<span class="pf-feat-media[^"]*">\s*<img[^>]*>\s*</span>\s*<span class="pf-feat-body">\s*<!--[^>]*-->\s*<span class="pf-feat-badges">', c6)) and bool(re.search(r'<span class="pf-feat-media[^"]*">\s*<img[^>]*>\s*</span>\s*<span class="pf-feat-body">\s*<!--[^>]*-->\s*<span class="pf-feat-badges">', c7)), 'badge order')
    check(f'{MODE} 기존 배지도 유지(공공시설 · 1회 / 12.31 마감)', '>공공시설 · 1회</span>' in c6 and '>12.31 마감</span>' in c7)
    pos_top = home_html.find('data-pf-section="top"')
    pos_feed = home_html.find('data-pf-section="feed"')
    pos_series = home_html.find('data-pf-section="series"')
    check(f'{MODE} 섹션 순서: 추천 피드 → 다른 소식 더보기 → #EFEADF 제보 띠', 0 < pos_top < pos_feed < pos_series, (pos_top, pos_feed, pos_series))
    check(f'{MODE} 옛 시리즈 문구 삭제', OLD_SERIES not in home_html and '1회 평산동 이동노동자 쉼터' not in home_html)
    check(f'{MODE} 제보 박스 제목', f'<p class="pf-report-t">{REPORT_T}</p>' in home_html)
    check(f'{MODE} 제보 박스 설명', f'<p class="pf-report-desc">{REPORT_D}</p>' in home_html)
    check(f'{MODE} 제보 버튼 mailto', f'<a class="pf-report-btn" href="{MAILTO}">{REPORT_B}</a>' in home_html)
    check(f'{MODE} 제보 띠 aria-label', 'aria-label="나·루터 게시글 요청 · 동네 소식 제보"' in home_html)

    # CSS/JS 정적 검사
    st, home_css = fetch(BASE + '/portfolio/portfolio.css')
    check(f'{MODE} portfolio.css HTTP {st} · v=20261222-5 링크', st == 200 and '/portfolio/portfolio.css?v=20261222-5' in home_html, st)
    check(f'{MODE} CSS: 새 소개·배지·제보 클래스 존재', all(t in home_css for t in ['.pf-intro-title', '.pf-intro-sub', '.pf-eyebrow', '.pf-badge-hot', '.pf-badge-hit', '.pf-report-t', '.pf-report-desc', '.pf-report-btn']))
    check(f'{MODE} CSS: 핫이슈 코랄 #D06A5D · 히트 황금 #E7C873', 'background:var(--pf-dot)' in home_css and 'background:#E7C873' in home_css)
    check(f'{MODE} CSS: 홈 규칙 body.pf-home 스코프(대문 전용 블록)', home_css.count('body.pf-home .pf-intro-title') >= 1 and 'body.pf-home .pf-badge-hot' in home_css)

    st, gb_css = fetch(BASE + '/portfolio/golden-buttons.css')
    check(f'{MODE} golden-buttons.css HTTP {st}', st == 200, st)
    st, gb_js = fetch(BASE + '/portfolio/golden-buttons.js')
    check(f'{MODE} golden-buttons.js HTTP {st}', st == 200, st)
    check(f'{MODE} golden CSS: 3열 그리드·44px 아이콘·고정 높이·체크 오버레이·reduced-motion', all(t in gb_css for t in ['grid-template-columns:repeat(3,minmax(0,1fr))', 'width:44px;height:44px', 'height:150px', '.gb-tick', 'visibility:hidden', 'prefers-reduced-motion:reduce']))
    check(f'{MODE} golden JS: 475ms/230ms·localStorage 키·어댑터·소리 중첩 방지·reduced-motion', all(t in gb_js for t in ['475', '230', 'narutr:reaction:v2:', 'ReactionAdapter', 'pause()', 'currentTime = 0', 'prefers-reduced-motion', 'like-tok.wav', 'empathy-ttiring.wav', 'followup-ppyorong.wav', '눌러보세요.']))
    for kind, (label, thanks, _snd) in THANKS.items():
        check(f'{MODE} golden JS 문구 {kind}: {thanks}', thanks in gb_js)

    # 상세 8쪽: 반응 바 마크업·링크
    for n in range(1, 9):
        h = detail_html[n]
        css_link = '/portfolio/golden-buttons.css?v=20261222-golden' in h
        js_link = '/portfolio/golden-buttons.js?v=20261222-golden' in h
        bar = f'<section class="gb-bar" id="goldenButtons" data-post-id="{n}"' in h
        cards = re.findall(r'<button class="gb-card" type="button" data-kind="([^"]+)" aria-pressed="false"', h)
        counts0 = h.count('<span class="gb-count" aria-live="polite">0</span>')
        no_fake = 'data-base' not in h
        sound_on = f'id="gbSound{n}"' in h and 'class="gb-sound-input"' in h and '>효과음 켜기<' in h
        before_nav = h.find('class="gb-bar"') < h.find('<nav class="walk-more"') < h.find('class="walk-foot"')
        check(f'{MODE} /portfolio/{n}/ 황금 바 3종(like·empathy·followup) · 0부터 · 가짜 숫자 없음', bar and cards == ['like', 'empathy', 'followup'] and counts0 == 3 and no_fake, (bar, cards, counts0, no_fake))
        check(f'{MODE} /portfolio/{n}/ golden css·js ?v=20261222-golden · 효과음 토글 · walk-more 앞 배치', css_link and js_link and sound_on and before_nav, (css_link, js_link, sound_on, before_nav))
    check(f'{MODE} 대문에는 황금 바 없음(상세 전용)', 'class="gb-bar"' not in home_html)
    # 라벨 정확성(상세 6호 원문)
    h6 = detail_html[6]
    for kind, (label, _thanks, _snd) in THANKS.items():
        check(f'{MODE} 6호 버튼 라벨 {kind} = {label}', f'data-kind="{kind}"' in h6 and f'<span class="gb-label">{label}</span>' in h6)
    check(f'{MODE} 6호 미선택 문구 = {OFF_MSG}', h6.count(f'<span class="gb-msg">{OFF_MSG}</span>') == 3)

    # ----- 6호 현장 사진 정돈 (2026-12-22 추가 지시) -----
    PHOTO_SRCS = ['01-address-plate.jpg', '02-shelter-sign.jpg', '03-entrance-qr.jpg', '04-entry-guide.jpg', '05-inside.jpg', '06-rules-poster.jpg']
    check(f'{MODE} 6호 사진: 히어로 1 · 2열 그리드 1(3장) · 단장 2 · 원본 링크 6', h6.count('pf-photo--hero') == 1 and h6.count('<div class="pf-photo-grid">') == 1 and h6.count('pf-photo--single') == 2 and h6.count('class="pf-photo-link"') == 6 and all(f'/assets/posts/shelter-pyeongsan-6/{s}' in h6 for s in PHOTO_SRCS))
    check(f'{MODE} 6호 사진 원본 링크 target=_blank rel=noopener 6개', h6.count('target="_blank" rel="noopener"') == 6 and all(f'href="/assets/posts/shelter-pyeongsan-6/{s}"' in h6 for s in PHOTO_SRCS))
    photo_pages = [n for n in range(1, 9) if n != 6 and 'pf-photo' in detail_html[n]]
    check(f'{MODE} 다른 글(1~5·7·8호)에는 사진 정돈 클래스 없음(무영향)', not photo_pages, photo_pages)
    st, css6 = fetch(BASE + '/portfolio/portfolio.css')
    check(f'{MODE} CSS: 6호 사진 정돈 규칙(16/10 히어로 · 2열 그리드 8px · 4/3 cover · 둥근 모서리)', all(t in css6 for t in ['.pf-photo--hero .pf-photo-link{aspect-ratio:16 / 10;max-height:220px}', 'grid-template-columns:repeat(2,minmax(0,1fr));gap:8px', '.pf-article .pf-photo-grid a.pf-photo-link{aspect-ratio:4 / 3', 'object-fit:cover', 'border-radius:14px']))

    # ---------- 6) 브라우저 검증 ----------
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])

        # 6-1) 대문: 360×800 · 1280×800
        for w, h, dsf, mob in [(360, 800, 2, True), (1280, 800, 1, False)]:
            ctx = new_ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=dsf, is_mobile=mob, has_touch=mob, locale='ko-KR')
            pg = ctx.new_page()
            logs = attach_logs(pg)
            pg.goto(BASE + '/portfolio/', wait_until='networkidle')
            pg.wait_for_timeout(250)
            scroll_home_all(pg)
            pg.evaluate("() => window.scrollTo(0, 0)")
            pg.wait_for_timeout(250)
            tag = f'{MODE} {w} /portfolio/'
            check(f'{tag}: 콘솔 에러 0', not logs['console'], logs['console'])
            check(f'{tag}: 페이지 에러 0', not logs['pageerror'], logs['pageerror'])
            check(f'{tag}: 4xx/5xx 0', not logs['bad'], logs['bad'])
            ov = pg.evaluate(OVERFLOW_JS)
            check(f'{tag}: 가로 스크롤·넘침 0', not ov, ov)
            imgs = pg.evaluate("() => [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
            check(f'{tag}: 깨진 이미지 0', not imgs, imgs)

            info = pg.evaluate("""() => {
              const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
              const cs = e => getComputedStyle(e), R = e => e.getBoundingClientRect();
              const c6 = q('a.pf-card[href="/portfolio/6/"]'), c7 = q('a.pf-card[href="/portfolio/7/"]');
              const m6 = c6.querySelector('.pf-feat-media'), m7 = c7.querySelector('.pf-feat-media');
              const hot = c6.querySelector('.pf-badge-hot'), hit = c7.querySelector('.pf-badge-hit');
              const secs = qa('#pfList > [data-pf-section]');
              const report = q('.pf-report'), rbtn = q('.pf-report-btn');
              const chips = qa('#pfChips .pf-chip');
              const rows = {}; chips.forEach(c => { const t = Math.round(R(c).top); rows[t] = (rows[t]||0)+1; });
              const introR = R(q('.pf-intro-copy'));
              return {
                eyebrow: q('.pf-eyebrow').textContent.trim(),
                main: q('.pf-intro-title').textContent.trim(),
                sub: q('.pf-intro-sub').textContent.trim(),
                oldIntro: document.body.innerText.includes('덕계·평산·서창·소주. 직접 가 보고'),
                secTitles: qa('#pfList .pf-sec-title').map(e => e.textContent.trim()),
                secOrder: secs.map(s => s.getAttribute('data-pf-section')),
                secTops: secs.map(s => Math.round(R(s).top)),
                reportText: report.textContent.replace(/\\s+/g, ' ').trim(),
                reportBg: cs(report).backgroundColor,
                reportT: q('.pf-report-t').textContent.trim(),
                reportD: q('.pf-report-desc').textContent.trim(),
                reportBtn: rbtn.textContent.trim(), reportHref: rbtn.getAttribute('href'),
                reportBtnH: Math.round(R(rbtn).height),
                hot: {text: hot.textContent.trim(), bg: cs(hot).backgroundColor, color: cs(hot).color, top: Math.round(R(hot).top), mediaBottom: Math.round(R(m6).bottom)},
                hit: {text: hit.textContent.trim(), bg: cs(hit).backgroundColor, color: cs(hit).color, top: Math.round(R(hit).top), mediaBottom: Math.round(R(m7).bottom)},
                card6: {top: Math.round(R(c6).top), bottom: Math.round(R(c6).bottom), left: Math.round(R(c6).left), right: Math.round(R(c6).right)},
                card7: {top: Math.round(R(c7).top), bottom: Math.round(R(c7).bottom), left: Math.round(R(c7).left), right: Math.round(R(c7).right)},
                cardCount: qa('#pfList .pf-card').length,
                chipRows: Object.values(rows),
                intro: {l: Math.round(introR.left), r: Math.round(introR.right), t: Math.round(introR.top)},
                chipsFirstL: Math.round(R(chips[0]).left),
                vh: innerHeight,
              };
            }""")
            check(f'{tag}: 새 소개 3줄', info['eyebrow'] == EYEBROW and info['main'] == MAIN_TITLE and info['sub'] == SUB_TITLE and not info['oldIntro'], info)
            check(f'{tag}: 섹션 제목 = [{SEC_TOP_NEW}, {SEC_FEED_NEW}]', info['secTitles'] == [SEC_TOP_NEW, SEC_FEED_NEW], info['secTitles'])
            check(f'{tag}: DOM 순서 top → feed → series · y좌표 오름차순', info['secOrder'] == ['top', 'feed', 'series'] and info['secTops'][0] < info['secTops'][1] < info['secTops'][2], (info['secOrder'], info['secTops']))
            check(f'{tag}: 핫이슈 = 코랄(#D06A5D) 흰 글자 · 썸네일 아래', info['hot']['text'] == '핫이슈' and info['hot']['bg'] == 'rgb(208, 106, 93)' and info['hot']['color'] == 'rgb(255, 255, 255)' and info['hot']['top'] >= info['hot']['mediaBottom'] - 1, info['hot'])
            check(f'{tag}: 히트 = 황금(#E7C873) 네이비 글자 · 썸네일 아래', info['hit']['text'] == '히트' and info['hit']['bg'] == 'rgb(231, 200, 115)' and info['hit']['color'] == 'rgb(31, 42, 68)' and info['hit']['top'] >= info['hit']['mediaBottom'] - 1, info['hit'])
            check(f'{tag}: 제보 박스 #EFEADF · 제목/설명/버튼/ mailto', info['reportBg'] == 'rgb(239, 234, 223)' and info['reportT'] == REPORT_T and info['reportD'] == REPORT_D and info['reportBtn'] == REPORT_B and info['reportHref'] == MAILTO and info['reportBtnH'] >= 44, info)
            check(f'{tag}: 카드 8장', info['cardCount'] == 8, info['cardCount'])
            check(f'{tag}: 추천 2-Up 2열 (6호·7호 나란히)', info['card6']['top'] - info['card7']['top'] <= 1 and info['card6']['right'] <= info['card7']['left'] + 1, (info['card6'], info['card7']))
            if w == 360:
                check(f'{tag}: 첫 화면(800px)에 추천 피드 2-Up 카드 보임', info['card6']['top'] + 80 < info['vh'] and info['card7']['top'] + 80 < info['vh'], (info['card6'], info['card7'], info['vh']))
                check(f'{tag}: 칩 3×2 그리드', info['chipRows'] == [3, 3], info['chipRows'])
            else:
                check(f'{tag}: PC 소개 왼쪽 + 칩 한 줄 오른쪽', info['chipRows'] == [6] and info['chipsFirstL'] > info['intro']['r'], (info['chipRows'], info['chipsFirstL'], info['intro']))

            # 필터 회귀 sanity
            pg.click('#pfChips .pf-chip[data-filter="public"]')
            pg.wait_for_timeout(100)
            f = pg.evaluate("""() => ({
              cards: [...document.querySelectorAll('#pfList .pf-card')].filter(c => !c.hidden).map(c => c.getAttribute('href')),
              series: !document.querySelector('[data-pf-section="series"]').hidden,
              sw: document.documentElement.scrollWidth, vw: document.documentElement.clientWidth
            })""")
            check(f'{tag}: 필터 공공시설 → 6호 1장·제보 띠 숨김·넘침 0', f['cards'] == ['/portfolio/6/'] and not f['series'] and f['sw'] <= f['vw'], f)
            pg.click('#pfChips .pf-chip[data-filter="all"]')
            pg.wait_for_timeout(100)

            if w == 360:
                pg.evaluate("() => window.scrollTo(0, 0)")
                pg.wait_for_timeout(200)
                pg.screenshot(path=f'{SHOT_DIR}/{PREFIX}-home-360.png')
                pg.screenshot(path=f'{SHOT_DIR}/{PREFIX}-home-full-360.png', full_page=True)
            if w == 1280:
                pg.evaluate("() => window.scrollTo(0, 0)")
                pg.wait_for_timeout(200)
                pg.screenshot(path=f'{SHOT_DIR}/{PREFIX}-home-1280.png')
            pg.close(); ctx.close()

        # 6-2) 상세 8쪽 sanity (360×800): 콘솔·에러·넘침·바 존재
        for n in range(1, 9):
            ctx = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            pg = ctx.new_page()
            logs = attach_logs(pg)
            pg.goto(BASE + f'/portfolio/{n}/', wait_until='networkidle')
            pg.wait_for_timeout(200)
            scroll_reader_all(pg)
            info = pg.evaluate("""() => {
              const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
              const imgs = [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
              const bar = q('.gb-bar');
              return {
                bar: !!bar, cards: qa('.gb-bar .gb-card').length,
                icons: qa('.gb-bar .gb-icon').map(i => ({w: Math.round(i.getBoundingClientRect().width), h: Math.round(i.getBoundingClientRect().height), nw: i.naturalWidth})),
                counts: qa('.gb-bar .gb-count').map(c => c.textContent),
                pr: qa('.gb-bar .gb-card').map(c => c.getAttribute('aria-pressed')),
                sw: document.documentElement.scrollWidth, vw: document.documentElement.clientWidth,
                broken: imgs,
              };
            }""")
            tag = f'{MODE} 360 /portfolio/{n}/'
            check(f'{tag}: 콘솔·페이지 에러·4xx 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
            check(f'{tag}: 가로 넘침 0 · 깨진 이미지 0', info['sw'] <= info['vw'] and not info['broken'], info)
            check(f'{tag}: 황금 바 3장 · 아이콘 44px 로드 · 초기 0/미선택', info['bar'] and info['cards'] == 3 and all(i['w'] == 44 and i['h'] == 44 and i['nw'] == 512 for i in info['icons']) and info['counts'] == ['0', '0', '0'] and info['pr'] == ['false', 'false', 'false'], info)
            pg.close(); ctx.close()

        # 6-2b) /portfolio/6/ 현장 사진 정돈 검증 (360×800)
        ctxp = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
        pgp = ctxp.new_page()
        logsp = attach_logs(pgp)
        pgp.goto(BASE + '/portfolio/6/', wait_until='networkidle')
        pgp.wait_for_timeout(200)
        scroll_reader_all(pgp)
        pinfo = pgp.evaluate("""() => {
          const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
          const cs = e => getComputedStyle(e), R = e => e.getBoundingClientRect();
          const hero = q('.pf-photo--hero'), heroL = hero.querySelector('.pf-photo-link'), heroImg = hero.querySelector('img');
          const grid = q('.pf-photo-grid'), gitems = qa('.pf-photo-grid .pf-photo'), glinks = qa('.pf-photo-grid .pf-photo-link');
          const slinks = qa('.pf-photo--single .pf-photo-link');
          const allLinks = qa('.pf-photo-link'), allImgs = qa('.pf-photo img'), caps = qa('.pf-photo .pf-cap');
          const rr = l => { const r = R(l); return {w: Math.round(r.width), h: Math.round(r.height), ratio: +(r.width / r.height).toFixed(2), fit: cs(l.querySelector('img')).objectFit, radius: cs(l).borderTopLeftRadius, left: Math.round(r.left), top: Math.round(r.top)}; };
          return {
            heroCount: qa('.pf-photo--hero').length, gridCount: qa('.pf-photo-grid').length, gridItems: gitems.length,
            gridCols: cs(grid).gridTemplateColumns.split(' ').length, gridGap: cs(grid).columnGap + '/' + cs(grid).rowGap,
            hero: rr(heroL), heroH: Math.round(R(heroL).height), heroFit: cs(heroImg).objectFit,
            gridRects: glinks.map(rr), gridCapTops: gitems.map(f => Math.round(R(f.querySelector('.pf-cap')).top)),
            gridCapMinH: gitems.map(f => cs(f.querySelector('.pf-cap')).minHeight),
            singleRects: slinks.map(rr),
            linkCount: allLinks.length,
            links: allLinks.map(a => ({href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel')})),
            srcs: allImgs.map(i => i.getAttribute('src').split('/').pop()),
            imgs: allImgs.map(i => ({nw: i.naturalWidth, complete: i.complete})),
            capCount: caps.length,
            sumH: Math.round(allImgs.reduce((s, i) => s + R(i).height, 0)),
            sw: document.documentElement.scrollWidth, vw: document.documentElement.clientWidth,
          };
        }""")
        tp = f'{MODE} 360 /portfolio/6/ 사진'
        check(f'{tp}: 콘솔·페이지 에러·4xx 0 · 가로 넘침 0', not logsp['console'] and not logsp['pageerror'] and not logsp['bad'] and pinfo['sw'] <= pinfo['vw'], logsp)
        check(f'{tp}: 6장 순서대로 로드(원본 900px) · 링크 6개 새 탭 원본', pinfo['srcs'] == PHOTO_SRCS and all(i['nw'] == 900 and i['complete'] for i in pinfo['imgs']) and pinfo['linkCount'] == 6 and all(a['target'] == '_blank' and a['rel'] == 'noopener' and a['href'].endswith(pinfo['srcs'][i]) for i, a in enumerate(pinfo['links'])), (pinfo['srcs'], pinfo['imgs'], pinfo['links'][:2]))
        check(f'{tp}: 히어로 1장 16/10 · 220px 이하 · cover · 둥근 모서리', pinfo['heroCount'] == 1 and 1.55 <= pinfo['hero']['ratio'] <= 1.65 and pinfo['heroH'] <= 221 and pinfo['hero']['fit'] == 'cover' and pinfo['hero']['radius'] == '14px', pinfo['hero'])
        g0, g1, g2 = pinfo['gridRects']
        check(f'{tp}: 2열 그리드 3장 · 2열 · gap 8px · 각 4/3 cover · 둥근 모서리', pinfo['gridCount'] == 1 and pinfo['gridItems'] == 3 and pinfo['gridCols'] == 2 and pinfo['gridGap'] == '8px/8px' and all(1.28 <= g['ratio'] <= 1.38 and g['fit'] == 'cover' and g['radius'] == '11px' for g in pinfo['gridRects']), pinfo['gridRects'])
        check(f'{tp}: 그리드 첫 두 장 나란히(같은 top·오른쪽으로) · 3번째는 두 칸 전체', g0['top'] == g1['top'] and g0['left'] < g1['left'] and g2['top'] > g0['top'] and g2['w'] > g0['w'] * 1.8 and pinfo['gridCapTops'][0] == pinfo['gridCapTops'][1], (pinfo['gridRects'], pinfo['gridCapTops']))
        check(f'{tp}: 그리드 캡션 3개 · 줄맞춤 min-height 32px', pinfo['capCount'] == 6 and all(x == '32px' for x in pinfo['gridCapMinH']), pinfo['gridCapMinH'])
        check(f'{tp}: 단장 2장도 4/3 cover · 260px 이하로 컴팩트', len(pinfo['singleRects']) == 2 and all(1.28 <= s['ratio'] <= 1.38 and s['fit'] == 'cover' and s['h'] <= 261 for s in pinfo['singleRects']), pinfo['singleRects'])
        check(f'{tp}: 표시된 사진 6장 총 높이 1200px 미만(세로 폭주 해소)', pinfo['sumH'] < 1200, pinfo['sumH'])
        pgp.close(); ctxp.close()

        # 6-3) /portfolio/6/ 기능 검증 (360×800, localStorage)
        ctx = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        logs = attach_logs(pg)
        pg.goto(BASE + '/portfolio/6/', wait_until='networkidle')
        pg.wait_for_timeout(250)
        scroll_reader_all(pg)
        pg.evaluate("() => { const b=document.getElementById('readerScroll'); const bar=document.querySelector('.gb-bar'); bar.scrollIntoView({block:'center'}); }")
        pg.wait_for_timeout(250)

        def state():
            return pg.evaluate("""() => {
              const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
              const cs = e => getComputedStyle(e), R = e => e.getBoundingClientRect();
              const bar = q('.gb-bar'), cards = qa('.gb-bar .gb-card');
              return {
                barH: Math.round(R(bar).height),
                cards: cards.map(c => {
                  const r = R(c), icon = c.querySelector('.gb-icon'), msg = c.querySelector('.gb-msg'), tick = c.querySelector('.gb-tick'), lbl = c.querySelector('.gb-label');
                  return {
                    kind: c.getAttribute('data-kind'), pressed: c.getAttribute('aria-pressed'), count: c.querySelector('.gb-count').textContent,
                    msg: msg.textContent, msgSH: msg.scrollHeight, msgCH: msg.clientHeight, msgLines: Math.round(R(msg).height / parseFloat(cs(msg).lineHeight)),
                    src: icon.getAttribute('src'), iconW: Math.round(R(icon).width), iconH: Math.round(R(icon).height),
                    w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top),
                    tickVis: cs(tick).visibility, tickInset: [Math.round(R(c).right - R(tick).right), Math.round(R(tick).top - R(c).top)],
                    label: lbl.textContent.trim(), labelSH: lbl.scrollHeight, labelCH: lbl.clientHeight,
                  };
                }),
                sound: {checked: q('.gb-sound-input').checked, text: q('.gb-sound-text').textContent.trim(), labelH: Math.round(R(q('.gb-sound')).height)},
                keys: Object.keys(localStorage).filter(k => k.indexOf('narutr:reaction:v2:') === 0).sort().map(k => [k, localStorage.getItem(k)]),
              };
            }""")

        s0 = state()
        tag = f'{MODE} 360 /portfolio/6/'
        check(f'{tag}: 초기 3종 0 · 미선택 · 눌러보세요. · 아이콘 44px · 카드 44px+ · 높이 동일', all(c['pressed'] == 'false' and c['count'] == '0' and c['msg'] == OFF_MSG and c['iconW'] == 44 and c['iconH'] == 44 and c['w'] >= 44 and c['h'] >= 44 for c in s0['cards']) and len(set(c['h'] for c in s0['cards'])) == 1, s0['cards'])
        check(f'{tag}: 초기 tick 숨김(우측 상단 CSS 오버레이)', all(c['tickVis'] == 'hidden' for c in s0['cards']) and all(0 <= c['tickInset'][0] <= 20 and 0 <= c['tickInset'][1] <= 20 for c in s0['cards']), [c['tickInset'] for c in s0['cards']])
        check(f'{tag}: 효과음 토글 기본 꺼짐(checked=false) · 라벨 효과음 켜기 · 터치 44px+', s0['sound']['checked'] is False and s0['sound']['text'] == '효과음 켜기' and s0['sound']['labelH'] >= 44, s0['sound'])
        check(f'{tag}: 초기 localStorage 비어 있음', s0['keys'] == [], s0['keys'])
        h0 = s0['barH']; heights0 = [c['h'] for c in s0['cards']]

        # like 클릭: 0→1
        pg.click('.gb-card[data-kind="like"]')
        pg.wait_for_timeout(120)
        s1 = state()
        lk = s1['cards'][0]
        check(f'{tag}: like 클릭 0→1 · 감사 문구 · like-on.png · ✓ 표시', lk['pressed'] == 'true' and lk['count'] == '1' and lk['msg'] == '좋아요 감사합니다.' and lk['src'].endswith('like-on.png') and lk['tickVis'] == 'visible', lk)
        check(f'{tag}: 클릭 후 카드 3장 높이 동일(0px 차이) · 바 높이 불변', len(set(c['h'] for c in s1['cards'])) == 1 and s1['barH'] == h0, (heights0, [c['h'] for c in s1['cards']], h0, s1['barH']))

        # empathy · followup 도 클릭 (최장 문구 2줄 상태)
        pg.click('.gb-card[data-kind="empathy"]')
        pg.click('.gb-card[data-kind="followup"]')
        pg.wait_for_timeout(700)  # 475ms 모션 종료 후
        s2 = state()
        check(f'{tag}: empathy 클릭 → 1 · 공감해 주셔서 감사합니다. · empathy-on.png', s2['cards'][1]['pressed'] == 'true' and s2['cards'][1]['count'] == '1' and s2['cards'][1]['msg'] == '공감해 주셔서 감사합니다.' and s2['cards'][1]['src'].endswith('empathy-on.png'), s2['cards'][1])
        check(f'{tag}: followup 클릭 → 1 · 후속 기사, 꼭 챙겨 볼게요. · followup-on.png', s2['cards'][2]['pressed'] == 'true' and s2['cards'][2]['count'] == '1' and s2['cards'][2]['msg'] == '후속 기사, 꼭 챙겨 볼게요.' and s2['cards'][2]['src'].endswith('followup-on.png'), s2['cards'][2])
        check(f'{tag}: 3장 모두 선택 상태에서도 높이 차이 0px · 바 높이 불변', len(set(c['h'] for c in s2['cards'])) == 1 and s2['barH'] == h0, ([c['h'] for c in s2['cards']], s2['barH'], h0))
        check(f'{tag}: 라벨·감사 문구 2줄 이내로 넘침 없음(높이 고정 유지)', all(c['labelSH'] <= c['labelCH'] + 1 and c['msgSH'] <= c['msgCH'] + 1 for c in s2['cards']), [(c['labelSH'], c['labelCH'], c['msgSH'], c['msgCH']) for c in s2['cards']])
        check(f'{tag}: localStorage 3키 저장', s2['keys'] == [['narutr:reaction:v2:6:empathy', '1'], ['narutr:reaction:v2:6:followup', '1'], ['narutr:reaction:v2:6:like', '1']], s2['keys'])

        # like 해제: 1→0 복귀
        pg.click('.gb-card[data-kind="like"]')
        pg.wait_for_timeout(350)  # 230ms 해제 모션 후
        s3 = state()
        lk3 = s3['cards'][0]
        check(f'{tag}: like 재클릭 1→0 복귀 · 눌러보세요. · like-off.png · ✓ 숨김', lk3['pressed'] == 'false' and lk3['count'] == '0' and lk3['msg'] == OFF_MSG and lk3['src'].endswith('like-off.png') and lk3['tickVis'] == 'hidden', lk3)
        check(f'{tag}: 해제 후에도 높이 차이 0px · 바 높이 불변', len(set(c['h'] for c in s3['cards'])) == 1 and s3['barH'] == h0, ([c['h'] for c in s3['cards']], s3['barH'], h0))
        check(f'{tag}: 해제 키 제거(like)', ['narutr:reaction:v2:6:like', '1'] not in s3['keys'], s3['keys'])

        # like 다시 선택 → 새로고침 유지
        pg.click('.gb-card[data-kind="like"]')
        pg.wait_for_timeout(650)
        pg.reload(wait_until='networkidle')
        pg.wait_for_timeout(250)
        sr = state()
        check(f'{tag}: 새로고침 후 3종 선택·숫자 1·감사 문구·-on 아이콘 유지', all(c['pressed'] == 'true' and c['count'] == '1' for c in sr['cards']) and [c['msg'] for c in sr['cards']] == [THANKS['like'][1], THANKS['empathy'][1], THANKS['followup'][1]] and all(c['src'].endswith('-on.png') for c in sr['cards']), sr['cards'])
        # 효과음 토글 ON 저장
        pg.click('.gb-sound')
        pg.wait_for_timeout(150)
        so = state()
        check(f'{tag}: 효과음 토글 OFF→ON · localStorage sound=1', so['sound']['checked'] is True and ['narutr:reaction:v2:sound', '1'] in so['keys'], (so['sound'], so['keys']))
        pg.reload(wait_until='networkidle')
        pg.wait_for_timeout(250)
        so2 = state()
        check(f'{tag}: 새로고침 후 효과음 토글 ON 유지', so2['sound']['checked'] is True, so2['sound'])

        # 1280×800 상세: 넘침 0 · 높이 동일
        pg.close(); ctx.close()

        ctxw = new_ctx(b, viewport={'width': 1280, 'height': 800}, device_scale_factor=1, is_mobile=False, has_touch=False, locale='ko-KR')
        pgw = ctxw.new_page()
        logsw = attach_logs(pgw)
        pgw.goto(BASE + '/portfolio/6/', wait_until='networkidle')
        pgw.wait_for_timeout(250)
        scroll_reader_all(pgw)
        ovw = pgw.evaluate(OVERFLOW_JS)
        infw = pgw.evaluate("""() => {
          const qa = s => [...document.querySelectorAll(s)];
          const cs = e => getComputedStyle(e);
          return {
            cards: qa('.gb-bar .gb-card').map(c => Math.round(c.getBoundingClientRect().height)),
            barW: Math.round(document.querySelector('.gb-bar').getBoundingClientRect().width),
            broken: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src),
            cols: cs(document.querySelector('.gb-row')).gridTemplateColumns.split(' ').length,
          };
        }""")
        check(f'{MODE} 1280 /portfolio/6/: 콘솔·에러·4xx 0 · 가로 넘침 0 · 깨진 이미지 0', not logsw['console'] and not logsw['pageerror'] and not logsw['bad'] and not ovw and not infw['broken'], (logsw, ovw, infw['broken']))
        check(f'{MODE} 1280 /portfolio/6/: 황금 바 3열 · 카드 높이 동일', infw['cols'] == 3 and len(set(infw['cards'])) == 1, infw)
        pgw.close(); ctxw.close()

        # 6-4) 효과음 동작 검증 (Audio 가로채기 · 새 컨텍스트)
        ctxa = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
        pga = ctxa.new_page()
        pga.add_init_script("""
          window.__audioLog = [];
          function FakeAudio(src) {
            this.src = src; this.volume = 1; this.currentTime = 0;
            window.__audioLog.push({ type: 'new', src: String(src) });
          }
          FakeAudio.prototype.play = function () {
            this.currentTime = 0.3;
            window.__audioLog.push({ type: 'play', src: String(this.src) });
            return Promise.resolve();
          };
          FakeAudio.prototype.pause = function () {
            window.__audioLog.push({ type: 'pause', src: String(this.src), ct: this.currentTime });
          };
          window.Audio = FakeAudio;
        """)
        logs_a = attach_logs(pga)
        pga.goto(BASE + '/portfolio/6/', wait_until='networkidle')
        pga.wait_for_timeout(250)
        # 기본 꺼짐: 선택해도 소리 없음
        pga.click('.gb-card[data-kind="like"]')
        pga.wait_for_timeout(100)
        pga.click('.gb-card[data-kind="like"]')
        pga.wait_for_timeout(100)
        check(f'{MODE} 6호 효과음 기본 꺼짐: 클릭해도 Audio 생성/재생 0', pga.evaluate("() => window.__audioLog.length") == 0, pga.evaluate("() => window.__audioLog"))
        # 켜기 → like 선택 → 소리 재생
        pga.click('.gb-sound')
        pga.wait_for_timeout(100)
        pga.click('.gb-card[data-kind="like"]')
        pga.wait_for_timeout(100)
        lg1 = pga.evaluate("() => window.__audioLog.slice()")
        check(f'{MODE} 6호 효과음 ON: like 선택 시 like-tok.wav 1회 재생', any(e['type'] == 'new' and e['src'].endswith('like-tok.wav') for e in lg1) and any(e['type'] == 'play' and e['src'].endswith('like-tok.wav') for e in lg1), lg1)
        # empathy 선택 → 이전 like 소리 pause + empathy 재생 (중첩 방지)
        pga.click('.gb-card[data-kind="empathy"]')
        pga.wait_for_timeout(100)
        lg2 = pga.evaluate("() => window.__audioLog.slice()")
        pause_like = [e for e in lg2 if e['type'] == 'pause' and e['src'].endswith('like-tok.wav')]
        play_emp = [e for e in lg2 if e['type'] == 'play' and e['src'].endswith('empathy-ttiring.wav')]
        check(f'{MODE} 6호 효과음: 다음 버튼 선택 시 이전 소리 pause() 후 새 소리 재생', bool(pause_like) and bool(play_emp), lg2)
        # empathy 해제 → 무음 (새 재생 0, pause 발생)
        n_before = len(pga.evaluate("() => window.__audioLog"))
        pga.click('.gb-card[data-kind="empathy"]')
        pga.wait_for_timeout(100)
        lg3 = pga.evaluate("() => window.__audioLog.slice()")
        check(f'{MODE} 6호 효과음: 취소 시 무음(새 재생 없음 · pause 기록)', len(lg3) > n_before and not any(e['type'] == 'play' for e in lg3[n_before:]) and any(e['type'] == 'pause' for e in lg3[n_before:]), lg3[n_before:])
        # followup 선택 → 해당 WAV
        pga.click('.gb-card[data-kind="followup"]')
        pga.wait_for_timeout(100)
        lg4 = pga.evaluate("() => window.__audioLog.slice()")
        check(f'{MODE} 6호 효과음: followup → followup-ppyorong.wav 재생', any(e['type'] == 'play' and e['src'].endswith('followup-ppyorong.wav') for e in lg4), lg4[-3:])
        check(f'{MODE} 6호 효과음 테스트 콘솔 에러 0', not logs_a['console'] and not logs_a['pageerror'], logs_a)
        pga.close(); ctxa.close()

        # 6-5) prefers-reduced-motion
        ctxr = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR', reduced_motion='reduce')
        pgr = ctxr.new_page()
        pgr.goto(BASE + '/portfolio/6/', wait_until='networkidle')
        pgr.wait_for_timeout(200)
        pgr.evaluate("() => document.querySelector('.gb-bar').scrollIntoView({block:'center'})")
        pgr.click('.gb-card[data-kind="like"]')
        pgr.wait_for_timeout(60)
        red = pgr.evaluate("""() => {
          const c = document.querySelector('.gb-card[data-kind="like"]');
          const icon = c.querySelector('.gb-icon');
          return {pressed: c.getAttribute('aria-pressed'), count: c.querySelector('.gb-count').textContent, msg: c.querySelector('.gb-msg').textContent, anims: icon.getAnimations().length, cls: c.classList.contains('gb-animating')};
        }""")
        check(f'{MODE} 6호 reduced-motion: 상태/숫자/문구 교체는 정상 · 모션 0', red['pressed'] == 'true' and red['count'] == '1' and red['msg'] == THANKS['like'][1] and red['anims'] == 0 and not red['cls'], red)
        pgr.close(); ctxr.close()

        # 6-6) 라이브 스크린샷 4장 중 반응 바 (선택 상태)
        if MODE == 'live':
            ctxs = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            pgs = ctxs.new_page()
            pgs.goto(BASE + '/portfolio/6/', wait_until='networkidle')
            pgs.wait_for_timeout(250)
            scroll_reader_all(pgs)
            pgs.evaluate("() => document.querySelector('.gb-bar').scrollIntoView({block:'center'})")
            pgs.wait_for_timeout(250)
            for k in ['like', 'empathy', 'followup']:
                pgs.click(f'.gb-card[data-kind="{k}"]')
                pgs.wait_for_timeout(80)
            pgs.wait_for_timeout(900)  # 475ms 모션·+1 종료
            pgs.evaluate("() => document.querySelector('.gb-bar').scrollIntoView({block:'center'})")
            pgs.wait_for_timeout(300)
            pgs.screenshot(path=f'{OUT_FINAL}/golden-v2-reaction-360.png')
            pgs.close(); ctxs.close()

            # 6호 사진 정돈 스크린샷 (360×800)
            ctxp2 = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            pgp2 = ctxp2.new_page()
            pgp2.goto(BASE + '/portfolio/6/', wait_until='networkidle')
            pgp2.wait_for_timeout(200)
            scroll_reader_all(pgp2)
            pgp2.evaluate("() => { const sc=document.getElementById('readerScroll'); const hero=document.querySelector('.pf-photo--hero'); sc.scrollTop += hero.getBoundingClientRect().top - sc.getBoundingClientRect().top - 6; }")
            pgp2.wait_for_timeout(350)
            pgp2.screenshot(path=f'{OUT_FINAL}/golden-v2-walk6-photos-360.png')
            pgp2.close(); ctxp2.close()

        b.close()

    fails = [n for n, ok in results if not ok]
    print('\nTOTAL', len(results), 'PASS', len(results) - len(fails), 'FAIL', len(fails))
    for n in fails:
        print('FAILED:', n)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
