#!/usr/bin/env python3
"""나·루터 /portfolio/ 대문 리디자인 검증 — 2026-12-22 (네이버 피드형 2-Up + 피드)

사용:
  LD_LIBRARY_PATH=/workspace/.debs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/libs \
    python3 tools/verify-door.py local
  ... python3 tools/verify-door.py live

· 360×800(주 기준) · 390×844 · 840×800(경계) · 1280×800 Playwright Chromium
· 페이지마다 콘솔 에러 0 · 페이지 에러 0 · 4xx/5xx 0 · 가로 넘침 0 · 이미지 로드 · lazy 끝까지 스크롤
· 홈 대문: 헤드(타이틀·description·canonical·og·twitter·robots·JSON-LD) 무변경, portfolio.css?v=20261222-3
  · body.pf-home 스코프 · 임시·제출용 문구 0 · 나루TR 텍스트 · 칩 6종(360 3×2 / 840+ 한 줄)
  · 대표 2-Up(360부터 2열) · 배지 사진 밖 · 표지 2장 contain(크림 #FAF6EC) · 메타 1줄
  · 필터 6종: 카드·섹션·시리즈 띠 표시/숨김
· 상세 1쪽(/portfolio/6/) 회귀 sanity
· 스크린샷: local → downloads/door-local-*.png / live → downloads/door-live-*.png (필수 4장)
"""
import functools
import os
import re
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = '/workspace/downloads'
PORT = 8895
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
PREFIX = 'door-local' if MODE == 'local' else 'door-live'

# 데이터 기준(기존 portfolio/index.html 원문 + 각 상세 글에서 확인한 값)
INTRO = '덕계·평산·서창·소주. 직접 가 보고, 확인한 것만 적는 동네 기록이에요.'
CHIPS = [('all', '전체 (8)'), ('life', '생활정보'), ('public', '공공시설'), ('walk', '동네 산책'), ('pause', '동네 쉼표'), ('trip', '나들이')]
FEAT = {
    '6': dict(cat='public', badge='공공시설 · 1회', title='평산동 이동노동자 간이쉼터',
              desc='문이 잠긴 줄 알았던 24시간 무인 쉼터. 문밖 유리 너머로 확인한 내부와 QR 출입 방법까지 정리했어요.',
              meta='양산 평산 · 확인 12.21 현장', img='/assets/posts/shelter-pyeongsan-6/02-shelter-sign.jpg', fit='cover'),
    '7': dict(cat='life', badge='12.31 마감', title='희망양산 급식카드 12.31 마감',
              desc='하나카드 전용 IC카드로 재발급하는 기간과 선한영향력가게 3곳, 웅상권 식사 가맹점 참고 목록 30곳을 모았어요.',
              meta='양산 웅상 · 확인 12.21 공식', img='/assets/posts/mealcare-7/cover-mealcard.png', fit='contain'),
}
FEED = [
    ('8', 'life', '생활정보 · 양산 웅상', '겨울방학 틈새돌봄, 지역아동센터 7곳 정리', '확인 12.21 공식 · 지킴이', '/assets/posts/gapcare-8/cover-gapcare.png', 'contain'),
    ('5', 'trip', '다른 동네 나들이 · 울산 진하', '남편이 가출을 했어요.', '12.17 · 나그네', '/assets/posts/jinha-walk-5/thumb-auto-tent.jpg', 'cover'),
    ('2', 'walk', '동네 산책 · 양산 서창', '까악~! 서창 화단에서 움직이는 하얀 솜뭉치', '12.09 · 뱃사공', '/assets/posts/seochang-rabbit-2/thumb-mystery.jpg', 'cover'),
    ('1', 'walk', '동네 산책 · 양산 덕계', '차로만 지나치던 덕계 육교, 올라가 본 적 있으신가요?', '12.05 · 지킴이', '/assets/posts/deokgye-walk-1/overpass-blur.jpg', 'cover'),
    ('3', 'pause', '동네 쉼표 · 양산 덕계', '덕계 평일 오후 2시, 2층 통창을 통째로 빌리는 법', '12.12 · 지킴이', '/assets/posts/deokgye-mcd-3/window-seat.jpg', 'cover'),
    ('4', 'trip', '다른 동네 나들이 · 경북 포항', '출장 숙박비 15만 원… 그래도 인정한 포항의 밤', '12.15 · 뱃사공', '/assets/posts/pohang-fireworks-4/thumb-homigot.jpg', 'cover'),
]
SERIES = '시 예산 공공시설, 직접 가서 봅니다 — 1회 평산동 이동노동자 쉼터 · 다음엔 덕계 스마트도서관, 황토길'
FOOT = [
    '나·루터 (나루TR) · 양산 웅상권 독립 로컬 미디어',
    '현장과 공식 자료를 확인한 범위에서 전합니다. 가기 전에 전화로 한 번 더 확인해 두시면 좋아요.',
    '© 2026 나·루터',
]
BANNED_BODY = ['PUBLIC PORTFOLIO', '공개 포트폴리오', '비밀번호 없이', '2027 추진 방향', '포트폴리오 게시판', '포트폴리오', '인기 순위']
HEAD_KEEP = [
    '<title>포트폴리오 — 나·루터 (나루TR) · 양산 웅상권 독립 로컬 미디어</title>',
    '<meta name="description" content="나·루터(나루TR) 공개 포트폴리오 — 광고 0% · 양산 웅상권 독립 로컬 미디어.',
    '<meta name="robots" content="index, follow">',
    '<link rel="canonical" href="https://narouter.kr/portfolio/">',
    '<meta property="og:title" content="포트폴리오 — 나·루터 (나루TR)">',
    '<meta property="og:url" content="https://narouter.kr/portfolio/">',
    '<meta name="twitter:card" content="summary_large_image">',
    '<script type="application/ld+json">',
    '"@type": "CollectionPage"',
    'portfolio.css?v=20261222-3',
]
PROTECTED_MARKERS_6 = [
    '<body class="reader-open">',
    'portfolio.css?v=20261222-2',
    '문이 잠긴 줄 알았어요 — 평산동 이동노동자 간이쉼터',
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
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)), flush=True)


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 narouter-verify', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode('utf-8', errors='replace')


def head_of(html):
    return html.split('</head>', 1)[0]


def body_of(html):
    return html.split('<body', 1)[1]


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
    if (el.scrollWidth > el.clientWidth + 2 && el.children.length === 0 && el.textContent.trim().length) {
      out.push('text overflow: ' + el.tagName + '.' + el.className + ' ' + el.scrollWidth + '>' + el.clientWidth);
    }
  });
  return out.slice(0, 20);
}"""


def scroll_all(pg, has_reader=False):
    for _ in range(90):
        if has_reader:
            done = pg.evaluate("""() => { const b=document.getElementById('readerScroll'); const before=b.scrollTop; b.scrollTop = before + 500; return b.scrollTop === before || b.scrollTop + b.clientHeight >= b.scrollHeight - 1; }""")
        else:
            done = pg.evaluate("""() => { const before=window.scrollY; window.scrollTo(0, before + 600); return window.scrollY === before || innerHeight + window.scrollY >= document.body.scrollHeight - 1; }""")
        pg.wait_for_timeout(70)
        if done:
            break
    pg.wait_for_timeout(350)


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    if MODE == 'local':
        start_server()

    # ---------- 1) 원문 HTML·CSS·JS 검사 ----------
    st, hi = fetch(BASE + '/portfolio/')
    check(f'{MODE} /portfolio/: HTTP {st}', st == 200, st)
    hd = head_of(hi)
    for s in HEAD_KEEP:
        check(f'{MODE} head 유지: {s[:58]}', s in hd)
    body = body_of(hi)
    check(f'{MODE} body class="pf-home"', bool(re.search(r'<body[^>]*class="pf-home"', hi)))
    check(f'{MODE} portfolio.js?v=20261222-2 로드', '<script src="/portfolio/portfolio.js?v=20261222-2"></script>' in hi)
    check(f'{MODE} body 에 <script> JSON-LD 외 head 내용 침범 없음', 'CollectionPage' not in body)
    vis = re.sub(r'<script[\s\S]*?</script>', ' ', body)
    vis = re.sub(r'<[^>]+>', ' ', vis)
    for w in BANNED_BODY:
        check(f'{MODE} 본문 금지 문구 0: {w}', w not in vis and w not in body, (vis.count(w), body.count(w)))
    check(f'{MODE} HTML 나루TR 텍스트 >=1', body.count('나루TR') >= 2, body.count('나루TR'))
    check(f'{MODE} 우측 알약 = 나루TR (포트폴리오 없음)', '<span class="pf-top-code"><b>나루TR</b></span>' in body)
    check(f'{MODE} 한 줄 소개 원문', f'<p class="pf-intro">{INTRO}</p>' in body)

    # 칩 6종 (순서·라벨·data-filter)
    chips_html = re.findall(r'<button[^>]*class="[^"]*pf-chip[^"]*"[^>]*data-filter="([^"]+)"[^>]*>([^<]+)</button>', body)
    check(f'{MODE} 칩 6종 (순서·라벨)', [tuple(x) for x in chips_html] == CHIPS, chips_html)

    # 카드 구조·제목·메타·data-cat
    card_blocks = re.findall(r'<a class="pf-card[^"]*" href="([^"]+)" data-cat="([^"]+)"[\s\S]*?</a>', body)
    hrefs = [c[0] for c in card_blocks]
    check(f'{MODE} 카드 8장 순서 (2-Up 6·7 → 피드 8·5·2·1·3·4)', hrefs == ['/portfolio/6/', '/portfolio/7/', '/portfolio/8/', '/portfolio/5/', '/portfolio/2/', '/portfolio/1/', '/portfolio/3/', '/portfolio/4/'], hrefs)
    cats = {h.split('/')[2]: c for h, c in card_blocks}
    expect_cats = {'6': 'public', '7': 'life', '8': 'life', '5': 'trip', '2': 'walk', '1': 'walk', '3': 'pause', '4': 'trip'}
    check(f'{MODE} data-cat 8장 원문값 유지', cats == expect_cats, cats)

    blocks = re.findall(r'<a class="pf-card[^\n]*href="/portfolio/(\d)/"[^\n]*>([\s\S]*?)</a>', body)
    bmap = {n: b for n, b in blocks}
    for n, f in FEAT.items():
        b = bmap.get(n, '')
        check(f'{MODE} {n}호 배지 원문: {f["badge"]}', f'<span class="pf-feat-badge' in b and f'>{f["badge"]}</span>' in b)
        check(f'{MODE} {n}호 제목 원문', f'<span class="pf-feat-title">{f["title"]}</span>' in b)
        check(f'{MODE} {n}호 PC 전용 설명 원문', f'<span class="pf-feat-desc">{f["desc"]}</span>' in b)
        check(f'{MODE} {n}호 메타 원문', f'<span class="pf-feat-meta">{f["meta"]}</span>' in b)
        check(f'{MODE} {n}호 사진 경로', f'src="{f["img"]}"' in b)
        # 배지가 사진(media) 바깥 = media 닫힌 뒤 body 안
        check(f'{MODE} {n}호 배지 사진 바깥(media 뒤→body 안)', bool(re.search(r'<span class="pf-feat-media[^"]*">\s*<img[^>]*>\s*</span>\s*<span class="pf-feat-body">\s*<span class="pf-feat-badge', b)), 'badge order')
        check(f'{MODE} {n}호 표지 contain 클래스', ('pf-feat-media--poster' in b) == (f['fit'] == 'contain'))
    for n, cat, tag, title, meta, img, fit in FEED:
        b = bmap.get(n, '')
        check(f'{MODE} 피드 {n}호 태그·제목·메타', f'<span class="pf-row-tag">{tag}</span>' in b and f'<span class="pf-row-title">{title}</span>' in b and f'<span class="pf-row-meta">{meta}</span>' in b, (tag, title, meta))
        check(f'{MODE} 피드 {n}호 사진 경로', f'src="{img}"' in b, img)
        check(f'{MODE} 피드 {n}호 표지 contain 클래스', ('pf-row-thumb--poster' in b) == (fit == 'contain'))
    check(f'{MODE} 섹션 머리 1: 지금 먼저 볼 글 / 광고 0% · 직접 확인 기준', '>지금 먼저 볼 글</h2>' in body and '>광고 0% · 직접 확인 기준</p>' in body)
    check(f'{MODE} 섹션 머리 2: 다른 글 보기 / 생활정보 · 걸어서 본 동네', '>다른 글 보기</h2>' in body and '>생활정보 · 걸어서 본 동네</p>' in body)
    series_txt = re.search(r'<p class="pf-series-tx">([\s\S]*?)</p>', body)
    series_plain = re.sub(r'<[^>]+>', '', series_txt.group(1)).strip() if series_txt else ''
    check(f'{MODE} 시리즈 띠 원문', series_plain == SERIES, series_plain)
    foot = [re.sub(r'<[^>]+>', '', m).strip() for m in re.findall(r'<p class="pf-foot-(?:brand|desc|copy)">([\s\S]*?)</p>', body)]
    check(f'{MODE} 푸터 3줄 원문', foot == FOOT, foot)
    check(f'{MODE} aria-labelledby/role 구조 유지', 'role="tablist"' in body and 'aria-live="polite"' in body and 'id="pfEmpty"' in body)
    check(f'{MODE} data-pf-section 3개 (top·series·feed)', re.findall(r'data-pf-section="([^"]+)"', body) == ['top', 'series', 'feed'], re.findall(r'data-pf-section="([^"]+)"', body))

    # CSS / JS
    st, css = fetch(BASE + '/portfolio/portfolio.css')
    check(f'{MODE} portfolio.css HTTP {st}', st == 200, st)
    home_css = css.split('/* ----- 상세 페이지', 1)[0]
    check(f'{MODE} CSS: 대문 전용 토큰(#FAF6EC·#EFEADF·#D06A5D)', all(t in home_css for t in ['#FAF6EC', '#EFEADF', '#D06A5D']))
    check(f'{MODE} CSS: 마감 배지 1.5px solid #1F2A44 · 크림 배경', '1.5px solid #1F2A44' in home_css and 'background:var(--pf-cream)' in home_css)
    check(f'{MODE} CSS: 2-Up 항상 2열 (repeat(2,minmax(0,1fr)))', 'grid-template-columns:repeat(2,minmax(0,1fr))' in home_css)
    check(f'{MODE} CSS: 360 칩 3열 (repeat(3,minmax(0,1fr)))', 'grid-template-columns:repeat(3,minmax(0,1fr))' in home_css)
    check(f'{MODE} CSS: PC 브레이크포인트 840px', '@media (min-width:840px)' in home_css)
    check(f'{MODE} CSS: 표지 contain 규칙 2종', 'pf-feat-media--poster img{object-fit:contain' in home_css and 'pf-row-thumb--poster img{object-fit:contain' in home_css)
    check(f'{MODE} CSS: keep-all·overflow-wrap anywhere', 'word-break:keep-all' in home_css and 'overflow-wrap:anywhere' in home_css)
    # 대문 규칙 전부 body.pf-home 스코프인지 (선언 블록 밖 선택자만 검사)
    stripped = re.sub(r'/\*[\s\S]*?\*/', '', home_css)
    stripped = re.sub(r'@media[^{]*\{', '', stripped)
    sels = []
    depth = 0
    buf = ''
    for ch in stripped:
        if ch == '{':
            if depth == 0 and buf.strip():
                sels.append(buf.strip())
            buf = ''
            depth += 1
        elif ch == '}':
            depth -= 1
            buf = ''
        else:
            buf += ch
    bad_sels = [s for s in sels if not all(part.strip().startswith('body.pf-home') for part in s.split(','))]
    check(f'{MODE} CSS: 대문 규칙 전부 body.pf-home 스코프', not bad_sels, bad_sels[:5])
    check(f'{MODE} CSS: 상세 페이지 규칙 보존 (.pf-callout·.pf-shops·.pf-look·.pf-acc)', all(t in css for t in ['.pf-callout', '.pf-shops', '.pf-look', '.pf-acc', '.pf-detail-foot']))
    st, js = fetch(BASE + '/portfolio/portfolio.js')
    check(f'{MODE} portfolio.js HTTP {st}', st == 200, st)
    check(f'{MODE} JS: 섹션 숨김(data-pf-section)·시리즈 처리', 'data-pf-section' in js and "isSeries" in js and '.pf-card:not([hidden])' in js)

    # 링크 HTTP 200 (홈 + 8편)
    for n in [''] + [f'{i}/' for i in range(1, 9)]:
        st, _h = fetch(BASE + f'/portfolio/{n}')
        check(f'{MODE} 링크 /portfolio/{n} HTTP {st}', st == 200, st)
    st, h6 = fetch(BASE + '/portfolio/6/')
    for s in PROTECTED_MARKERS_6:
        check(f'{MODE} 상세 6호 회귀 표식 유지: {s[:44]}', s in h6)

    # ---------- 2) 브라우저 검증 ----------
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        for w, h, dsf, mob in [(360, 800, 2, True), (390, 844, 2, True), (840, 800, 1, False), (1280, 800, 1, False)]:
            ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf, is_mobile=mob, has_touch=mob, locale='ko-KR')
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            pg.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
            pg.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
            pg.goto(BASE + '/portfolio/', wait_until='networkidle')
            pg.wait_for_timeout(300)
            scroll_all(pg)
            pg.evaluate("() => window.scrollTo(0,0)")
            pg.wait_for_timeout(250)
            tag = f'{MODE} {w} /portfolio/'
            check(f'{tag}: 콘솔 에러 0', not logs['console'], logs['console'])
            check(f'{tag}: 페이지 에러 0', not logs['pageerror'], logs['pageerror'])
            check(f'{tag}: 4xx/5xx 0', not logs['bad'], logs['bad'])
            ov = pg.evaluate(OVERFLOW_JS)
            check(f'{tag}: 가로 넘침·텍스트 넘침 0', not ov, ov)
            imgs = pg.evaluate("() => [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
            check(f'{tag}: 깨진 이미지 0', not imgs, imgs)

            info = pg.evaluate("""() => {
              const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)];
              const cs = e => getComputedStyle(e);
              const R = e => e.getBoundingClientRect();
              const chipEls = qa('#pfChips .pf-chip');
              const rows = {}; chipEls.forEach(c => { const t = Math.round(R(c).top); rows[t] = (rows[t]||0)+1; });
              const c6 = q('a.pf-card[href="/portfolio/6/"]'), c7 = q('a.pf-card[href="/portfolio/7/"]');
              const r6 = R(c6), r7 = R(c7);
              const badge6 = c6.querySelector('.pf-feat-badge'), media6 = c6.querySelector('.pf-feat-media');
              const badge7 = c7.querySelector('.pf-feat-badge'), media7 = c7.querySelector('.pf-feat-media');
              const feedEls = qa('.pf-feed .pf-row').map(e => { const r = R(e); return {l:Math.round(r.left), t:Math.round(r.top), w:Math.round(r.width)}; });
              const metas = qa('.pf-feat-meta,.pf-row-meta').map(m => ({t:m.textContent, lines: Math.round(R(m).height / parseFloat(cs(m).lineHeight)), sw:m.scrollWidth, cw:m.clientWidth}));
              const tags = qa('.pf-row-tag').map(m => ({t:m.textContent, sw:m.scrollWidth, cw:m.clientWidth}));
              const introR = R(q('.pf-intro'));
              const chipRects = chipEls.map(c => { const r = R(c); return {t:c.textContent.trim(), l:Math.round(r.left), r:Math.round(r.right), w:Math.round(r.width), h:Math.round(r.height), top:Math.round(r.top)}; });
              return {
                chipRows: Object.values(rows), chipRects, introR: {l:Math.round(introR.left), r:Math.round(introR.right), t:Math.round(introR.top)},
                sticky: cs(q('.pf-top')).position,
                dot: cs(q('.brand-dot')).color,
                pill: q('.pf-top-code').textContent.trim(),
                intro: q('.pf-intro').textContent,
                secVis: qa('[data-pf-section]').map(s => [s.getAttribute('data-pf-section'), !s.hidden && cs(s).display !== 'none']),
                top2: {topDiff: Math.abs(r6.top - r7.top), r6: [Math.round(r6.left), Math.round(r6.right), Math.round(r6.width), Math.round(r6.top), Math.round(r6.bottom)], r7: [Math.round(r7.left), Math.round(r7.right), Math.round(r7.width), Math.round(r7.top), Math.round(r7.bottom)], gridCols: cs(q('.pf-top2')).gridTemplateColumns.split(' ').length},
                badge6Outside: R(badge6).top >= R(media6).bottom - 1, badge7Outside: R(badge7).top >= R(media7).bottom - 1,
                badge6InBody: badge6.parentElement.classList.contains('pf-feat-body'), badge7InBody: badge7.parentElement.classList.contains('pf-feat-body'),
                badge6Bg: cs(badge6).backgroundColor, badge6Color: cs(badge6).color,
                badge7Bg: cs(badge7).backgroundColor, badge7Color: cs(badge7).color,
                poster7Fit: cs(c7.querySelector('.pf-feat-media--poster img')).objectFit,
                poster7Bg: cs(c7.querySelector('.pf-feat-media--poster')).backgroundColor,
                poster6Fit: cs(c6.querySelector('.pf-feat-media img')).objectFit,
                poster8Fit: cs(q('.pf-row-thumb--poster img')).objectFit, poster8Bg: cs(q('.pf-row-thumb--poster')).backgroundColor,
                descDisp: cs(q('.pf-feat-desc')).display, descText: q('.pf-feat-desc').textContent,
                series: {bg: cs(q('.pf-series')).backgroundColor, bl: cs(q('.pf-series')).borderLeftWidth + ' ' + cs(q('.pf-series')).borderLeftColor, t: q('.pf-series-tx').textContent},
                feedEls, metas, tags,
                secTitle: [q('.pf-sec--top .pf-sec-title').textContent, q('.pf-sec--top .pf-sec-sub').textContent, q('.pf-sec--feed .pf-sec-title').textContent, q('.pf-sec--feed .pf-sec-sub').textContent],
                cards: qa('#pfList .pf-card').length,
                foot: qa('.pf-foot p').map(e => e.textContent),
              };
            }""")
            check(f'{tag}: 칩 6종', len(info['chipRects']) == 6 and [c['t'] for c in info['chipRects']] == [c[1] for c in CHIPS], [c['t'] for c in info['chipRects']])
            check(f'{tag}: 헤더 sticky', info['sticky'] == 'sticky', info['sticky'])
            check(f'{tag}: 점 코랄 #D06A5D (rgb 208,106,93)', info['dot'] == 'rgb(208, 106, 93)', info['dot'])
            check(f'{tag}: 우측 알약 = 나루TR', info['pill'] == '나루TR', info['pill'])
            check(f'{tag}: 소개 문구', info['intro'] == INTRO)
            check(f'{tag}: 카드 8장', info['cards'] == 8, info['cards'])
            check(f'{tag}: 섹션 머리 4줄', info['secTitle'] == ['지금 먼저 볼 글', '광고 0% · 직접 확인 기준', '다른 글 보기', '생활정보 · 걸어서 본 동네'], info['secTitle'])
            check(f'{tag}: 2-Up 항상 2열 (360 포함) + side-by-side', info['top2']['gridCols'] == 2 and info['top2']['topDiff'] <= 1 and info['top2']['r6'][1] <= info['top2']['r7'][0] + 1 and info['top2']['r6'][2] >= 120, info['top2'])
            check(f'{tag}: 배지 사진 밖(카드 본문 안)', info['badge6Outside'] and info['badge7Outside'] and info['badge6InBody'] and info['badge7InBody'], (info['badge6Outside'], info['badge7Outside']))
            check(f'{tag}: 공공시설 배지 = 네이비 bg + 흰 글자', info['badge6Bg'] == 'rgb(31, 42, 68)' and info['badge6Color'] == 'rgb(255, 255, 255)', (info['badge6Bg'], info['badge6Color']))
            check(f'{tag}: 마감 배지 = 크림 bg + 네이비 글자', info['badge7Bg'] == 'rgb(250, 246, 236)' and info['badge7Color'] == 'rgb(31, 42, 68)', (info['badge7Bg'], info['badge7Color']))
            check(f'{tag}: 7호 표지 contain + 크림(#FAF6EC)', info['poster7Fit'] == 'contain' and info['poster7Bg'] == 'rgb(250, 246, 236)', (info['poster7Fit'], info['poster7Bg']))
            check(f'{tag}: 8호 표지 contain + 크림(#FAF6EC)', info['poster8Fit'] == 'contain' and info['poster8Bg'] == 'rgb(250, 246, 236)', (info['poster8Fit'], info['poster8Bg']))
            check(f'{tag}: 6호 현장 사진 cover', info['poster6Fit'] == 'cover', info['poster6Fit'])
            check(f'{tag}: 시리즈 띠 (bg #EFEADF · 좌측 3px 네이비 · 원문)', info['series']['bg'] == 'rgb(239, 234, 223)' and info['series']['bl'] == '3px rgb(31, 42, 68)' and info['series']['t'] == SERIES, info['series'])
            check(f'{tag}: 메타 8개 모두 1줄(줄바꿈 0)·넘침 0', all(m['lines'] == 1 and m['sw'] <= m['cw'] + 1 for m in info['metas']), info['metas'])
            check(f'{tag}: 피드 태그 6개 1줄(넘침 0)', all(m['sw'] <= m['cw'] + 1 for m in info['tags']), info['tags'])
            if w < 840:
                check(f'{tag}: 칩 3×2 균형 그리드', info['chipRows'] == [3, 3], info['chipRows'])
                check(f'{tag}: 칩 균등 폭(±1px)·화면 안·높이 >=40', max(c['w'] for c in info['chipRects']) - min(c['w'] for c in info['chipRects']) <= 1 and all(c['l'] >= 0 and c['r'] <= w for c in info['chipRects']) and min(c['h'] for c in info['chipRects']) >= 40, info['chipRects'])
                check(f'{tag}: PC 전용 설명 숨김', info['descDisp'] == 'none', info['descDisp'])
                check(f'{tag}: 피드 1열', all(abs(f['l'] - info['feedEls'][0]['l']) <= 1 for f in info['feedEls']) and info['feedEls'][1]['t'] > info['feedEls'][0]['t'], info['feedEls'][:2])
            else:
                check(f'{tag}: 칩 한 줄 (6개)', info['chipRows'] == [6], info['chipRows'])
                check(f'{tag}: 칩이 소개 오른쪽 + 화면 안', min(c['l'] for c in info['chipRects']) > info['introR']['r'] and all(c['r'] <= w for c in info['chipRects']) and max(abs(c['top'] - info['chipRects'][0]['top']) for c in info['chipRects']) <= 1, info['chipRects'])
                check(f'{tag}: PC 전용 설명 표시', info['descDisp'] == 'block', info['descDisp'])
                check(f'{tag}: 피드 2열', abs(info['feedEls'][0]['t'] - info['feedEls'][1]['t']) <= 1 and info['feedEls'][0]['l'] < info['feedEls'][1]['l'] and info['feedEls'][2]['t'] > info['feedEls'][0]['t'] and abs(info['feedEls'][2]['l'] - info['feedEls'][0]['l']) <= 1, info['feedEls'][:3])
                check(f'{tag}: 피드 2열 컬럼 폭 균등', abs(info['feedEls'][0]['w'] - info['feedEls'][1]['w']) <= 1, (info['feedEls'][0]['w'], info['feedEls'][1]['w']))
            check(f'{tag}: 푸터 3줄', info['foot'] == FOOT, info['foot'])

            # 필터 6종: 카드·섹션·카운트
            expect = {
                'all': (8, ['/portfolio/6/', '/portfolio/7/', '/portfolio/8/', '/portfolio/5/', '/portfolio/2/', '/portfolio/1/', '/portfolio/3/', '/portfolio/4/'], {'top': True, 'series': True, 'feed': True}, '전체 8편'),
                'life': (2, ['/portfolio/7/', '/portfolio/8/'], {'top': True, 'series': False, 'feed': True}, '생활정보 2편'),
                'public': (1, ['/portfolio/6/'], {'top': True, 'series': False, 'feed': False}, '공공시설 1편'),
                'walk': (2, ['/portfolio/2/', '/portfolio/1/'], {'top': False, 'series': False, 'feed': True}, '동네 산책 2편'),
                'pause': (1, ['/portfolio/3/'], {'top': False, 'series': False, 'feed': True}, '동네 쉼표 1편'),
                'trip': (2, ['/portfolio/5/', '/portfolio/4/'], {'top': False, 'series': False, 'feed': True}, '다른 동네 나들이 2편'),
            }
            for fid, label in CHIPS:
                pg.click(f'#pfChips .pf-chip[data-filter="{fid}"]')
                pg.wait_for_timeout(90)
                stt = pg.evaluate("""() => {
                  const vis=s=>!s.hidden && getComputedStyle(s).display!=='none';
                  return {
                    cards: [...document.querySelectorAll('#pfList .pf-card')].filter(c=>!c.hidden && vis(c)).map(c=>c.getAttribute('href')),
                    secs: Object.fromEntries([...document.querySelectorAll('[data-pf-section]')].map(s=>[s.getAttribute('data-pf-section'), vis(s)])),
                    cnt: document.getElementById('pfCount').textContent,
                    active: document.querySelector('#pfChips .pf-chip.is-active').textContent.trim(),
                    sw: document.documentElement.scrollWidth, vw: document.documentElement.clientWidth,
                    emptyHidden: document.getElementById('pfEmpty').hidden,
                  };
                }""")
                ecnt, ecards, esecs, ecnt_txt = expect[fid]
                check(f'{tag}: 필터 {fid} → {ecnt}편 · 카드/섹션/카운트', stt['cards'] == ecards and stt['secs'] == esecs and stt['cnt'] == ecnt_txt and stt['active'] == label and stt['emptyHidden'] and stt['sw'] <= stt['vw'], stt)
            pg.click('#pfChips .pf-chip[data-filter="all"]')
            pg.wait_for_timeout(120)
            back = pg.evaluate("""() => ({cards: [...document.querySelectorAll('#pfList .pf-card')].filter(c=>!c.hidden).length, secs: Object.fromEntries([...document.querySelectorAll('[data-pf-section]')].map(s=>[s.getAttribute('data-pf-section'), !s.hidden && getComputedStyle(s).display!=='none']))})""")
            check(f'{tag}: 전체 복귀 → 8장 + 두 섹션 + 시리즈 띠', back['cards'] == 8 and back['secs'] == {'top': True, 'series': True, 'feed': True}, back)

            # 스크린샷 (라이브 필수 3장 + 로컬 대조)
            if w == 360:
                pg.evaluate("() => window.scrollTo(0,0)")
                pg.wait_for_timeout(200)
                pg.screenshot(path=f'{OUT}/{PREFIX}-360.png')
                pg.screenshot(path=f'{OUT}/{PREFIX}-360-full.png', full_page=True)
            if w == 1280:
                pg.evaluate("() => window.scrollTo(0,0)")
                pg.wait_for_timeout(200)
                pg.screenshot(path=f'{OUT}/{PREFIX}-1280.png')
            pg.close(); ctx.close()

        # 상세 1쪽(/portfolio/6/) sanity — 360 뷰포트
        ctx = b.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
        pg = ctx.new_page()
        logs = {'console': [], 'pageerror': [], 'bad': []}
        pg.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
        pg.on('response', lambda r: logs['bad'].append(f'{r.status} {r.url}') if r.status >= 400 else None)
        pg.goto(BASE + '/portfolio/6/', wait_until='networkidle')
        pg.wait_for_timeout(300)
        scroll_all(pg, has_reader=True)
        pg.evaluate("() => { const b=document.getElementById('readerScroll'); if (b) b.scrollTop = 0; }")
        pg.wait_for_timeout(250)
        d6 = pg.evaluate("""() => {
          const h1 = document.querySelector('h1'); const body = document.body;
          const t = getComputedStyle(document.querySelector('.pf-callout') || document.body);
          return {h1: h1 ? h1.textContent.trim() : '', cls: body.className, sw: document.documentElement.scrollWidth, vw: document.documentElement.clientWidth, pfHome: body.classList.contains('pf-home')};
        }""")
        check(f'{MODE} 360 /portfolio/6/: 콘솔·에러·4xx 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
        check(f'{MODE} 360 /portfolio/6/: body.pf-home 아님(대문 CSS 미적용)', d6['cls'] == 'reader-open' and not d6['pfHome'], d6)
        check(f'{MODE} 360 /portfolio/6/: 제목·가로 넘침 0', '이동노동자 간이쉼터' in d6['h1'] and d6['sw'] <= d6['vw'], d6)
        pg.screenshot(path=f'{OUT}/{PREFIX}-walk6-360.png')
        pg.close(); ctx.close()
        b.close()

    fails = [n for n, ok in results if not ok]
    print('TOTAL', len(results), 'PASS', len(results) - len(fails), 'FAIL', len(fails))
    for n in fails:
        print('FAILED:', n)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
