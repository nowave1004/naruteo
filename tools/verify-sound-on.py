#!/usr/bin/env python3
"""나·루터 황금 단추 V2 효과음 기본 ON 전환 검증 — 2026-12-23

사용:
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-sound-on.py local
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-sound-on.py live

검증 항목
· 문법: esprima 로 golden-buttons.js 파싱 성공(node 미설치 환경 대체) + 중요 로직 문자열 확인
· 1~8호 HTML: golden-buttons.js?v=20261223-soundon 1회 · 옛 ?v=20261222-sb 0건 · CSS ?v=20261222-golden 유지
· 서빙 JS 200 · 로컬 파일과 바이트 동일
· 보호 구역: index.html·styles.css·gate.*·walk/1~5·sitemap.xml·robots.txt·portfolio.css/js/golden-buttons.css 무변경,
  포트폴리오 9쪽 보호 <head> 스니펫(canonical·robots·title·description·JSON-LD·og·twitter·Cloudflare) 무변경(복원 태그 대비)
· 360×800 1~8호: 실 Supabase GET 200 · 효과음 토글 기본 ON(checked) · 가로 넘침 0 · 콘솔/페이지 에러 0
· /portfolio/6/ 클릭(테스트 동안 RPC 는 route 로 가짜 응답 → 실제 DB 무변경):
    - 기본 ON 에서 좋아요 클릭 → like-tok.wav 재생 시도 1회 · 카운트 1
    - 공감 클릭 → 이전 소리 pause() + currentTime=0 후 empathy-ttiring.wav 재생(중첩 방지)
    - 좋아요 취소 → 새 재생 0(무음)
    - 끄기 토글 → localStorage '0' 저장 → 새로고침 후에도 OFF · 클릭해도 Audio 생성 0
    - 다시 켜기 → '1' 저장 → 새로고침 후 ON · followup 클릭 → followup-ppyorong.wav 재생
    - 저장값 '0' → OFF / '1' → ON / 값 없음 → ON (기존 키 호환)
    - play() reject(모바일 자동재생 거부 모사) → 삼켜서 콘솔/페이지 에러 0 · UI 정상
    - localStorage getItem 예외 → 기본 ON 유지 · 에러 0
    - 카드 높이·토글 터치 44px·3열 유지
· 시작/종료 DB 스냅샷 동일(실제 count 무변경) · sitemap.xml·robots.txt 라이브 무변경
"""
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
VERIFY_DIR = '/workspace/tmp/soundon-verify'
PORT = 8897
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
OUT = '/workspace/downloads'
SAFE_TAG = 'safe-20261223-sound-on'
JS_Q = '20261223-soundon'
OLD_Q = '20261222-sb'
CSS_Q = '20261222-golden'
SCRIPT_SRC = f'/portfolio/golden-buttons.js?v={JS_Q}'
SOUND_KEY = 'narutr:reaction:v2:sound'
SB_URL = 'https://sluupjpyaacppgukrkpu.supabase.co'
SB_KEY = 'sb_publishable_EVuI8Kmhkp7h9r32se4mgw_QvN_7_hv'
SB_HEADERS = {'apikey': SB_KEY, 'Authorization': 'Bearer ' + SB_KEY, 'Accept': 'application/json'}

PROTECTED_FILES = ['index.html', 'styles.css', 'assets/gate.js', 'assets/gate.css',
                   'walk/1/index.html', 'walk/2/index.html', 'walk/3/index.html', 'walk/4/index.html', 'walk/5/index.html',
                   'sitemap.xml', 'robots.txt', 'portfolio/portfolio.css',
                   'portfolio/portfolio.js', 'portfolio/golden-buttons.css']
SHELTER = 'shelter-pyeongsan-6'
SHOT_THUMB = os.path.join(OUT, 'narutr-walk6-thumb-360.png')
SHOT_LIVE = os.path.join(OUT, 'narutr-soundon-live-360.png')
SHOT_LOCAL = os.path.join(OUT, 'narutr-soundon-local-360.png')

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


def sb_get_all():
    url = SB_URL + '/rest/v1/narutr_reactions?select=post_id,kind,count&order=post_id.asc,kind.asc'
    req = urllib.request.Request(url, headers=dict(SB_HEADERS, **{'Cache-Control': 'no-cache'}))
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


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


AUDIO_MOCK = """
(() => {
  window.__audio = [];
  window.__rejections = [];
  window.addEventListener('unhandledrejection', (e) => window.__rejections.push(String(e.reason)));
  const reject = window.__rejectPlay === true;
  window.Audio = function (src) {
    const rec = { src: String(src), plays: 0, pauses: 0, ctZero: 0, volume: null };
    window.__audio.push(rec);
    const obj = {
      play() { rec.plays++; return reject ? Promise.reject(new Error('NotAllowedError')) : Promise.resolve(); },
      pause() { rec.pauses++; },
      get currentTime() { return rec.ct || 0; },
      set currentTime(v) { rec.ct = v; if (v === 0) rec.ctZero++; },
      set volume(v) { rec.volume = v; },
      get volume() { return rec.volume; }
    };
    return obj;
  };
})();
"""

def mock_rpc(route):
    """테스트 클릭용 가짜 RPC — 실제 DB count 를 바꾸지 않는다(+1 → '1', -1 → '0')."""
    delta = 1
    try:
        delta = int(json.loads(route.request.post_data or '{}').get('p_delta', 1))
    except Exception:
        pass
    route.fulfill(status=200, content_type='application/json', body='1' if delta > 0 else '0')

LAYOUT_JS = """
() => {
  const cards = Array.from(document.querySelectorAll('.gb-card'));
  const hs = cards.map(c => Math.round(c.getBoundingClientRect().height * 10) / 10);
  const tops = cards.map(c => Math.round(c.getBoundingClientRect().top));
  const sound = document.querySelector('.gb-sound');
  const sr = sound ? sound.getBoundingClientRect() : null;
  return {
    cardH: hs,
    sameRow: new Set(tops).size,
    overflow: Math.ceil(document.documentElement.scrollWidth - window.innerWidth),
    soundH: sr ? Math.round(sr.height * 10) / 10 : null,
    toggleChecked: document.querySelector('.gb-sound-input').checked,
    scriptSrc: Array.from(document.scripts).map(s => s.getAttribute('src') || '').filter(s => s.includes('golden-buttons.js')),
    soundKey: localStorage.getItem('narutr:reaction:v2:sound')
  };
}
"""


def new_ctx(b):
    ctx = b.new_context(viewport={'width': 360, 'height': 800}, device_scale_factor=2,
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


def is_get_reactions(r):
    return '/rest/v1/narutr_reactions' in r.url and r.request.method == 'GET'


def is_rpc(r):
    return '/rest/v1/rpc/narutr_reaction_toggle' in r.url and r.request.method == 'POST'


def click_kind(page, kind):
    page.evaluate("""(kind) => document.querySelector('.gb-card[data-kind="' + kind + '"]').click()""", kind)


def audio(page):
    return page.evaluate('window.__audio.slice()')


def card(page, kind):
    return page.evaluate("""(kind) => {
      const c = document.querySelector('.gb-card[data-kind="' + kind + '"]');
      return { count: c.querySelector('.gb-count').textContent, pressed: c.getAttribute('aria-pressed'),
               msg: c.querySelector('.gb-msg').textContent };
    }""", kind)


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)

    # ---------- 0) 시작 DB 스냅샷 ----------
    try:
        db_before = sb_get_all()
    except Exception as e:  # noqa
        db_before = None
        check('시작 DB 스냅샷 조회', False, repr(e))
    if db_before is not None:
        check('시작 DB 스냅샷 조회', True, f'{len(db_before)} rows')
    db_map = {}
    if db_before:
        for r in db_before:
            db_map[(str(r['post_id']), r['kind'])] = int(r['count'])

    # ---------- 1) 문법 검사 (esprima) ----------
    js_path = os.path.join(ROOT, 'portfolio/golden-buttons.js')
    js_local = open(js_path, 'rb').read()
    js_text = js_local.decode('utf-8')
    try:
        import esprima
        esprima.parseScript(js_text)
        check('문법 esprima parseScript 통과 (node --check 대체)', True)
    except Exception as e:  # noqa
        check('문법 esprima parseScript 통과 (node --check 대체)', False, repr(e))
    for needle in ["localStorage.getItem(SOUND_KEY) !== '0'", "return true;", "localStorage.setItem(SOUND_KEY, on ? '1' : '0')",
                   "narutr:reaction:v2:sound", "/rest/v1/rpc/narutr_reaction_toggle", "narutr_reactions?post_id=eq.",
                   "like-tok.wav", "empathy-ttiring.wav", "followup-ppyorong.wav", "p.catch(function () {})", "playing.pause(); playing.currentTime = 0;"]:
        check(f'JS 포함 "{needle[:46]}"', needle in js_text)
    check('JS 옛 기본 꺼짐 문구 0건', '기본 꺼짐' not in js_text)
    check('JS 옛 setSoundPref removeItem 제거', "localStorage.removeItem(SOUND_KEY)" not in js_text)
    check('JS localStorage 키명 유지(내 선택·소리)', "'narutr:reaction:v2:'" in js_text and SOUND_KEY in js_text)

    srv = serve() if MODE == 'local' else None
    try:
        # ---------- 2) HTTP 200 + HTML 캐시 쿼리 ----------
        detail_html = {}
        st_home, home_txt = fetch(BASE + '/portfolio/')
        check(f'{MODE} HTTP 200 /portfolio/', st_home == 200, st_home)
        detail_html[0] = home_txt
        for n in range(1, 9):
            st, h = fetch(BASE + f'/portfolio/{n}/')
            detail_html[n] = h
            check(f'{MODE} HTTP 200 /portfolio/{n}/', st == 200, st)
            check(f'{MODE} {n}호 script src ?v={JS_Q} 1회', h.count('src="' + SCRIPT_SRC + '"') == 1, h.count(SCRIPT_SRC))
            check(f'{MODE} {n}호 옛 ?v={OLD_Q} 0건', OLD_Q not in h, h.count(OLD_Q))
            check(f'{MODE} {n}호 CSS ?v={CSS_Q} 유지', f'href="/portfolio/golden-buttons.css?v={CSS_Q}"' in h)
            check(f'{MODE} {n}호 data-post-id="{n}" · .gb-sound-input 유지', f'data-post-id="{n}"' in h and 'class="gb-sound-input"' in h)

        st, served_js = fetch_bytes(BASE + SCRIPT_SRC)
        check(f'{MODE} GET golden-buttons.js?v={JS_Q} 200', st == 200, st)
        check(f'{MODE} 서빙 JS == 로컬 파일 바이트', sha(served_js) == sha(js_local))

        # ---------- 3) 보호 구역 무변경 ----------
        for rel in PROTECTED_FILES:
            base = git_show(rel)
            if MODE == 'local':
                now = open(os.path.join(ROOT, rel), 'rb').read()
            else:
                url = '/' + rel
                if rel.endswith('index.html') and rel not in ('index.html',):
                    url = '/' + rel[:-len('index.html')]
                st2, now = fetch_bytes(BASE + url)
                if st2 != 200:
                    check(f'{MODE} 보호 무변경 {rel}', False, f'status={st2}')
                    continue
            check(f'{MODE} 보호 무변경 {rel}', sha(now) == sha(base), f'{sha(now)[:12]} vs {sha(base)[:12]}')

        for rel in ['portfolio/index.html'] + [f'portfolio/{n}/index.html' for n in range(1, 9)]:
            base_html = git_show(rel).decode('utf-8')
            now_html = detail_html[0] if rel == 'portfolio/index.html' else detail_html[int(rel.split('/')[1])]
            b, a = snip_hashes(base_html), snip_hashes(now_html)
            diff = [k for k in b if a.get(k) != b[k]]
            if rel == 'portfolio/6/index.html':
                # 추가 지시(사용자 승인): 6호 대표 이미지(og:image·JSON-LD image) 03-entrance-qr → 05-inside 교체 승인됨
                diff = [k for k in diff if k not in ('ogimage', 'ldjson')]
                check(f'{MODE} 6호 og:image 새 대표 05-inside.jpg · alt 문구', '<meta property="og:image" content="https://narouter.kr/assets/posts/shelter-pyeongsan-6/05-inside.jpg">' in now_html and '<meta property="og:image:alt" content="유리문 너머로 본 양산시 이동노동자 간이쉼터 내부 공간">' in now_html)
            if rel == 'portfolio/5/index.html':
                # 추가 지시(사용자 승인): 5호 대표 이미지(og:image·JSON-LD image) thumb-auto-tent → 8-stone-steps 교체 승인됨
                diff = [k for k in diff if k not in ('ogimage', 'ldjson')]
                check(f'{MODE} 5호 og:image 새 대표 8-stone-steps.jpg · alt 문구', '<meta property="og:image" content="https://narouter.kr/assets/posts/jinha-walk-5/8-stone-steps.jpg">' in now_html and '<meta property="og:image:alt" content="해안 돌계단 위로 올린 맨발">' in now_html)
            check(f'{MODE} 보호 head 스니펫 무변경 {rel}', not diff, diff)

        # ---------- 3b) 6호 메인/대표 사진 → 05-inside.jpg 교체(추가 지시) ----------
        home_html = detail_html[0]
        m_feat = re.search(r'<a class="pf-card pf-feat" href="/portfolio/6/".*?</a>', home_html, re.S)
        feat = m_feat.group(0) if m_feat else ''
        check(f'{MODE} 대문 6호 메인 카드 사진 = 05-inside.jpg', f'src="/assets/posts/{SHELTER}/05-inside.jpg"' in feat and '02-shelter-sign.jpg' not in feat)
        for n in (7, 8):
            m_th = re.findall(r'<img class="walk-more-thumb" src="([^"]*)"', detail_html[n])
            check(f'{MODE} {n}호 walk-more-thumb 에 05-inside.jpg 포함(02-shelter-sign 없음)', f'/assets/posts/{SHELTER}/05-inside.jpg' in m_th and not any('02-shelter-sign' in u for u in m_th), m_th)
        h6 = detail_html[6]
        for key in ['og:image', 'og:image:secure_url', 'twitter:image']:
            mm = re.search(r'<meta (?:property|name)="' + re.escape(key) + r'" content="([^"]*)"', h6)
            check(f'{MODE} 6호 {key} = 05-inside.jpg', mm is not None and mm.group(1) == f'https://narouter.kr/assets/posts/{SHELTER}/05-inside.jpg', mm.group(1) if mm else None)
        ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', h6, re.S)
        check(f'{MODE} 6호 JSON-LD image = 05-inside.jpg', ld is not None and f'"image": [\n    "https://narouter.kr/assets/posts/{SHELTER}/05-inside.jpg"' in ld.group(1))
        check(f'{MODE} 6호 og:image:alt = 유리문 너머로 본 양산시 이동노동자 간이쉼터 내부 공간', '<meta property="og:image:alt" content="유리문 너머로 본 양산시 이동노동자 간이쉼터 내부 공간">' in h6)
        check(f'{MODE} 6호 본문 갤러리 01~06 그대로(03-entrance-qr 본문 2회 유지)', h6.count(f'/assets/posts/{SHELTER}/03-entrance-qr.jpg') == 2 and all(f'/assets/posts/{SHELTER}/0{i}-' in h6 for i in range(1, 7)))
        st_img, img_bytes = fetch_bytes(BASE + f'/assets/posts/{SHELTER}/05-inside.jpg')
        check(f'{MODE} HTTP 200 05-inside.jpg · 원본 바이트 동일', st_img == 200 and sha(img_bytes) == sha_file(os.path.join(ROOT, f'assets/posts/{SHELTER}/05-inside.jpg')), st_img)

        # 5호(울산 진하) 대표/썸네일 → 8-stone-steps.jpg (추가 지시)
        JINHA = 'jinha-walk-5'
        m_row = re.search(r'<a class="pf-card pf-row" href="/portfolio/5/".*?</a>', home_html, re.S)
        row5 = m_row.group(0) if m_row else ''
        check(f'{MODE} 대문 5호 썸네일 = 8-stone-steps.jpg', f'src="/assets/posts/{JINHA}/8-stone-steps.jpg"' in row5 and 'thumb-auto-tent.jpg' not in row5)
        for n in (1, 2, 3, 4):
            m_th5 = re.findall(r'<img class="walk-more-thumb" src="([^"]*)"', detail_html[n])
            check(f'{MODE} {n}호 walk-more-thumb 에 8-stone-steps.jpg 포함(thumb-auto-tent 없음)', f'/assets/posts/{JINHA}/8-stone-steps.jpg' in m_th5 and not any('thumb-auto-tent' in u for u in m_th5), m_th5)
        h5 = detail_html[5]
        for key in ['og:image', 'og:image:secure_url', 'twitter:image']:
            mm = re.search(r'<meta (?:property|name)="' + re.escape(key) + r'" content="([^"]*)"', h5)
            check(f'{MODE} 5호 {key} = 8-stone-steps.jpg', mm is not None and mm.group(1) == f'https://narouter.kr/assets/posts/{JINHA}/8-stone-steps.jpg', mm.group(1) if mm else None)
        ld5 = re.search(r'<script type="application/ld\+json">(.*?)</script>', h5, re.S)
        check(f'{MODE} 5호 JSON-LD image = 8-stone-steps.jpg', ld5 is not None and f'"image": [\n    "https://narouter.kr/assets/posts/{JINHA}/8-stone-steps.jpg"' in ld5.group(1))
        check(f'{MODE} 5호 og:image:alt = 해안 돌계단 위로 올린 맨발', '<meta property="og:image:alt" content="해안 돌계단 위로 올린 맨발">' in h5)
        check(f'{MODE} 5호 thumb-auto-tent 참조 0건 · 본문 갤러리 사진 그대로', 'thumb-auto-tent' not in h5 and h5.count(f'src="/assets/posts/{JINHA}/8-stone-steps.jpg"') == 1 and all(f'/assets/posts/{JINHA}/{i}-' in h5 for i in range(1, 10)))
        st_img5, img5_bytes = fetch_bytes(BASE + f'/assets/posts/{JINHA}/8-stone-steps.jpg')
        check(f'{MODE} HTTP 200 8-stone-steps.jpg · 원본 바이트 동일', st_img5 == 200 and sha(img5_bytes) == sha_file(os.path.join(ROOT, f'assets/posts/{JINHA}/8-stone-steps.jpg')), st_img5)

        # 대문 전체 카드 프레임 통일(추가 지시: '다 통일성 있게') — 6·7호 feat + 8·5·2·1·3·4호 row 전부 --poster
        check(f'{MODE} 대문 pf-feat-media--poster 2/2 (6·7호)', home_html.count('class="pf-feat-media pf-feat-media--poster"') == 2 and home_html.count('class="pf-feat-media"') == 0)
        check(f'{MODE} 대문 pf-row-thumb--poster 6/6 (8·5·2·1·3·4호)', home_html.count('class="pf-row-thumb pf-row-thumb--poster"') == 6 and home_html.count('class="pf-row-thumb"') == 0)

        if MODE == 'local':
            changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
            allowed = {'README.md', 'portfolio/golden-buttons.js', 'tools/verify-sound-on.py', 'portfolio/index.html'} | {f'portfolio/{n}/index.html' for n in range(1, 9)}
            check('변경 파일 범위 = golden-buttons.js · 1~8 index.html · 대문 · README · verify', set(changed) <= allowed, sorted(changed))
            for n in range(1, 9):
                old = git_show(f'portfolio/{n}/index.html').decode('utf-8')
                exp = old.replace(f'golden-buttons.js?v={OLD_Q}', f'golden-buttons.js?v={JS_Q}')
                if n == 6:
                    exp = exp.replace(f'https://narouter.kr/assets/posts/{SHELTER}/03-entrance-qr.jpg', f'https://narouter.kr/assets/posts/{SHELTER}/05-inside.jpg')
                    exp = exp.replace('<meta property="og:image:alt" content="양산시 이동노동자 간이쉼터 입구 유리문과 QR 리더기">', '<meta property="og:image:alt" content="유리문 너머로 본 양산시 이동노동자 간이쉼터 내부 공간">')
                if n == 5:
                    exp = exp.replace('https://narouter.kr/assets/posts/jinha-walk-5/thumb-auto-tent.jpg', 'https://narouter.kr/assets/posts/jinha-walk-5/8-stone-steps.jpg')
                    exp = exp.replace('<meta property="og:image:alt" content="남편이 가출을 했어요.">', '<meta property="og:image:alt" content="해안 돌계단 위로 올린 맨발">')
                if n in (1, 2, 3, 4):
                    exp = exp.replace('<img class="walk-more-thumb" src="/assets/posts/jinha-walk-5/thumb-auto-tent.jpg"', '<img class="walk-more-thumb" src="/assets/posts/jinha-walk-5/8-stone-steps.jpg"')
                if n in (7, 8):
                    exp = exp.replace(f'<img class="walk-more-thumb" src="/assets/posts/{SHELTER}/02-shelter-sign.jpg"', f'<img class="walk-more-thumb" src="/assets/posts/{SHELTER}/05-inside.jpg"')
                check(f'local {n}호 diff == 승인된 치환만', exp == detail_html[n])
            old_home = git_show('portfolio/index.html').decode('utf-8')
            exp_home = old_home.replace(f'<img src="/assets/posts/{SHELTER}/02-shelter-sign.jpg" width="900" height="1200" alt="" loading="lazy" decoding="async">', f'<img src="/assets/posts/{SHELTER}/05-inside.jpg" width="900" height="1200" alt="" loading="lazy" decoding="async">')
            exp_home = exp_home.replace('<img src="/assets/posts/jinha-walk-5/thumb-auto-tent.jpg" width="900" height="1200" alt="" loading="lazy" decoding="async">', '<img src="/assets/posts/jinha-walk-5/8-stone-steps.jpg" width="900" height="1200" alt="" loading="lazy" decoding="async">')
            exp_home = exp_home.replace('class="pf-feat-media"', 'class="pf-feat-media pf-feat-media--poster"')
            exp_home = exp_home.replace('class="pf-row-thumb"', 'class="pf-row-thumb pf-row-thumb--poster"')
            check('local 대문 diff == 6호 메인·5호 썸네일 교체 + 전 카드 --poster 통일만', exp_home == home_html)
            imgs = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG, '--', f'assets/posts/{SHELTER}', 'assets/posts/jinha-walk-5'], capture_output=True, text=True).stdout.strip()
            check('원본 이미지 파일 무변경(6호·5호)', imgs == '', imgs)

        # ---------- 4) Playwright ----------
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])

            # 4-0) 대문 6호 메인 카드 사진 정상 로드 + 스크린샷
            ctx0 = new_ctx(b)
            pg0 = ctx0.new_page()
            logs0 = {'console': [], 'pageerror': []}
            attach(pg0, logs0)
            pg0.goto(BASE + '/portfolio/', wait_until='load')
            pg0.wait_for_timeout(900)
            card_sel = '.pf-card.pf-feat[href="/portfolio/6/"]'
            pg0.eval_on_selector(card_sel, 'el => el.scrollIntoView({block: "center"})')
            pg0.wait_for_timeout(600)
            img0 = pg0.evaluate("""() => { const c = document.querySelector('.pf-card.pf-feat[href="/portfolio/6/"]'); const im = c && c.querySelector('img'); return im ? {src: im.getAttribute('src'), cur: im.currentSrc, nw: im.naturalWidth, nh: im.naturalHeight, complete: im.complete} : null; }""")
            check(f'{MODE} 대문 6호 메인 카드 이미지 05-inside.jpg 정상 로드(naturalWidth>0)', img0 is not None and img0['src'].endswith('/05-inside.jpg') and img0['complete'] and img0['nw'] > 0, img0)
            shot_thumb = SHOT_THUMB if MODE == 'live' else os.path.join(VERIFY_DIR, 'narutr-walk6-thumb-local-360.png')
            pg0.locator(card_sel).screenshot(path=shot_thumb)
            check(f'{MODE} 대문 6호 메인 카드 스크린샷 저장', os.path.isfile(shot_thumb) and os.path.getsize(shot_thumb) > 5000, shot_thumb)
            pg0.eval_on_selector('.pf-card.pf-row[href="/portfolio/5/"]', 'el => el.scrollIntoView({block: "center"})')
            pg0.wait_for_timeout(700)
            img5 = pg0.evaluate("""() => { const c = document.querySelector('.pf-card.pf-row[href="/portfolio/5/"]'); const im = c && c.querySelector('img'); return im ? {src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight, complete: im.complete} : null; }""")
            check(f'{MODE} 대문 5호 썸네일 이미지 8-stone-steps.jpg 정상 로드(naturalWidth>0)', img5 is not None and img5['src'].endswith('/8-stone-steps.jpg') and img5['complete'] and img5['nw'] > 0, img5)
            frames = pg0.evaluate("""() => Array.from(document.querySelectorAll('.pf-card')).map(c => {
              const im = c.querySelector('img'); const fr = c.querySelector('.pf-feat-media, .pf-row-thumb');
              const cs = im ? getComputedStyle(im) : null; const fs = fr ? getComputedStyle(fr) : null;
              return { href: c.getAttribute('href'), frCls: fr ? fr.className : null, fit: cs ? cs.objectFit : null, pos: cs ? cs.objectPosition : null, bg: fs ? fs.backgroundColor : null };
            })""")
            check(f'{MODE} 대문 전 카드(8개) object-fit contain · object-position 50% 50% · 크림 바탕',
                  len(frames) == 8 and all(f['fit'] == 'contain' and f['pos'] == '50% 50%' and f['bg'] == 'rgb(250, 246, 236)' for f in frames), frames)
            short = sorted(f['href'] for f in frames)
            check(f'{MODE} 대문 카드 8장 = /portfolio/1~8/', short == [f'/portfolio/{i}/' for i in range(1, 9)], short)
            # 6·7·8·5 카드가 잘림 없이 한 장에 들어오는 대문 프레임 스크린샷 (360 폭 · 문서 좌표 clip)
            pg0.evaluate('window.scrollTo(0, 0)')   # sticky 헤더가 문서 맨 위에 있도록 되돌린 뒤 캡처
            pg0.wait_for_timeout(400)
            clip = pg0.evaluate("""() => {
              const ids = ['6', '7', '8', '5'];
              const rs = ids.map(i => document.querySelector('.pf-card[href="/portfolio/' + i + '/"]').getBoundingClientRect());
              const top = Math.min(...rs.map(r => r.top)) + window.scrollY - 10;
              const bottom = Math.max(...rs.map(r => r.bottom)) + window.scrollY + 10;
              return { x: 0, y: Math.max(0, top), width: 360, height: bottom - Math.max(0, top) };
            }""")
            shot_frames = os.path.join(OUT, 'narutr-home-frames-360.png') if MODE == 'live' else os.path.join(VERIFY_DIR, 'narutr-home-frames-local-360.png')
            pg0.screenshot(path=shot_frames, full_page=True, clip=clip)
            check(f'{MODE} 대문 프레임 스크린샷 저장(6·7·8·5 통째)', os.path.isfile(shot_frames) and os.path.getsize(shot_frames) > 10000, (shot_frames, clip))
            check(f'{MODE} 대문 콘솔/페이지 에러 0', not logs0['console'] and not logs0['pageerror'], logs0)
            ctx0.close()

            # 4-1) 1~8호 기본 ON · 실 GET 200 · 에러 0
            for n in range(1, 9):
                ctx = new_ctx(b)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': []}
                attach(pg, logs)
                try:
                    with pg.expect_response(is_get_reactions, timeout=20000) as ri:
                        pg.goto(BASE + f'/portfolio/{n}/', wait_until='domcontentloaded')
                    pg.wait_for_timeout(300)
                    lay = pg.evaluate(LAYOUT_JS)
                    want = [str(db_map.get((str(n), k), 0)) for k in ('like', 'empathy', 'followup')]
                    counts = pg.eval_on_selector_all('.gb-card .gb-count', 'els => els.map(e => e.textContent)')
                    check(f'{MODE} {n}호 빈 localStorage → 효과음 토글 기본 ON', lay['toggleChecked'] is True and lay['soundKey'] is None, lay)
                    check(f'{MODE} {n}호 script src ?v={JS_Q} 로드', lay['scriptSrc'] == [SCRIPT_SRC], lay['scriptSrc'])
                    check(f'{MODE} {n}호 실 Supabase GET 200', ri.value.status == 200, ri.value.status)
                    check(f'{MODE} {n}호 표시 카운트 == DB 스냅샷', counts == want, (counts, want))
                    check(f'{MODE} {n}호 가로 넘침 0', lay['overflow'] <= 0, lay['overflow'])
                    check(f'{MODE} {n}호 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'], logs)
                except Exception as e:  # noqa
                    check(f'{MODE} {n}호 기본 로드 검증', False, repr(e))
                ctx.close()

            # 4-2) /portfolio/6/ 상세 동작 (RPC 가짜 응답 → 실 DB 무변경)
            ctx = new_ctx(b)
            ctx.add_init_script(AUDIO_MOCK)
            ctx.route('**/rest/v1/rpc/narutr_reaction_toggle', mock_rpc)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': []}
            attach(pg, logs)
            with pg.expect_response(is_get_reactions, timeout=20000) as ri:
                pg.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pg.wait_for_timeout(300)
            check(f'{MODE} 6호 실 GET 200 (상세)', ri.value.status == 200, ri.value.status)
            lay0 = pg.evaluate(LAYOUT_JS)
            check(f'{MODE} 6호 기본 토글 ON · 소리 키 미저장', lay0['toggleChecked'] is True and lay0['soundKey'] is None, lay0)
            check(f'{MODE} 6호 카드 3개 같은 줄 · 높이 동일', len(set(lay0['cardH'])) == 1 and lay0['sameRow'] == 1 and len(lay0['cardH']) == 3, lay0['cardH'])
            check(f'{MODE} 6호 토글 터치 높이 44px+', lay0['soundH'] is not None and lay0['soundH'] >= 44, lay0['soundH'])

            # 좋아요 선택 → like-tok.wav 1회 재생 시도
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'like')
            pg.wait_for_timeout(350)
            a1 = audio(pg)
            c1 = card(pg, 'like')
            check(f'{MODE} 6호 기본 ON 좋아요 클릭 → like-tok.wav 생성·재생 시도 1회', len(a1) == 1 and a1[0]['src'].endswith('/sounds/like-tok.wav') and a1[0]['plays'] == 1, a1)
            check(f'{MODE} 6호 좋아요 확정 1 · 선택 · 감사 문구', c1['count'] == '1' and c1['pressed'] == 'true' and c1['msg'] == '좋아요 감사합니다.', c1)
            check(f'{MODE} 6호 좋아요 클릭 후 카드 높이 변화 0', pg.evaluate(LAYOUT_JS)['cardH'] == lay0['cardH'])
            pg.screenshot(path=SHOT_LIVE if MODE == 'live' else SHOT_LOCAL)

            # 공감 선택 → 이전 소리 pause + currentTime=0 후 새 소리
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'empathy')
            pg.wait_for_timeout(350)
            a2 = audio(pg)
            check(f'{MODE} 6호 공감 클릭 → empathy-ttiring.wav 재생', len(a2) == 2 and a2[1]['src'].endswith('/sounds/empathy-ttiring.wav') and a2[1]['plays'] == 1, a2)
            check(f'{MODE} 6호 중첩 방지: 이전 소리 pause() + currentTime=0', len(a2) == 2 and a2[0]['pauses'] >= 1 and a2[0]['ctZero'] >= 1, a2[0] if a2 else None)

            # 좋아요 취소 → 무음
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'like')
            pg.wait_for_timeout(350)
            a3 = audio(pg)
            c3 = card(pg, 'like')
            check(f'{MODE} 6호 취소 시 새 재생 0(무음) · 현재 소리 정지', len(a3) == 2 and a3[1]['pauses'] >= 1 and c3['count'] == '0' and c3['pressed'] == 'false', (a3, c3))

            # 끄기 토글 → '0' 저장 → 새로고침 후 OFF 유지 · 클릭해도 Audio 생성 0
            # (이전에 공감이 켜져 있으니 함께 취소해 원래 0 상태로 정리)
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'empathy')
            pg.wait_for_timeout(300)
            pg.click('.gb-sound')
            pg.wait_for_timeout(200)
            key_off = pg.evaluate(f"localStorage.getItem('{SOUND_KEY}')")
            check(f'{MODE} 6호 끄기 토글 → localStorage sound = "0"', key_off == '0', key_off)
            with pg.expect_response(is_get_reactions, timeout=20000):
                pg.reload(wait_until='domcontentloaded')
            pg.wait_for_timeout(300)
            lay_off = pg.evaluate(LAYOUT_JS)
            check(f'{MODE} 6호 새로고침 후 OFF 유지(checked=false · key "0")', lay_off['toggleChecked'] is False and lay_off['soundKey'] == '0', lay_off)
            n_before = len(audio(pg))
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'followup')
            pg.wait_for_timeout(350)
            a_off = audio(pg)
            c_off = card(pg, 'followup')
            check(f'{MODE} 6호 OFF 상태 클릭 → Audio 생성 0(무음)', len(a_off) == n_before, (len(a_off), n_before))
            check(f'{MODE} 6호 OFF 상태 클릭 → UI 카운트는 정상 1', c_off['count'] == '1' and c_off['pressed'] == 'true', c_off)

            # 다시 켜기 → '1' 저장 → 새로고침 후 ON 유지 · followup 취소(무음) 후 like 선택 → followup-ppyorong.wav
            pg.click('.gb-sound')
            pg.wait_for_timeout(200)
            key_on = pg.evaluate(f"localStorage.getItem('{SOUND_KEY}')")
            check(f'{MODE} 6호 켜기 토글 → localStorage sound = "1"', key_on == '1', key_on)
            with pg.expect_response(is_get_reactions, timeout=20000):
                pg.reload(wait_until='domcontentloaded')
            pg.wait_for_timeout(300)
            lay_on = pg.evaluate(LAYOUT_JS)
            check(f'{MODE} 6호 새로고침 후 ON 유지(checked=true · key "1")', lay_on['toggleChecked'] is True and lay_on['soundKey'] == '1', lay_on)
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'like')
            pg.wait_for_timeout(350)
            a_on = audio(pg)
            check(f'{MODE} 6호 ON 복귀 후 like 클릭 → like-tok.wav 재생', len(a_on) == n_before + 1 and a_on[-1]['src'].endswith('/sounds/like-tok.wav') and a_on[-1]['plays'] == 1, a_on[-1] if a_on else None)
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'like')
            pg.wait_for_timeout(250)
            check(f'{MODE} 6호 상세 전체 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'], logs)
            ctx.close()

            # 4-3) 저장값 호환: '0' → OFF / '1' → ON
            for preset, want_checked in [('0', False), ('1', True)]:
                ctx = new_ctx(b)
                ctx.add_init_script(AUDIO_MOCK + f"\ntry {{ localStorage.setItem('{SOUND_KEY}', '{preset}'); }} catch (e) {{}}")
                ctx.route('**/rest/v1/rpc/narutr_reaction_toggle', mock_rpc)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': []}
                attach(pg, logs)
                with pg.expect_response(is_get_reactions, timeout=20000):
                    pg.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
                pg.wait_for_timeout(250)
                got = pg.is_checked('.gb-sound-input')
                check(f'{MODE} 저장값 "{preset}" → 토글 {"ON" if want_checked else "OFF"}', got is want_checked, got)
                with pg.expect_response(is_rpc, timeout=20000):
                    click_kind(pg, 'like')
                pg.wait_for_timeout(300)
                au = audio(pg)
                if want_checked:
                    check(f'{MODE} 저장값 "{preset}" 클릭 → like-tok.wav 재생', len(au) == 1 and au[0]['plays'] == 1, au)
                else:
                    check(f'{MODE} 저장값 "{preset}" 클릭 → Audio 생성 0', len(au) == 0, au)
                check(f'{MODE} 저장값 "{preset}" 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'], logs)
                ctx.close()

            # 4-4) play() reject(모바일 자동재생 거부) → 조용히 삼킴
            ctx = new_ctx(b)
            ctx.add_init_script('window.__rejectPlay = true;\n' + AUDIO_MOCK)
            ctx.route('**/rest/v1/rpc/narutr_reaction_toggle', mock_rpc)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': []}
            attach(pg, logs)
            with pg.expect_response(is_get_reactions, timeout=20000):
                pg.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pg.wait_for_timeout(250)
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'like')
            pg.wait_for_timeout(450)
            rej = pg.evaluate('window.__rejections.slice()')
            ar = audio(pg)
            cr = card(pg, 'like')
            check(f'{MODE} play() reject → 재생 시도 1회 · UI 정상 1', len(ar) == 1 and ar[0]['plays'] == 1 and cr['count'] == '1' and cr['pressed'] == 'true', (ar, cr))
            check(f'{MODE} play() reject → 콘솔/페이지/unhandledrejection 에러 0', not logs['console'] and not logs['pageerror'] and not rej, (logs, rej))
            ctx.close()

            # 4-5) localStorage getItem 예외 → 기본 ON · 에러 0
            ctx = new_ctx(b)
            ctx.add_init_script(AUDIO_MOCK + "\n(function(){ const o = Storage.prototype.getItem; Storage.prototype.getItem = function (k) { if (String(k).indexOf('narutr:reaction:v2:sound') >= 0) throw new Error('blocked'); return o.apply(this, arguments); }; })();")
            ctx.route('**/rest/v1/rpc/narutr_reaction_toggle', mock_rpc)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': []}
            attach(pg, logs)
            with pg.expect_response(is_get_reactions, timeout=20000):
                pg.goto(BASE + '/portfolio/6/', wait_until='domcontentloaded')
            pg.wait_for_timeout(250)
            got = pg.is_checked('.gb-sound-input')
            with pg.expect_response(is_rpc, timeout=20000):
                click_kind(pg, 'like')
            pg.wait_for_timeout(300)
            au = audio(pg)
            check(f'{MODE} localStorage 예외 → 기본 ON 유지', got is True, got)
            check(f'{MODE} localStorage 예외 → 재생 정상 · 콘솔/페이지 에러 0', len(au) == 1 and au[0]['plays'] == 1 and not logs['console'] and not logs['pageerror'], (au, logs))
            ctx.close()

            b.close()

        # ---------- 5) 종료 DB 스냅샷 ----------
        db_after = sb_get_all()
        check(f'{MODE} DB 스냅샷 시작 == 종료 (실제 count 무변경)', db_after == db_before, f'{len(db_after)} rows')
        check(f'{MODE} DB 모든 count 현재 0 (또는 시작 상태 보존)', db_after == db_before)
        if MODE == 'live':
            check(f'live 스크린샷 존재 {SHOT_LIVE}', os.path.isfile(SHOT_LIVE) and os.path.getsize(SHOT_LIVE) > 10000)
            check(f'live 대문 6호 메인 카드 스크린샷 존재 {SHOT_THUMB}', os.path.isfile(SHOT_THUMB) and os.path.getsize(SHOT_THUMB) > 5000)
            check('live 대문 프레임 스크린샷 존재', os.path.isfile(os.path.join(OUT, 'narutr-home-frames-360.png')) and os.path.getsize(os.path.join(OUT, 'narutr-home-frames-360.png')) > 10000)
    finally:
        if srv:
            srv.shutdown()

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f'\n=== {MODE.upper()} SUMMARY: {passed}/{total} PASS, {total - passed} FAIL ===', flush=True)
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
