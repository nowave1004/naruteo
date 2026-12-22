#!/usr/bin/env python3
"""나·루터 황금 단추 V2 Supabase 실시간 연동 배포 검증 — 2026-12-22

사용:
  LD_LIBRARY_PATH=/workspace/.debs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/libs \\
    python3 tools/verify-supabase-reactions.py local
  ... python3 tools/verify-supabase-reactions.py live

검증 항목
· HTTP 200: /portfolio/ 1 + 글 8 + golden-buttons.js(?v=20261222-sb)
· 1~8호: 스크립트 캐시 쿼리 ?v=20261222-sb · 안내 문구 '모두의 응원이 실시간으로 모여요.' (옛 문구 0건) · CSS ?v=20261222-golden 유지
· 보호 구역 SHA-256 무변경 11/11 (index.html·styles.css·gate.js·gate.css·walk/1~5·sitemap.xml·robots.txt)
· 포트폴리오 9페이지 보호 <head> 스니펫(canonical·robots·title·description·JSON-LD·og·twitter·Cloudflare) 무변경
· 대문 /portfolio/ 무변경 · golden-buttons.css·portfolio.css·portfolio.js 무변경(local)
· 시작 전 DB 모든 count == 0
· 360×800 1~8호: 실시간 GET 응답 200 · 3종 카운트 0 · 가로 넘침 0 · 콘솔/페이지 에러 0
· /portfolio/6/ 교차 브라우저(A·B) 실측:
    A 좋아요 클릭(즉시 0→1 낙관적) → RPC 응답 1 → localStorage '1'
    B(빈 localStorage 새 컨텍스트) 접속 → 1 표시(전 세계 합산 증명)
    A 좋아요 취소(즉시 1→0) → RPC 응답 0 → B 새로고침 0 → DB row count 0
· 3종(like·empathy·followup) 각각 0→1→0 왕복
· local 전용: RPC 실패 시 원복 + 안내 문구, 초기 GET 실패 시 localStorage 폴백,
  HTTP 500 원복, 연타 방지(inFlight, RPC 1회), 효과음 토글·재생 유지, reduced-motion 무모션
· 라이브 스크린샷: downloads/supabase-live-reaction-360.png (live 모드)
"""
import functools
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
VERIFY_DIR = '/workspace/tmp/supabase-sb-verify'
OUT_FINAL = '/workspace/downloads'
OUT_LOCAL = os.path.join(VERIFY_DIR, 'local-shots')
PORT = 8898
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'

SB_URL = 'https://sluupjpyaacppgukrkpu.supabase.co'
SB_KEY = 'sb_publishable_EVuI8Kmhkp7h9r32se4mgw_QvN_7_hv'
SB_HEADERS = {'apikey': SB_KEY, 'Authorization': 'Bearer ' + SB_KEY, 'Accept': 'application/json'}

NOTE_NEW = '모두의 응원이 실시간으로 모여요.'
NOTE_OLD = '지금은 이 기기에만 기록돼요.'
NOTE_ERR = '지금은 연결이 잠시 느려요. 잠시 후 다시 눌러 주세요.'
SCRIPT_SRC = '/portfolio/golden-buttons.js?v=20261222-sb'
CSS_SRC = '/portfolio/golden-buttons.css?v=20261222-golden'
CF_TOKEN = 'b90117b29c1e4747830e18148e3f5b4d'
SHOT_LIVE = os.path.join(OUT_FINAL, 'supabase-live-reaction-360.png')

THANKS = {
    'like': '좋아요 감사합니다.',
    'empathy': '공감해 주셔서 감사합니다.',
    'followup': '후속 기사, 꼭 챙겨 볼게요.',
}
OFF_MSG = '눌러보세요.'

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
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)[:500]), flush=True)


def fetch_bytes(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 narouter-verify', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


def fetch(url):
    st, data = fetch_bytes(url)
    return st, data.decode('utf-8', errors='replace')


def sha256_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def sb_get_all():
    url = SB_URL + '/rest/v1/narutr_reactions?select=post_id,kind,count&order=post_id.asc,kind.asc'
    req = urllib.request.Request(url, headers=dict(SB_HEADERS, **{'Cache-Control': 'no-cache'}))
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def sb_get_post(post_id):
    url = SB_URL + '/rest/v1/narutr_reactions?post_id=eq.' + str(post_id) + '&select=kind,count&order=kind.asc'
    req = urllib.request.Request(url, headers=dict(SB_HEADERS, **{'Cache-Control': 'no-cache'}))
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def sb_rpc(post_id, kind, delta):
    url = SB_URL + '/rest/v1/rpc/narutr_reaction_toggle'
    body = json.dumps({'p_post_id': str(post_id), 'p_kind': kind, 'p_delta': delta}).encode('utf-8')
    req = urllib.request.Request(url, data=body, method='POST',
                                 headers=dict(SB_HEADERS, **{'Content-Type': 'application/json'}))
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def cleanup_db():
    """테스트 중 실패로 남은 양수 카운트를 0으로 되돌린다(RPC 는 -1 씩만 허용)."""
    fixed = []
    try:
        for row in sb_get_all():
            c = int(row.get('count', 0))
            while c > 0:
                sb_rpc(row['post_id'], row['kind'], -1)
                c -= 1
            if int(row.get('count', 0)) > 0 or c != int(row.get('count', 0)):
                fixed.append(row)
        return sb_get_all()
    except Exception as e:  # noqa
        print('cleanup_db error:', e, flush=True)
        return None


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


def attach_logs(pg):
    logs = {'console': [], 'pageerror': []}
    pg.on('console', lambda m: logs['console'].append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: logs['pageerror'].append(str(e)))
    return logs


def new_ctx(b, **kwargs):
    ctx = b.new_context(**kwargs)
    if MODE == 'local':
        # 로컬(http://127.0.0.1)에서는 Cloudflare 비콘 RUM 전송이 CORS로 막혀 콘솔에 잡히므로,
        # 로컬 검증에서만 비콘 응답을 빈 200/204으로 대체한다(라이브 검증은 실제 비콘 그대로).
        ctx.route('https://static.cloudflareinsights.com/**', lambda route: route.fulfill(status=200, content_type='application/javascript', body=''))
        ctx.route('https://cloudflareinsights.com/**', lambda route: route.fulfill(status=204, body=''))
    return ctx


CARD_JS = """(kind) => {
  const c = document.querySelector('.gb-card[data-kind="' + kind + '"]');
  return {
    count: c.querySelector('.gb-count').textContent,
    pressed: c.getAttribute('aria-pressed'),
    msg: c.querySelector('.gb-msg').textContent,
    icon: (c.querySelector('.gb-icon').getAttribute('src') || '').split('/').pop(),
    own: localStorage.getItem('narutr:reaction:v2:6:' + kind) === '1'
  };
}"""


def card_state(pg, kind):
    return pg.evaluate(CARD_JS, kind)


def click_now(pg, kind):
    """클릭 직후(응답을 기다리지 않은) 낙관적 화면 상태를 같은 JS 태스크 안에서 읽는다."""
    return pg.evaluate("""(kind) => {
      const c = document.querySelector('.gb-card[data-kind="' + kind + '"]');
      c.click();
      return {
        count: c.querySelector('.gb-count').textContent,
        pressed: c.getAttribute('aria-pressed'),
        msg: c.querySelector('.gb-msg').textContent
      };
    }""", kind)


def is_get_reactions(r):
    return '/rest/v1/narutr_reactions' in r.url and r.request.method == 'GET'


def is_rpc(r):
    return '/rest/v1/rpc/narutr_reaction_toggle' in r.url and r.request.method == 'POST'


def is_rpc_req(r):
    return '/rest/v1/rpc/narutr_reaction_toggle' in r.url and r.method == 'POST'


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)
    os.makedirs(SHOT_DIR := (OUT_FINAL if MODE == 'live' else OUT_LOCAL), exist_ok=True)
    if MODE == 'local':
        start_server()

    before_protected = {}
    for line in open(os.path.join(VERIFY_DIR, 'protected-before.sha256'), encoding='utf-8'):
        h, p = line.split()
        before_protected[p] = h
    page_before = json.load(open(os.path.join(VERIFY_DIR, 'page-protected-before.json'), encoding='utf-8'))
    other_before = {}
    for line in open(os.path.join(VERIFY_DIR, 'other-before.sha256'), encoding='utf-8'):
        h, p = line.split(None, 1)
        other_before[p.strip()] = h

    # ---------- 0) 시작 전 DB 깨끗함 ----------
    rows0 = sb_get_all()
    check(f'{MODE} 시작 전 DB 모든 count == 0', all(int(r['count']) == 0 for r in rows0), rows0)

    # ---------- 1) HTTP 200 + 정적 검사 ----------
    st, home_bytes = fetch_bytes(BASE + '/portfolio/')
    check(f'{MODE} HTTP 200 /portfolio/', st == 200, st)
    home_html = home_bytes.decode('utf-8', errors='replace')
    check(f'{MODE} 대문 /portfolio/ 바이트 무변경', hashlib.sha256(home_bytes).hexdigest() == sha256_file(os.path.join(ROOT, 'portfolio/index.html')))

    detail_html = {}
    for n in range(1, 9):
        st, h = fetch(BASE + f'/portfolio/{n}/')
        detail_html[n] = h
        check(f'{MODE} HTTP 200 /portfolio/{n}/', st == 200, st)
        check(f'{MODE} {n}호 스크립트 ?v=20261222-sb 1회', h.count('src="' + SCRIPT_SRC + '"') == 1, h.count(SCRIPT_SRC))
        check(f'{MODE} {n}호 옛 스크립트 ?v=20261222-golden 스크립트 태그 0건', 'golden-buttons.js?v=20261222-golden' not in h)
        check(f'{MODE} {n}호 안내 문구 새 문구 1회', h.count('<p class="gb-note">' + NOTE_NEW + '</p>') == 1, h.count(NOTE_NEW))
        check(f'{MODE} {n}호 옛 안내 문구 0건', NOTE_OLD not in h)
        check(f'{MODE} {n}호 CSS ?v=20261222-golden 유지', ('href="' + CSS_SRC + '"') in h)
        check(f'{MODE} {n}호 data-post-id="{n}"', ('data-post-id="' + str(n) + '"') in h)
        check(f'{MODE} {n}호 Cloudflare 스니펫 유지', CF_TOKEN in h)

    st, js = fetch(BASE + '/portfolio/golden-buttons.js?v=20261222-sb')
    check(f'{MODE} HTTP 200 golden-buttons.js?v=20261222-sb', st == 200, st)
    check(f'{MODE} golden-buttons.js 로컬 파일과 바이트 동일', hashlib.sha256(js.encode('utf-8')).hexdigest() == sha256_file(os.path.join(ROOT, 'portfolio/golden-buttons.js')))
    for needle in [SB_URL, SB_KEY, '/rest/v1/narutr_reactions?post_id=eq.', '/rest/v1/rpc/narutr_reaction_toggle', 'readCounts', 'inFlight', 'AbortController']:
        check(f'{MODE} golden-buttons.js 포함 "{needle[:44]}"', needle in js)
    check(f'{MODE} golden-buttons.js 옛 선배포 문구 0건', 'localStorage 안전 선배포' not in js)

    # ---------- 2) 보호 구역 SHA-256 ----------
    for rel, urlpath in PROTECTED_FILES:
        if MODE == 'local':
            h = sha256_file(os.path.join(ROOT, rel))
            check(f'{MODE} 보호 SHA-256 무변경 {rel}', h == before_protected.get(rel), (h, before_protected.get(rel)))
        else:
            st, b = fetch_bytes(BASE + urlpath)
            h = hashlib.sha256(b).hexdigest()
            check(f'{MODE} 보호 SHA-256 무변경(라이브) {urlpath}', st == 200 and h == before_protected.get(rel), (st, h, before_protected.get(rel)))

    if MODE == 'local':
        for rel in ['portfolio/golden-buttons.css', 'portfolio/portfolio.css', 'portfolio/portfolio.js', 'portfolio/index.html']:
            check(f'{MODE} 무변경(로컬) {rel}', sha256_file(os.path.join(ROOT, rel)) == other_before.get(rel))
        root_html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
        check(f'{MODE} root index.html 네이버·구글 소유확인 메타 유지', 'name="naver-site-verification"' in root_html and 'name="google-site-verification"' in root_html)
        for rel in ['index.html'] + [f'walk/{i}/index.html' for i in range(1, 6)]:
            s = open(os.path.join(ROOT, rel), encoding='utf-8').read()
            check(f'{MODE} {rel} noindex, follow 유지', '<meta name="robots" content="noindex, follow">' in s)

    # ---------- 3) 9개 포트폴리오 페이지 보호 <head> 스니펫 무변경 ----------
    pages_html = {'portfolio/index.html': home_html}
    for n in range(1, 9):
        pages_html[f'portfolio/{n}/index.html'] = detail_html[n]
    for rel, html in pages_html.items():
        now = snip_hashes(html)
        before = page_before[rel]
        keys = [k for k in now if not k.endswith('_v')]
        diff = [k for k in keys if now.get(k) != before.get(k)]
        check(f'{MODE} 보호 head 스니펫 무변경 {rel}', not diff, diff)

    rpc_counter = {'n': 0}

    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])

        # ---------- 4) 360×800 · 1~8호 초기 로드: 실 GET 200 · 3종 0 · 넘침 0 · 에러 0 ----------
        for n in range(1, 9):
            ctx = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            pg = ctx.new_page()
            logs = attach_logs(pg)
            try:
                with pg.expect_response(is_get_reactions, timeout=20000) as ri:
                    pg.goto(BASE + f'/portfolio/{n}/', wait_until='domcontentloaded')
                resp = ri.value
                reqh = {k.lower(): v for k, v in resp.request.headers.items()}
                pg.wait_for_timeout(200)
                counts = pg.eval_on_selector_all('.gb-card .gb-count', 'els => els.map(e => e.textContent)')
                pressed = pg.eval_on_selector_all('.gb-card', 'els => els.map(e => e.getAttribute("aria-pressed"))')
                msgs = pg.eval_on_selector_all('.gb-card .gb-msg', 'els => els.map(e => e.textContent)')
                note = pg.inner_text('.gb-note')
                overflow = pg.evaluate('() => document.documentElement.scrollWidth - document.documentElement.clientWidth')
                check(f'{MODE} {n}호 GET 실시간 반응 200', resp.status == 200, resp.status)
                check(f'{MODE} {n}호 GET apikey·Authorization 헤더', reqh.get('apikey') == SB_KEY and reqh.get('authorization') == 'Bearer ' + SB_KEY, reqh)
                check(f'{MODE} {n}호 3종 카운트 서버 0', counts == ['0', '0', '0'], counts)
                check(f'{MODE} {n}호 3종 미선택·눌러보세요', pressed == ['false'] * 3 and msgs == [OFF_MSG] * 3, (pressed, msgs))
                check(f'{MODE} {n}호 안내 문구 표시', note == NOTE_NEW, note)
                check(f'{MODE} {n}호 360 가로 넘침 0', overflow <= 0, overflow)
                check(f'{MODE} {n}호 콘솔/페이지 에러 0', len(logs['console']) == 0 and len(logs['pageerror']) == 0, logs)
            except Exception as e:  # noqa
                check(f'{MODE} {n}호 초기 로드 검증', False, repr(e))
            ctx.close()

        # ---------- 5) /portfolio/6/ A·B 교차 브라우저 실측 ----------
        ctxA = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
        pgA = ctxA.new_page()
        logsA = attach_logs(pgA)
        rpc_bodies = []
        rpc_resps = []

        def on_req(r):
            if is_rpc_req(r):
                try:
                    rpc_bodies.append(json.loads(r.post_data or '{}'))
                except Exception:
                    rpc_bodies.append(r.post_data)

        pgA.on('request', on_req)
        with pgA.expect_response(is_get_reactions, timeout=20000):
            pgA.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
        pgA.wait_for_timeout(250)

        s0 = card_state(pgA, 'like')
        check(f'{MODE} A 시작: 좋아요 0 · 미선택', s0['count'] == '0' and s0['pressed'] == 'false' and s0['msg'] == OFF_MSG and not s0['own'], s0)

        # A: 좋아요 클릭 → 즉시 0→1 낙관적 → RPC 확정 1
        with pgA.expect_response(is_rpc, timeout=20000) as rinfo1:
            opt1 = click_now(pgA, 'like')
        r1 = rinfo1.value
        try:
            rpc_resps.append(r1.text())
        except Exception:
            rpc_resps.append(None)
        check(f'{MODE} A 클릭 즉시 낙관적 0→1·선택·감사 문구', opt1['count'] == '1' and opt1['pressed'] == 'true' and opt1['msg'] == THANKS['like'], opt1)
        pgA.wait_for_timeout(300)
        s1 = card_state(pgA, 'like')
        check(f'{MODE} A RPC 응답 200', r1.status == 200, r1.status)
        check(f'{MODE} A RPC 응답 본문 1', str(rpc_resps[-1]).strip() == '1', rpc_resps[-1])
        check(f'{MODE} A RPC 요청 본문', rpc_bodies[-1] == {'p_post_id': '6', 'p_kind': 'like', 'p_delta': 1}, rpc_bodies[-1])
        check(f'{MODE} A 확정: 1 · 선택 · 감사 문구 · 아이콘 on · localStorage 1', s1['count'] == '1' and s1['pressed'] == 'true' and s1['msg'] == THANKS['like'] and s1['icon'] == 'like-on.png' and s1['own'], s1)
        db1 = {r['kind']: r['count'] for r in sb_get_post(6)}
        check(f'{MODE} DB GET: post 6 like == 1', db1.get('like') == 1, db1)

        # A 새로고침 후 유지
        with pgA.expect_response(is_get_reactions, timeout=20000):
            pgA.reload(wait_until='domcontentloaded')
        pgA.wait_for_timeout(300)
        s1r = card_state(pgA, 'like')
        check(f'{MODE} A 새로고침: 1 · 선택 유지', s1r['count'] == '1' and s1r['pressed'] == 'true' and s1r['own'], s1r)

        # 스크린샷 (라이브: downloads/supabase-live-reaction-360.png)
        try:
            pgA.eval_on_selector('.gb-bar', 'el => el.scrollIntoView({block: "center"})')
            pgA.wait_for_timeout(350)
            if MODE == 'live':
                pgA.screenshot(path=SHOT_LIVE)
            else:
                pgA.screenshot(path=os.path.join(OUT_LOCAL, 'local-supabase-reaction-360.png'))
        except Exception as e:  # noqa
            check(f'{MODE} 스크린샷 저장', False, repr(e))

        # B: 완전히 새 컨텍스트(빈 localStorage) → 서버 합산 1 이 보여야 함
        ctxB = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
        pgB = ctxB.new_page()
        logsB = attach_logs(pgB)
        with pgB.expect_response(is_get_reactions, timeout=20000) as rb:
            pgB.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
        pgB.wait_for_timeout(300)
        sB = card_state(pgB, 'like')
        check(f'{MODE} B GET 응답 200', rb.value.status == 200, rb.value.status)
        check(f'{MODE} B(빈 localStorage) 접속 → 서버 합산 1 표시', sB['count'] == '1', sB)
        check(f'{MODE} B 는 미선택(누르지 않음) · 감사 문구 아님', sB['pressed'] == 'false' and sB['msg'] == OFF_MSG and not sB['own'], sB)
        check(f'{MODE} B 콘솔/페이지 에러 0', len(logsB['console']) == 0 and len(logsB['pageerror']) == 0, logsB)

        # A: 좋아요 다시 클릭(취소) → 즉시 1→0 → RPC 0
        with pgA.expect_response(is_rpc, timeout=20000) as rinfo2:
            opt2 = click_now(pgA, 'like')
        r2 = rinfo2.value
        r2body = r2.text().strip()
        check(f'{MODE} A 취소 클릭 즉시 낙관적 1→0·미선택·눌러보세요', opt2['count'] == '0' and opt2['pressed'] == 'false' and opt2['msg'] == OFF_MSG, opt2)
        pgA.wait_for_timeout(300)
        s2 = card_state(pgA, 'like')
        check(f'{MODE} A RPC 취소 응답 200 · 본문 0', r2.status == 200 and r2body == '0', (r2.status, r2body))
        check(f'{MODE} A 취소 요청 본문 delta -1', rpc_bodies[-1] == {'p_post_id': '6', 'p_kind': 'like', 'p_delta': -1}, rpc_bodies[-1])
        check(f'{MODE} A 취소 확정: 0 · 미선택 · 아이콘 off · localStorage 해제', s2['count'] == '0' and s2['pressed'] == 'false' and s2['msg'] == OFF_MSG and s2['icon'] == 'like-off.png' and not s2['own'], s2)

        # B 새로고침 → 0
        with pgB.expect_response(is_get_reactions, timeout=20000):
            pgB.reload(wait_until='domcontentloaded')
        pgB.wait_for_timeout(300)
        sB2 = card_state(pgB, 'like')
        check(f'{MODE} B 새로고침 → 0 으로 복귀', sB2['count'] == '0', sB2)

        # DB 원복 확인
        db2 = {r['kind']: r['count'] for r in sb_get_post(6)}
        check(f'{MODE} DB GET: post 6 like == 0 (원복)', db2.get('like') == 0, db2)

        # ---------- 6) 나머지 2종(empathy·followup) 0→1→0 왕복 ----------
        for kind in ['empathy', 'followup']:
            try:
                with pgA.expect_response(is_rpc, timeout=20000) as ri_on:
                    opt_on = click_now(pgA, kind)
                body_on = ri_on.value.text().strip()
                pgA.wait_for_timeout(250)
                s_on = card_state(pgA, kind)
                check(f'{MODE} {kind} 0→1 확정', opt_on['count'] == '1' and body_on == '1' and s_on['count'] == '1' and s_on['pressed'] == 'true' and s_on['msg'] == THANKS[kind] and s_on['own'], (opt_on, body_on, s_on))
                with pgA.expect_response(is_rpc, timeout=20000) as ri_off:
                    opt_off = click_now(pgA, kind)
                body_off = ri_off.value.text().strip()
                pgA.wait_for_timeout(250)
                s_off = card_state(pgA, kind)
                check(f'{MODE} {kind} 1→0 원복', opt_off['count'] == '0' and body_off == '0' and s_off['count'] == '0' and s_off['pressed'] == 'false' and not s_off['own'], (opt_off, body_off, s_off))
            except Exception as e:  # noqa
                check(f'{MODE} {kind} 왕복 검증', False, repr(e))

        check(f'{MODE} A 콘솔/페이지 에러 0', len(logsA['console']) == 0 and len(logsA['pageerror']) == 0, logsA)

        # ---------- 7) local 전용: 실패 원복·폴백·연타·효과음·reduced-motion ----------
        if MODE == 'local':
            # T1) RPC 실패(200 + 잘못된 JSON) → 숫자·선택 원복 + 안내 문구 잠깐 표시 → 되돌림
            ctxC = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            ctxC.route('**/rest/v1/rpc/narutr_reaction_toggle', lambda route: route.fulfill(status=200, content_type='application/json', body='oops'))
            pgC = ctxC.new_page()
            logsC = attach_logs(pgC)
            with pgC.expect_response(is_get_reactions, timeout=20000):
                pgC.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pgC.wait_for_timeout(250)
            optC = click_now(pgC, 'like')
            check('local T1 실패 직전 낙관적 1', optC['count'] == '1' and optC['pressed'] == 'true', optC)
            pgC.wait_for_timeout(450)
            sC = card_state(pgC, 'like')
            noteC = pgC.inner_text('.gb-note')
            check('local T1 RPC 실패 → 숫자·선택 원복(0·미선택)', sC['count'] == '0' and sC['pressed'] == 'false' and sC['msg'] == OFF_MSG and sC['icon'] == 'like-off.png' and not sC['own'], sC)
            check('local T1 실패 안내 문구 조용히 표시', noteC == NOTE_ERR, noteC)
            pgC.wait_for_timeout(3500)
            noteC2 = pgC.inner_text('.gb-note')
            check('local T1 안내 문구 원래 문구로 복귀', noteC2 == NOTE_NEW, noteC2)
            check('local T1 콘솔/페이지 에러 0', len(logsC['console']) == 0 and len(logsC['pageerror']) == 0, logsC)
            ctxC.close()

            # T1b) RPC HTTP 500 → 원복 (브라우저가 남기는 리소스 로드 에러 로그만 제외)
            ctxC2 = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            ctxC2.route('**/rest/v1/rpc/narutr_reaction_toggle', lambda route: route.fulfill(status=500, content_type='application/json', body='{"message":"err"}'))
            pgC2 = ctxC2.new_page()
            logsC2 = attach_logs(pgC2)
            with pgC2.expect_response(is_get_reactions, timeout=20000):
                pgC2.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pgC2.wait_for_timeout(250)
            click_now(pgC2, 'empathy')
            pgC2.wait_for_timeout(450)
            sC2 = card_state(pgC2, 'empathy')
            js_errs = [t for t in logsC2['console'] if 'Failed to load resource' not in t]
            check('local T1b HTTP 500 → 원복', sC2['count'] == '0' and sC2['pressed'] == 'false' and not sC2['own'], sC2)
            check('local T1b 페이지 에러 0 · 자체 콘솔 에러 0', len(logsC2['pageerror']) == 0 and len(js_errs) == 0, logsC2)
            ctxC2.close()

            # T2) 초기 GET 실패(잘못된 JSON) → localStorage 값으로 조용히 폴백
            ctxD = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            ctxD.add_init_script("try { localStorage.setItem('narutr:reaction:v2:6:like', '1'); } catch (e) {}")
            ctxD.route('**/rest/v1/narutr_reactions**', lambda route: route.fulfill(status=200, content_type='application/json', body='oops') if route.request.method == 'GET' else route.continue_())
            pgD = ctxD.new_page()
            logsD = attach_logs(pgD)
            pgD.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pgD.wait_for_timeout(700)
            sD = card_state(pgD, 'like')
            countsD = pgD.eval_on_selector_all('.gb-card .gb-count', 'els => els.map(e => e.textContent)')
            noteD = pgD.inner_text('.gb-note')
            check('local T2 GET 실패 → localStorage 폴백(좋아요 1·선택 유지, 나머지 0)', sD['count'] == '1' and sD['pressed'] == 'true' and countsD == ['1', '0', '0'], (sD, countsD))
            check('local T2 폴백 시 안내 문구는 기본 유지', noteD == NOTE_NEW, noteD)
            check('local T2 콘솔/페이지 에러 0', len(logsD['console']) == 0 and len(logsD['pageerror']) == 0, logsD)
            ctxD.close()

            # T3) 연타 방지: 같은 버튼 3연타 → RPC 1회만, 0→1 (2가 아님)
            ctxE = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            pgE = ctxE.new_page()
            logsE = attach_logs(pgE)
            reqsE = []
            pgE.on('request', lambda r: reqsE.append(r) if is_rpc_req(r) else None)
            with pgE.expect_response(is_get_reactions, timeout=20000):
                pgE.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pgE.wait_for_timeout(250)
            try:
                with pgE.expect_response(is_rpc, timeout=20000):
                    pgE.evaluate("""() => { const c = document.querySelector('.gb-card[data-kind="followup"]'); c.click(); c.click(); c.click(); }""")
                pgE.wait_for_timeout(500)
                sE = card_state(pgE, 'followup')
                check('local T3 3연타 → RPC 요청 1회만', len(reqsE) == 1, len(reqsE))
                check('local T3 3연타 결과 1 (연타로 2·3 되지 않음)', sE['count'] == '1' and sE['pressed'] == 'true', sE)
                # 정리: 한 번 더 눌러 0 복귀
                with pgE.expect_response(is_rpc, timeout=20000):
                    click_now(pgE, 'followup')
                pgE.wait_for_timeout(350)
                sE2 = card_state(pgE, 'followup')
                check('local T3 정리 취소 1→0', sE2['count'] == '0' and sE2['pressed'] == 'false', sE2)
            except Exception as e:  # noqa
                check('local T3 연타 방지', False, repr(e))
            check('local T3 콘솔/페이지 에러 0', len(logsE['console']) == 0 and len(logsE['pageerror']) == 0, logsE)
            ctxE.close()

            # T4) 효과음: 토글 저장·재생(선택 시만)·취소 무음·새로고침 유지
            ctxF = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
            ctxF.add_init_script("""(() => {
              window.__played = [];
              const Orig = window.Audio;
              window.Audio = function (src) { window.__played.push(String(src)); const a = new Orig(src); a.play = () => Promise.resolve(); a.pause = () => {}; return a; };
            })();""")
            pgF = ctxF.new_page()
            logsF = attach_logs(pgF)
            with pgF.expect_response(is_get_reactions, timeout=20000):
                pgF.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pgF.wait_for_timeout(250)
            check('local T4 효과음 토글 기본 OFF', pgF.is_checked('.gb-sound-input') is False)
            pgF.click('.gb-sound')
            pgF.wait_for_timeout(150)
            check('local T4 효과음 켜기 → 저장 키 1', pgF.evaluate("localStorage.getItem('narutr:reaction:v2:sound')") == '1')
            with pgF.expect_response(is_rpc, timeout=20000):
                click_now(pgF, 'followup')
            pgF.wait_for_timeout(350)
            played1 = pgF.evaluate('window.__played.slice()')
            check('local T4 선택 시 followup-ppyorong.wav 1회 재생', len(played1) == 1 and played1[-1].endswith('followup-ppyorong.wav'), played1)
            with pgF.expect_response(is_rpc, timeout=20000):
                click_now(pgF, 'followup')
            pgF.wait_for_timeout(350)
            played2 = pgF.evaluate('window.__played.slice()')
            sF2 = card_state(pgF, 'followup')
            check('local T4 취소 시 무음(새 재생 0)', len(played2) == len(played1) and sF2['count'] == '0', (played2, sF2))
            with pgF.expect_response(is_get_reactions, timeout=20000):
                pgF.reload(wait_until='domcontentloaded')
            pgF.wait_for_timeout(250)
            check('local T4 새로고침 후 효과음 토글 ON 유지', pgF.is_checked('.gb-sound-input') is True)
            check('local T4 콘솔/페이지 에러 0', len(logsF['console']) == 0 and len(logsF['pageerror']) == 0, logsF)
            ctxF.close()

            # T5) reduced-motion → 모션 0
            ctxG = new_ctx(b, viewport={'width': 360, 'height': 800}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR', reduced_motion='reduce')
            pgG = ctxG.new_page()
            with pgG.expect_response(is_get_reactions, timeout=20000):
                pgG.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pgG.wait_for_timeout(250)
            try:
                with pgG.expect_response(is_rpc, timeout=20000):
                    anims = pgG.evaluate("""() => {
                      const c = document.querySelector('.gb-card[data-kind="like"]');
                      c.click();
                      const icon = c.querySelector('.gb-icon');
                      return { icon: icon.getAnimations().length, animating: c.classList.contains('gb-animating') };
                    }""")
                pgG.wait_for_timeout(350)
                check('local T5 reduced-motion: 모션 0', anims['icon'] == 0 and not anims['animating'], anims)
                with pgG.expect_response(is_rpc, timeout=20000):
                    click_now(pgG, 'like')
                pgG.wait_for_timeout(300)
                check('local T5 정리 취소 0', card_state(pgG, 'like')['count'] == '0')
            except Exception as e:  # noqa
                check('local T5 reduced-motion', False, repr(e))
            ctxG.close()

        ctxA.close()
        ctxB.close()
        b.close()

    # ---------- 8) 최종 DB 정리 상태 ----------
    rows_end = sb_get_all()
    positive = [r for r in rows_end if int(r['count']) != 0]
    if positive:
        rows_end = cleanup_db() or rows_end
        positive = [r for r in rows_end if int(r['count']) != 0]
    check(f'{MODE} 최종 DB: 모든 행 count == 0 (테스트 찌꺼기 0)', len(positive) == 0, rows_end)
    print(f'{MODE} DB rows now: ' + json.dumps(rows_end, ensure_ascii=False), flush=True)
    if MODE == 'live':
        check(f'live 스크린샷 존재 {SHOT_LIVE}', os.path.isfile(SHOT_LIVE) and os.path.getsize(SHOT_LIVE) > 10000)

    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    print(f'\n=== {MODE.upper()} SUMMARY: {passed}/{total} PASS, {total - passed} FAIL ===', flush=True)
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
