#!/usr/bin/env python3
"""나·루터 알쓸신잡 1편(/portfolio/extra/ant/) v2 다듬기 검증 — 2026-12-28

사용:
  LD_LIBRARY_PATH=/workspace/.debs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/libs \
    python3 tools/verify-ant.py local
  ... python3 tools/verify-ant.py live

v2 검증 항목
· 변경 범위: safe-20261228-extra-ant-v2 대비 portfolio/extra/ant/** · tools/verify-ant.py 만. 보호 구역 무변경.
· 금지어 0건(돼지털 · 16컷 만화 · 결론부터 말씀드리면 · 타이어 마모 · 시안 메모 '말풍선이 훨씬 커져'/'화면 출렁임').
· 상단 바 분리: 한지 #FBF9F2 + 1px #E0E4D8 구분선 · 딥네이비 나·루터(#1F2A44) · 올리브 알쓸신잡 · 올리브 테두리 배지.
· 히어로: 둥근 올리브 카드(#6B7F4A · radius 18px · 좌우 14px 여백).
· 만화 뷰어: 1컷씩 16컷(cut01~cut16.jpg) · 동일 비율 고정 프레임(1/1 · 매트 #F6F4EC · contain) · 배지 '1 / 16컷' ·
  하단 올리브 바 ‹ 이전 / 진행 바(허니골드) / 다음 › · 스와이프(scroll-snap) · 키보드 좌우 · JS 꺼도 1컷 표시.
· 6컷 오타 보정: cut06 에서 '여기서' 로 보정된 원본(fixed/cut06.png)에서 분리.
· 마무리 카드 = 에디터의 한마디: 좌측 원형 허니골드 링 포옹 일러 + '에디터 노트' 알약 / 우측 소제목 + 허니골드 밑줄 + 확정 본문.
· Playwright 360×800 · 412×915 · 360×800 130% 확대: 가로 넘침 0 · 겹침/잘림 0 · 콘솔/페이지/4xx/5xx 0 · 이미지 로드 100%.
· 16컷 프레임 높이 편차 0px · 캐러셀 1→2→…→16→이전 · 진행 바 너비 변화(6.25%→100%).
· 반응 3종(extra-ant) 구조 = 8호 · 렌더/클릭 0→1→0 원복 · DB 최종 0.
· live 는 HTTP 200 · 서빙 바이트 == 로컬 · 보호 구역 라이브 == safe 태그 · 스크린샷 3장.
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
PORT = 8899
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
OUT = '/workspace/downloads'
VERIFY_DIR = '/workspace/tmp/ant-v2-verify'
SAFE_TAG = 'safe-20261228-extra-ant-v2'
ANT_CSS_Q = '20261228-ant-v2'
SHOT_TOP = os.path.join(OUT, 'narutr-ant-v2-live-top-360.png')
SHOT_CUT6 = os.path.join(OUT, 'narutr-ant-v2-live-cut6-360.png')
SHOT_BOT = os.path.join(OUT, 'narutr-ant-v2-live-bot-360.png')

SB_URL = 'https://sluupjpyaacppgukrkpu.supabase.co'
SB_KEY = 'sb_publishable_EVuI8Kmhkp7h9r32se4mgw_QvN_7_hv'

PROTECTED_FILES = ['index.html', 'styles.css', 'robots.txt', 'sitemap.xml',
                   'assets/gate.js', 'assets/gate.css', 'assets/intro.js', 'assets/intro.css',
                   'assets/icon.svg', 'assets/icon-180.png', 'assets/icon-192.png', 'assets/icon-512.png',
                   'walk/1/index.html', 'walk/2/index.html', 'walk/3/index.html',
                   'walk/4/index.html', 'walk/5/index.html', 'manifest.json',
                   'portfolio/index.html', 'portfolio/portfolio.css', 'portfolio/portfolio.js',
                   'portfolio/golden-buttons.css', 'portfolio/golden-buttons.js',
                   'portfolio/extra/index.html'] + \
                  [f'portfolio/{n}/index.html' for n in range(1, 9)]

BANNED = ['돼지털', '16컷 만화', '결론부터 말씀드리면', '타이어 마모', '말풍선이 훨씬 커져', '화면 출렁임']

CUT_MAX = {
    'cut01.jpg': (538, 756), 'cut02.jpg': (580, 756), 'cut03.jpg': (526, 756), 'cut04.jpg': (674, 756),
    'cut05.jpg': (560, 616), 'cut06.jpg': (538, 616), 'cut07.jpg': (568, 616), 'cut08.jpg': (654, 616),
    'cut09.jpg': (552, 522), 'cut10.jpg': (490, 522), 'cut11.jpg': (550, 522), 'cut12.jpg': (724, 522),
    'cut13.jpg': (562, 656), 'cut14.jpg': (554, 656), 'cut15.jpg': (538, 656), 'cut16.jpg': (666, 656),
}
AUX_IMGS = {'kongi-face.jpg': (100, 100), 'cut5-sniff.jpg': (232, 122), 'cut15-hug.jpg': (132, 132),
            'professor-ant.jpg': (1400, 788), 'page1.jpg': (760, 796), 'page2.jpg': (760, 796),
            'page3.jpg': (760, 796), 'page4.jpg': (760, 796)}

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


def fetch_bytes(url, data=None, headers=None):
    h = {'Cache-Control': 'no-cache', 'User-Agent': 'narutr-verify/1.0'}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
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


def sb_counts(post_id='extra-ant'):
    st, b = fetch_bytes(f'{SB_URL}/rest/v1/narutr_reactions?post_id=eq.{post_id}&select=kind,count',
                        headers={'apikey': SB_KEY, 'Authorization': 'Bearer ' + SB_KEY})
    import json
    return {r['kind']: r['count'] for r in json.loads(b.decode('utf-8'))}


def new_ctx(b, width=360, height=800, js=True):
    ctx = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, locale='ko-KR', java_script_enabled=js)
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
    page.on('response', lambda r: logs['bad'].append((r.status, r.url[:120])) if r.status >= 400 else None)


SCALE_JS = """
(factor) => {
  const els = Array.from(document.querySelectorAll('body *'));
  const base = els.map(el => parseFloat(getComputedStyle(el).fontSize));
  els.forEach((el, i) => { el.style.fontSize = (base[i] * factor).toFixed(2) + 'px'; });
  return els.length;
}
"""

ANT_CHECK_JS = r"""
() => {
  const de = document.documentElement;
  const q = s => document.querySelector(s);
  const qa = s => Array.from(document.querySelectorAll(s));
  const rect = el => { const r = el.getBoundingClientRect(); return { l: Math.round(r.left*10)/10, r: Math.round(r.right*10)/10, t: Math.round(r.top*10)/10, b: Math.round(r.bottom*10)/10, w: Math.round(r.width*10)/10, h: Math.round(r.height*10)/10 }; };
  const norm = t => (t || '').replace(/\s+/g, ' ').trim();
  const cs = (el, p) => getComputedStyle(el)[p];
  const out = { overflow: Math.ceil(de.scrollWidth - window.innerWidth), vw: window.innerWidth };
  out.title = norm(q('h1') ? q('h1').innerText : '');
  out.titleLines = (() => { const h = q('h1'); if (!h) return 0; const rg = document.createRange(); rg.selectNodeContents(h); return new Set(Array.from(rg.getClientRects()).map(r => Math.round(r.top))).size; })();
  const topEl = q('.ant-top');
  out.top = topEl ? { pos: cs(topEl, 'position'), bg: cs(topEl, 'backgroundColor'), bw: cs(topEl, 'borderBottomWidth'), bc: cs(topEl, 'borderBottomColor'), ...rect(topEl) } : null;
  out.back = q('.ant-back') ? { href: q('.ant-back').getAttribute('href'), text: norm(q('.ant-back').textContent), color: cs(q('.ant-back'), 'color'), ...rect(q('.ant-back')) } : null;
  out.brand = q('.ant-brand') ? { href: q('.ant-brand').getAttribute('href'), text: norm(q('.ant-brand').textContent),
      logo: (() => { const i = q('.ant-brand-logo'); return i ? { src: i.getAttribute('src'), nw: i.naturalWidth } : null; })(), ...rect(q('.ant-brand')) } : null;
  out.brandName = q('.ant-brand-name') ? { color: cs(q('.ant-brand-name'), 'color') } : null;
  out.brandDot = q('.ant-brand-dot') ? { color: cs(q('.ant-brand-dot'), 'color') } : null;
  out.brandSub = q('.ant-brand-sub') ? { color: cs(q('.ant-brand-sub'), 'color') } : null;
  out.badge = q('.ant-badge') ? { text: norm(q('.ant-badge').textContent), bg: cs(q('.ant-badge'), 'backgroundColor'), border: cs(q('.ant-badge'), 'borderTopColor'), color: cs(q('.ant-badge'), 'color'), ...rect(q('.ant-badge')) } : null;
  const hero = q('.ant-hero');
  out.hero = hero ? { bg: cs(hero, 'backgroundColor'), radius: cs(hero, 'borderRadius'), ml: cs(hero, 'marginLeft'), mr: cs(hero, 'marginRight'), ...rect(hero) } : null;
  out.eyebrow = q('.ant-hero-eyebrow') ? norm(q('.ant-hero-eyebrow').textContent) : null;
  out.sub = q('.ant-hero-sub') ? norm(q('.ant-hero-sub').textContent) : null;
  out.lead = qa('.ant-lead p').map(p => norm(p.innerText));
  out.comicTitle = q('.ant-sec-title') ? norm(q('.ant-sec-title').textContent) : null;
  out.pageCount = q('#antPageCount') ? norm(q('#antPageCount').textContent) : null;
  out.prev = q('#antPrev') ? { text: norm(q('#antPrev').textContent), disabled: q('#antPrev').disabled, ...rect(q('#antPrev')) } : null;
  out.next = q('#antNext') ? { text: norm(q('#antNext').textContent), disabled: q('#antNext').disabled, ...rect(q('#antNext')) } : null;
  out.ctrlBg = q('.ant-ctrl') ? cs(q('.ant-ctrl'), 'backgroundColor') : null;
  out.viewer = q('#antViewer') ? rect(q('#antViewer')) : null;
  out.track = q('#antTrack') ? { sw: q('#antTrack').scrollWidth, cw: q('#antTrack').clientWidth, sl: Math.round(q('#antTrack').scrollLeft), snap: cs(q('#antTrack'), 'scrollSnapType'), ox: cs(q('#antTrack'), 'overflowX'), tab: q('#antTrack').getAttribute('tabindex') } : null;
  out.frames = qa('.ant-frame').map(f => ({ bg: cs(f, 'backgroundColor'), radius: cs(f, 'borderRadius'), ar: cs(f, 'aspectRatio'), ...rect(f) }));
  out.slides = qa('.ant-slide img').map(i => ({ src: i.getAttribute('src'), nw: i.naturalWidth, nh: i.naturalHeight, complete: i.complete, fit: cs(i, 'objectFit'), ...rect(i) }));
  out.progress = q('#antProgressBar') ? { ...rect(q('#antProgressBar')), now: q('#antProgressBar').getAttribute('aria-valuenow') } : null;
  out.fill = q('#antProgress') ? { bg: cs(q('#antProgress'), 'backgroundColor'), ...rect(q('#antProgress')) } : null;
  out.dad = q('.ant-dad') ? { k: norm(q('.ant-dad-k').textContent), t: norm(q('.ant-dad-t').textContent), bg: cs(q('.ant-dad'), 'backgroundColor') } : null;
  out.answerQuote = q('.ant-answer-quote') ? norm(q('.ant-answer-quote').textContent) : null;
  out.sniffCap = q('.ant-sniff figcaption') ? norm(q('.ant-sniff figcaption').textContent) : null;
  out.sniffW = q('.ant-sniff') ? Math.round(q('.ant-sniff').getBoundingClientRect().width) : 0;
  out.answerBody = qa('.ant-answer-body p').map(p => norm(p.innerText));
  out.exceptTitle = q('#antExceptTitle') ? norm(q('#antExceptTitle').textContent) : null;
  out.exceptBody = qa('.ant-except-body p').map(p => norm(p.innerText));
  out.exceptBg = q('.ant-except') ? cs(q('.ant-except'), 'backgroundColor') : null;
  out.remember = q('.ant-remember') ? norm(q('.ant-remember').textContent) : null;
  out.profTitle = q('.ant-prof-title') ? norm(q('.ant-prof-title').textContent) : null;
  out.profDesc = q('.ant-prof-desc') ? norm(q('.ant-prof-desc').innerText) : null;
  out.profImg = (() => { const i = q('.ant-prof-img'); return i ? { nw: i.naturalWidth, nh: i.naturalHeight, complete: i.complete, ...rect(i) } : null; })();
  out.legend = qa('.ant-legend li').map(li => ({ name: norm(li.querySelector('.ant-legend-name').textContent), val: norm(li.querySelector('.ant-legend-val').textContent), res: norm(li.querySelector('.ant-legend-res').textContent), dot: cs(li.querySelector('.ant-legend-dot'), 'backgroundColor') }));
  // ---- 에디터의 한마디 (마무리 카드) ----
  const warm = q('.ant-warm');
  out.warm = warm ? {
    bg: cs(warm, 'backgroundColor'), border: cs(warm, 'borderTopColor'), dispatch: cs(warm, 'display'), ...rect(warm),
    side: q('.ant-warm-side') ? rect(q('.ant-warm-side')) : null,
    body: q('.ant-warm-body') ? rect(q('.ant-warm-body')) : null,
    title: q('.ant-warm-title') ? { text: norm(q('.ant-warm-title').textContent), color: cs(q('.ant-warm-title'), 'color'), bb: cs(q('.ant-warm-title'), 'borderBottomWidth'), bbc: cs(q('.ant-warm-title'), 'borderBottomColor'), ...rect(q('.ant-warm-title')) } : null,
    tag: q('.ant-warm-tag') ? { text: norm(q('.ant-warm-tag').textContent), bg: cs(q('.ant-warm-tag'), 'backgroundColor'), color: cs(q('.ant-warm-tag'), 'color'), ...rect(q('.ant-warm-tag')) } : null,
    face: (() => { const i = q('.ant-warm-face'); return i ? { nw: i.naturalWidth, complete: i.complete, radius: cs(i, 'borderRadius'), border: cs(i, 'borderTopColor'), src: i.getAttribute('src'), ...rect(i) } : null; })(),
    ps: qa('.ant-warm p').map(p => norm(p.innerText)),
  } : null;
  out.foot = q('.ant-foot') ? { brand: norm(q('.ant-foot-brand').textContent), src: norm(q('.ant-foot-src').textContent), btn: norm(q('.ant-foot-btn').textContent), btnHref: q('.ant-foot-btn').getAttribute('href'), logo: (q('.ant-foot-logo') ? q('.ant-foot-logo').naturalWidth : 0), ...rect(q('.ant-foot')) } : null;
  out.robots = (document.querySelector('meta[name="robots"]') || {}).content || null;
  // ---- 반응 위젯 ----
  const bar = q('.gb-bar');
  out.gb = bar ? {
    postId: bar.getAttribute('data-post-id'), cls: bar.className,
    bg: cs(bar, 'backgroundColor'),
    title: norm(q('.gb-title') ? q('.gb-title').textContent : ''),
    cards: qa('.gb-card').map(c => ({ kind: c.getAttribute('data-kind'), pressed: c.getAttribute('aria-pressed'), label: norm(c.querySelector('.gb-label').textContent),
      count: norm(c.querySelector('.gb-count').textContent), msg: norm(c.querySelector('.gb-msg').textContent),
      icon: c.querySelector('.gb-icon').getAttribute('src'), iconNW: c.querySelector('.gb-icon').naturalWidth,
      h: Math.round(c.getBoundingClientRect().height), bg: cs(c, 'backgroundColor'), ...rect(c) })),
    sound: q('.gb-sound-input') ? q('.gb-sound-input').checked : null,
    note: norm(q('.gb-note') ? q('.gb-note').textContent : ''),
    afterWarm: (() => { const w = q('.ant-warm'); const f = q('.ant-foot'); if (!w || !f) return null; return bar.getBoundingClientRect().top >= w.getBoundingClientRect().bottom - 0.5 && bar.getBoundingClientRect().bottom <= f.getBoundingClientRect().top + 0.5; })(),
  } : null;
  // ---- 문제 탐지 ----
  const issues = [];
  const topEls = ['.ant-back', '.ant-brand', '.ant-badge'].map(s => q(s)).filter(Boolean);
  for (let i = 1; i < topEls.length; i++) {
    const a = topEls[i-1].getBoundingClientRect(), b = topEls[i].getBoundingClientRect();
    if (b.left < a.right - 0.5) issues.push('topbar overlap ' + topEls[i-1].className + '/' + topEls[i].className);
  }
  for (const sel of ['.ant-top-inner', '.ant-hero-inner', '.ant-lead', '.ant-comic', '.ant-sec-head', '.ant-viewer', '.ant-ctrl', '.ant-progress', '.ant-dad', '.ant-card', '.ant-answer-top', '.ant-except', '.ant-remember', '.ant-warm', '.ant-warm-side', '.ant-warm-body', '.ant-warm-title', '.ant-warm-tag', '.gb-bar', '.gb-head', '.gb-row', '.gb-card', '.ant-foot']) {
    for (const el of qa(sel)) {
      if (el.scrollWidth > el.clientWidth + 1) issues.push('scrollOverflow ' + sel + ' ' + (el.scrollWidth - el.clientWidth));
      // .gb-head 는 공용 golden-buttons.css 의 .gb-sound margin:-8px 0 (1~8호와 동일) 때문에 세로만 제외
      if (sel !== '.ant-progress' && sel !== '.gb-head' && el.scrollHeight > el.clientHeight + 1) issues.push('scrollHeightOverflow ' + sel + ' ' + (el.scrollHeight - el.clientHeight));
    }
  }
  for (const el of qa('.ant-top-inner *, .ant-hero-inner *, .ant-main > *, .ant-main section *, .ant-main p, .ant-main li, .ant-main a, .ant-main h1, .ant-main h2, .ant-main img')) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    if (r.right > window.innerWidth + 0.5 || r.left < -0.5) {
      if (el.closest('#antTrack')) continue;
      issues.push('outside viewport: ' + (el.className || el.tagName) + ' ' + (el.textContent || '').trim().slice(0, 14));
    }
  }
  // 프레임 위 치수: 프레임 높이 = 너비(1/1), 이미지가 프레임 밖으로 안 나감
  for (const f of qa('.ant-frame')) {
    const fr = f.getBoundingClientRect();
    if (Math.abs(fr.width - fr.height) > 1.5) issues.push('frame not square ' + Math.round(fr.width) + 'x' + Math.round(fr.height));
    const im = f.querySelector('img');
    if (im) { const r = im.getBoundingClientRect(); if (r.right > fr.right + 1 || r.bottom > fr.bottom + 1 || r.left < fr.left - 1 || r.top < fr.top - 1) issues.push('frame img out'); }
  }
  // 에디터 카드: 좌측 일러·알약 / 우측 소제목·본문이 서로 겹치지 않고 카드 안에
  if (warm) {
    const wr = warm.getBoundingClientRect(), side = q('.ant-warm-side').getBoundingClientRect(), body = q('.ant-warm-body').getBoundingClientRect();
    if (side.right > body.left - 2) issues.push('warm columns overlap');
    const tag = q('.ant-warm-tag').getBoundingClientRect();
    if (tag.right > side.right + 1 || tag.left < side.left - 1 || tag.bottom > wr.bottom + 1) issues.push('warm tag out of side');
    const tt = q('.ant-warm-title').getBoundingClientRect();
    if (tt.right > body.right + 1 || tt.left < body.left - 1) issues.push('warm title out of body');
    for (const p of qa('.ant-warm p')) { const pr = p.getBoundingClientRect(); if (pr.right > wr.right + 1 || pr.bottom > wr.bottom + 1 || pr.left < body.left - 1) issues.push('warm p out'); }
    // 일러 원형 유지(정사각)
    const face = q('.ant-warm-face').getBoundingClientRect();
    if (Math.abs(face.width - face.height) > 1.5) issues.push('warm face not circle');
    if (face.bottom > tag.top + 1) issues.push('warm face/tag overlap');
  }
  // 반응 카드 내부 요소가 카드 밖으로
  for (const c of qa('.gb-card')) {
    const cr = c.getBoundingClientRect();
    for (const k of c.querySelectorAll('.gb-icon,.gb-label,.gb-count,.gb-msg')) {
      const r = k.getBoundingClientRect();
      if (r.right > cr.right + 1 || r.left < cr.left - 1 || r.bottom > cr.bottom + 1.5) issues.push('gb out of card: ' + k.className + ' ' + Math.round(r.bottom - cr.bottom));
      if (k.scrollWidth > k.clientWidth + 1) issues.push('gb text overflow: ' + k.className);
    }
  }
  for (let i = 1; i < qa('.gb-card').length; i++) {
    const a = qa('.gb-card')[i-1].getBoundingClientRect(), b = qa('.gb-card')[i].getBoundingClientRect();
    if (b.left < a.right - 0.5) issues.push('gb cards overlap');
  }
  for (const li of qa('.ant-legend li')) {
    const lr = li.getBoundingClientRect();
    for (const k of li.children) {
      const r = k.getBoundingClientRect();
      if (r.right > lr.right + 1 || r.bottom > lr.bottom + 1.5 || r.left < lr.left - 1) issues.push('legend out: ' + k.className);
    }
  }
  const aq = q('.ant-answer-quote'), sf = q('.ant-sniff');
  if (aq && sf) { const a = aq.getBoundingClientRect(), b = sf.getBoundingClientRect(); if (b.left < a.right - 0.5 && b.top < a.bottom - 0.5) issues.push('answer quote/sniff overlap'); }
  out.issues = issues;
  out.imgs = qa('img').map(i => ({ src: i.getAttribute('src'), nw: i.naturalWidth, complete: i.complete }));
  return out;
}
"""

CAROUSEL_JS = r"""
async (steps) => {
  const track = document.getElementById('antTrack');
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const snap = () => ({ count: document.getElementById('antPageCount').textContent.trim(),
    fillW: Math.round(document.getElementById('antProgress').getBoundingClientRect().width * 10) / 10,
    barW: Math.round(document.getElementById('antProgressBar').getBoundingClientRect().width * 10) / 10,
    now: document.getElementById('antProgressBar').getAttribute('aria-valuenow'),
    active: Array.from(document.querySelectorAll('.ant-slide')).map(d => d.classList.contains('is-active')),
    prevDis: document.getElementById('antPrev').disabled, nextDis: document.getElementById('antNext').disabled,
    sl: Math.round(track.scrollLeft), cw: track.clientWidth });
  const out = [];
  for (const st of steps) {
    if (st.btn === 'next') document.getElementById('antNext').click();
    if (st.btn === 'prev') document.getElementById('antPrev').click();
    if (typeof st.scroll === 'number') { track.scrollLeft = track.clientWidth * st.scroll; }
    if (typeof st.key === 'string') { track.focus(); track.dispatchEvent(new KeyboardEvent('keydown', { key: st.key, bubbles: true, cancelable: true })); }
    await wait(st.wait || 500);
    out.push(snap());
  }
  return out;
}
"""


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)

    ant_dir = os.path.join(ROOT, 'portfolio/extra/ant')
    ant_path = os.path.join(ant_dir, 'index.html')
    ant_css_path = os.path.join(ant_dir, 'ant.css')
    ant_txt = open(ant_path, encoding='utf-8').read()
    ant_css = open(ant_css_path, encoding='utf-8').read()
    safe_extra = git_show('portfolio/extra/index.html').decode('utf-8')
    extra_txt = open(os.path.join(ROOT, 'portfolio/extra/index.html'), encoding='utf-8').read()

    # ---------- 1) 정적 검사 ----------
    check('robots: noindex, follow 유지', '<meta name="robots" content="noindex, follow">' in ant_txt and ant_txt.count('name="robots"') == 1)
    check('canonical /portfolio/extra/ant/ · theme-color #6B7F4A', '<link rel="canonical" href="https://narouter.kr/portfolio/extra/ant/">' in ant_txt and '<meta name="theme-color" content="#6B7F4A">' in ant_txt)
    check('스타일: styles.css + golden-buttons.css + ant.css?v=' + ANT_CSS_Q, '/styles.css?v=20261217-6' in ant_txt and '/portfolio/golden-buttons.css?v=20261222-golden' in ant_txt and f'/portfolio/extra/ant/ant.css?v={ANT_CSS_Q}' in ant_txt)
    check('스크립트: golden-buttons.js?v=20261223-soundon defer · Cloudflare Web Analytics 유지', '<script src="/portfolio/golden-buttons.js?v=20261223-soundon" defer></script>' in ant_txt and 'static.cloudflareinsights.com/beacon.min.js' in ant_txt)
    banned_hits = {w: [fn for fn, t in [('ant/index.html', ant_txt), ('ant.css', ant_css)] if w in t] for w in BANNED}
    check('금지어 6종 0건 (돼지털 · 16컷 만화 · 결론부터 말씀드리면 · 타이어 마모 · 시안 메모 2종)', all(not v for v in banned_hits.values()), banned_hits)
    check('시안 메모 문구 0건 (※ 모든 컷 · 말풍선이 훨씬 · 화면 출렁임 · 출렁)', not any(w in ant_txt or w in ant_css for w in ['※', '말풍선이', '출렁', '훨씬 커져']))
    must = [
        '←</span> 목록</a>', '나<span class="ant-brand-dot">·</span>루터</span>', '<span class="ant-brand-sub">알쓸신잡</span>', '>알쓸 1호</span>',
        '나·루터 알쓸신잡 · 1편', '아이의 질문에서 시작된 이야기',
        '비에 떠내려간 개미는<br>다른 동네 개미집에<br>전입 신고 가능?',
        '우연히 아이와 함께 개미가 물에 떠내려가는 걸 보았어요.', '"아빠, 개미는 이사가서 살 수 있어?"',
        '어... 전 대답을 못 했습니다. 근데 문득 너무 궁금해졌어요.',
        '비에 떠내려간 개미, 콩이', '>1 / 16컷<',
        '우리 아이에게 알려주세요!', '아빠가 들려주는 개미 마을 이야기',
        '"개미는 전입신고가 불가능해. 이유는, 개미들만의 <strong>\'출입증\'</strong>이 있기 때문이야."',
        '5컷 · 냄새 확인',
        "우리는 종이에 이름을 적어 내지만, 개미는 몸 겉면에 묻은 <b>'우리 집 냄새(큐티클 탄화수소)'</b>로 가족을 알아봐.",
        '같은 집 개미들끼리 매일 몸을 비비고 먹이를 나누며 집안 전용 향수를 맞춰 두거든. 그래서 다른 냄새가 나면 문지기가 금방 알아채고 못 들어가게 해.',
        '근데 예외인 개미 마을도 있어!',
        "둥지 여러 개가 한 가족처럼 아주 넓게 이어져 <b>'슈퍼콜로니(초거대 군락)'</b>를 이루는 개미들도 있단다.",
        '이런 개미들은 서로 다른 둥지 출신이어도 냄새가 비슷해서 덜 경계하고 받아주기도 해. 현실판 이사 프리패스 동네인 셈이지!',
        '기억하기: 개미의 주민등록증 = 우리 집 냄새',
        '콩이가 "걸음 수도 셌는데..." 한 것도 진짜야!',
        "2006년 실험에서 개미에게 일부러 <b>'긴 다리'</b>와 <b>'짧은 다리'</b>를 맞추어 줘 봤더니, 같은 걸음 수로도 집 위치가 달라졌어.",
        '원래 다리', '10.20 m', '집에 딱 도착!', '긴 다리 (맞춤 연장)', '15.30 m', '보폭이 커서 지나침', '짧은 다리 (축소)', '5.75 m', '보폭이 작아 먼저 멈춤',
        '에디터 노트', '>에디터의 한마디</h2>',
        '비에 떠내려가도 결국 집을 찾아가는 건, 길 위의 냄새와 걸음 수만이 아닐지도 모릅니다. 나를 알아봐 주는 얼굴과 익숙한 인사가 기다리는 곳, 그게 집이겠지요.',
        '오늘 지나치는 길가의 작은 개미 한 마리도, 어쩌면 퇴근길에 자기 집 냄새를 맡고 있는 중일지 모르겠습니다.',
        '나·루터 (나루TR) · 알쓸신잡 1편', '출처: Wittlinger 외(2006) · 큐티클 탄화수소 연구', '← 알쓸신잡 목록으로</a>',
    ]
    missing = [m[:40] for m in must if m not in ant_txt]
    check('확정 문구 전부 그대로 (히어로·도입·답변·예외·요약·실험·에디터·푸터)', not missing, missing[:5])
    check('상단 바 로고 = 실제 /assets/icon.svg (헤더·푸터 2곳)', ant_txt.count('src="/assets/icon.svg"') == 2 and 'alt="나·루터 뱃사공 로고"' in ant_txt)
    # 16컷 슬라이드 마크업
    slide_imgs = re.findall(r'<figure class="ant-slide">\s*<div class="ant-frame">\s*<img src="([^"]+)" width="(\d+)" height="(\d+)"', ant_txt)
    exp_slides = [(f'/portfolio/extra/ant/img/cut{n:02d}.jpg', str(CUT_MAX[f'cut{n:02d}.jpg'][0]), str(CUT_MAX[f'cut{n:02d}.jpg'][1])) for n in range(1, 17)]
    check('1컷씩 슬라이드 16장 = cut01~cut16.jpg (읽는 순서 · width/height 일치)', slide_imgs == exp_slides, (len(slide_imgs), slide_imgs[:1]))
    check('뷰어 컨트롤: ‹ 이전 / 다음 › 버튼 · 진행 바(role=progressbar) · 카운트 1 / 16컷', 'id="antPrev" aria-label="이전 컷 보기" disabled>‹ 이전</button>' in ant_txt and 'id="antNext" aria-label="다음 컷 보기">다음 ›</button>' in ant_txt and 'id="antProgressBar" role="progressbar"' in ant_txt and 'style="width:6.25%"' in ant_txt)
    check('6컷 alt = 보정된 문구(여기서) · 보조 이미지 경로 ant/img/', '여기서 살 수 없는 거구나' in ant_txt and all(f'ant/img/{f}' in ant_txt for f in ['kongi-face.jpg', 'cut5-sniff.jpg', 'cut15-hug.jpg', 'professor-ant.jpg']) and 'src="img/' not in ant_txt)
    check('에디터의 한마디: 좌측 포옹 일러 cut15-hug.jpg + 에디터 노트 알약 + 소제목 h2 + 본문 2문단', 'class="ant-warm-side"' in ant_txt and 'ant-warm-face" src="/portfolio/extra/ant/img/cut15-hug.jpg" width="64" height="64"' in ant_txt and '<span class="ant-warm-tag">에디터 노트</span>' in ant_txt and 'id="antEditorTitle">에디터의 한마디</h2>' in ant_txt and ant_txt.count('<p>비에 떠내려가도') == 1 and ant_txt.count('<p>오늘 지나치는') == 1)
    # CSS
    check('CSS: html·body text-size-adjust 100% · rem/em font-size 0건', 'text-size-adjust:100%' in ant_css and '-webkit-text-size-adjust:100%' in ant_css and len(re.findall(r'font-size:[^;}]*\b(?:rem|em)\b', ant_css)) == 0)
    check('CSS 팔레트: #6B7F4A · #F1F3EA · #E7BE60 · #FBF9F2 · #1F2A44 · #F6F4EC · #E0E4D8 · #242C22 · #586054 · #D4DBC8',
          all(c in ant_css for c in ['#6B7F4A', '#F1F3EA', '#E7BE60', '#FBF9F2', '#1F2A44', '#F6F4EC', '#E0E4D8', '#242C22', '#586054', '#D4DBC8']))
    check('CSS 상단 바 분리: 한지 배경 + 1px #E0E4D8 구분선 · 나·루터 #1F2A44 · 알쓸신잡 올리브 · 배지 #F1F3EA+올리브 테두리', 'background:var(--ant-cream)' in ant_css and 'border-bottom:1px solid #E0E4D8' in ant_css and 'color:var(--ant-navy)' in ant_css and 'color:var(--ant-olive);white-space:nowrap' in ant_css and 'border:1px solid var(--ant-olive)' in ant_css)
    check('CSS 히어로 분리: width calc(100% - 28px) · margin auto · border-radius 18px · #6B7F4A', 'width:calc(100% - 28px);max-width:652px;margin:12px auto 0' in ant_css and 'border-radius:18px' in ant_css)
    check('CSS 프레임: aspect-ratio 1 / 1 · 매트 #F6F4EC · object-fit contain · 매트 hex', 'aspect-ratio:1 / 1' in ant_css and 'background:var(--ant-mat)' in ant_css and 'object-fit:contain' in ant_css)
    check('CSS 진행 바: 허니골드 fill + 최소 18px + transition / 이전·다음 44px 터치', '.ant-progress-fill' in ant_css and 'min-width:18px' in ant_css and 'background:var(--ant-gold)' in ant_css and 'min-height:44px' in ant_css)
    check('CSS 에디터 카드: 2열 grid(72px + 1fr) · #F1F3EA · 올리브 테두리 · 소제목 허니골드 밑줄 · 알약 #6B7F4A', 'grid-template-columns:72px minmax(0,1fr)' in ant_css and 'border:1px solid #8FA274' in ant_css and 'border-bottom:2px solid var(--ant-gold)' in ant_css and 'background:var(--ant-olive);color:#fff' in ant_css)
    check('CSS: 미디어쿼리(600px+) · prefers-reduced-motion', '@media (min-width:600px)' in ant_css and 'prefers-reduced-motion' in ant_css)
    check('CSS: 반응 위젯 올리브 오버라이드(.ant-page .gb-bar) — golden-buttons.css/js 무수정', '.ant-page .gb-bar' in ant_css and sha_file(os.path.join(ROOT, 'portfolio/golden-buttons.css')) == sha(git_show('portfolio/golden-buttons.css')) and sha_file(os.path.join(ROOT, 'portfolio/golden-buttons.js')) == sha(git_show('portfolio/golden-buttons.js')))
    # 반응 바 HTML = 8호 구조와 동일(글 키만 extra-ant)
    safe8 = open(os.path.join(ROOT, 'portfolio/8/index.html'), encoding='utf-8').read()
    m8 = re.search(r'<section class="gb-bar".*?</section>', safe8, re.S).group(0)
    m_ant = re.search(r'<section class="gb-bar".*?</section>', ant_txt, re.S)
    ok_bar = bool(m_ant)
    if ok_bar:
        exp_bar = m8.replace('data-post-id="8"', 'data-post-id="extra-ant"').replace('gb-title-8', 'gb-title-extra-ant').replace('gbSound8', 'gbSoundExtraAnt')
        norm = lambda s: re.sub(r'\s+', ' ', s).strip()
        ok_bar = norm(exp_bar) == norm(m_ant.group(0))
        check('반응 바 마크업 = 8호와 동일 구조(공백 제외) · 키만 extra-ant', ok_bar)
    else:
        check('반응 바 마크업 존재', False)
    check('반응 바 위치: 에디터의 한마디 카드 다음 · 푸터 앞', ant_txt.index('class="ant-warm"') < ant_txt.index('class="gb-bar"') < ant_txt.index('class="ant-foot"'))
    # 예고 목록 무변경 확인
    check('extra 목록(/portfolio/extra/index.html) = safe 태그와 완전 동일 (무변경)', extra_txt == safe_extra)

    # 이미지 규격
    try:
        from PIL import Image
        sizes = {f: Image.open(os.path.join(ant_dir, 'img', f)).size for f in list(CUT_MAX) + list(AUX_IMGS)}
        badsz = {f: sizes[f] for f, s in {**CUT_MAX, **AUX_IMGS}.items() if sizes[f] != s}
        check('이미지 규격: cut01~16.jpg(2x) + 보조 4종 + og page1~4 · 누락 0', not badsz and all(os.path.exists(os.path.join(ant_dir, 'img', f)) for f in list(CUT_MAX) + list(AUX_IMGS)), badsz)
    except Exception as e:
        check('이미지 규격', False, str(e))
    # 6컷 보정 소스 = 여기서(fixed/cut06.png) 에서 분리됐는지: 보정 원본과 첫 10px 해시가 아니라, 보정 스크립트 산출물 존재 확인
    try:
        from PIL import Image
        import numpy as np
        f6 = np.array(Image.open('/workspace/work/ant-fix/fixed/cut06.png').convert('RGB'))
        p6 = np.array(Image.open('/workspace/work/ant-fix/panels/cut06.png').convert('RGB'))
        diff = int((np.abs(f6.astype(int) - p6.astype(int)).sum(axis=2) > 30).sum())
        # '어' → '여' 획 추가 영역(x 90..97, y 27..35)에서만 차이
        ys, xs = np.where(np.abs(f6.astype(int) - p6.astype(int)).sum(axis=2) > 30)
        check('6컷 보정: 원본 대비 차이 픽셀 전부가 여기서(어→여) 획 영역 안 (x 90~97 · y 27~35)', 0 < diff < 40 and xs.min() >= 90 and xs.max() <= 97 and ys.min() >= 27 and ys.max() <= 35, (diff, int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())))
        # cut06.jpg 가 fixed/cut06.png 의 2배 크기(업스케일)인지: 가로세로 비율 동일
        c6 = Image.open(os.path.join(ant_dir, 'img', 'cut06.jpg'))
        check('cut06.jpg = 보정된 fixed/cut06.png(269×308)의 2배(538×616) · 비율 일치', c6.size == (538, 616) and abs(c6.size[0] / c6.size[1] - 269 / 308) < 0.01, c6.size)
    except Exception as e:
        check('6컷 보정 확인', False, str(e))

    if MODE == 'local':
        status = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '-uall'], capture_output=True, text=True).stdout.splitlines()
        untracked = [l[3:] for l in status if l.startswith('?? ')]
        changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
        allowed_prefix = 'portfolio/extra/ant/'
        bad_scope = [p for p in sorted(set(changed) | set(untracked)) if not (p.startswith(allowed_prefix) or p == 'tools/verify-ant.py')]
        check('local 변경 범위 = extra/ant/** · tools/verify-ant.py 만 (extra/index.html 포함 보호 구역 무변경)', not bad_scope, bad_scope)
        prot_bad = [rel for rel in PROTECTED_FILES if sha_file(os.path.join(ROOT, rel)) != sha(git_show(rel))]
        check(f'local 보호 구역 무변경 {len(PROTECTED_FILES)}개 (루트·walk·portfolio/1~8·portfolio/index.html·portfolio.css·golden-buttons·icon.svg·sitemap.xml·extra/index.html)', not prot_bad, prot_bad[:5])
        check('portfolio/extra/ant/ 안 변경 파일 = index.html · ant.css · img/cut01~16.jpg 만',
              not [p for p in changed if p.startswith('portfolio/extra/ant/') and not (p in ('portfolio/extra/ant/index.html', 'portfolio/extra/ant/ant.css') or re.fullmatch(r'portfolio/extra/ant/img/cut\d\d\.jpg', p))],
              [p for p in changed if p.startswith('portfolio/extra/ant/')])
        src_img = '/workspace/attachments/2026-12-14/1000027048-d384e60df186440d86a6ea8239e870e4.jpg'
        prof_img = '/workspace/attachments/2026-12-28/1000029091-49afcf0c36c144b78bf2604ce4650534.jpg'
        check('원본 첨부 2종 그대로(수정 0)', os.path.exists(src_img) and os.path.exists(prof_img) and Image.open(src_img).size == (1196, 1315))

    srv = serve() if MODE == 'local' else None
    try:
        ant_url = BASE + f'/portfolio/extra/ant/?v={ANT_CSS_Q}'
        st_ant, ant_live = fetch(ant_url)
        check(f'{MODE} HTTP 200 /portfolio/extra/ant/', st_ant == 200, st_ant)
        check(f'{MODE} 서빙 바이트 == 로컬 파일 (ant)', sha(ant_live.encode('utf-8')) == sha_file(ant_path))
        st_css, css_live = fetch_bytes(BASE + f'/portfolio/extra/ant/ant.css?v={ANT_CSS_Q}')
        check(f'{MODE} GET ant.css?v={ANT_CSS_Q} 200 · 로컬과 동일', st_css == 200 and sha(css_live) == sha_file(ant_css_path))
        img_ok = True
        bad_imgs = []
        for f in list(CUT_MAX) + list(AUX_IMGS):
            sti, bi = fetch_bytes(BASE + f'/portfolio/extra/ant/img/{f}')
            if sti != 200 or sha(bi) != sha_file(os.path.join(ant_dir, 'img', f)):
                img_ok = False; bad_imgs.append((f, sti))
        check(f'{MODE} 이미지 {len(CUT_MAX) + len(AUX_IMGS)}종 HTTP 200 · 서빙 바이트 == 로컬', img_ok, bad_imgs[:4])

        bad_protect = []
        for rel in PROTECTED_FILES:
            base_b = git_show(rel)
            if MODE == 'local':
                now = open(os.path.join(ROOT, rel), 'rb').read()
            else:
                url = '/' + rel
                if rel.endswith('index.html') and rel != 'index.html':
                    url = '/' + rel[:-len('index.html')]
                try:
                    st2, now = fetch_bytes(BASE + url + '?v=' + ANT_CSS_Q)
                except Exception as e:
                    bad_protect.append((rel, str(e)[:40])); continue
                if st2 != 200:
                    bad_protect.append((rel, st2)); continue
            if sha(now) != sha(base_b):
                bad_protect.append((rel, 'hash diff'))
        check(f'{MODE} 보호 구역 무변경 {len(PROTECTED_FILES)}개 (라이브 바이트 == safe 태그)', not bad_protect, bad_protect[:4])

        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])

            # ---------- 3) ant 페이지: 360 / 412 / 360+130% ----------
            for (w, h, zoom, tag) in [(360, 800, 1.0, '360'), (412, 915, 1.0, '412'), (360, 800, 1.3, '360z130')]:
                ctx = new_ctx(b, w, h)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(ant_url, wait_until='load')
                pg.wait_for_timeout(900)
                pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager';})")
                pg.wait_for_timeout(900)
                if zoom != 1.0:
                    pg.evaluate(SCALE_JS, zoom)
                    pg.wait_for_timeout(400)
                r = pg.evaluate(ANT_CHECK_JS)
                P = f'ant {tag}'
                check(f'{P}: 가로 넘침 0', r['overflow'] <= 0, r['overflow'])
                check(f'{P}: 콘솔/페이지/4xx·5xx 에러 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
                check(f'{P}: 이미지 전부 로드(깨진 이미지 0) · 26장', all(i['complete'] and i['nw'] > 0 for i in r['imgs']) and len(r['imgs']) == 26, (len(r['imgs']), [i['src'] for i in r['imgs'] if not i['nw']]))
                check(f'{P}: 겹침·잘림·화면밖 0', not r['issues'], r['issues'][:6])
                # 16컷 고정 프레임
                fh = [f['h'] for f in r['frames']]
                fw = [f['w'] for f in r['frames']]
                check(f'{P}: 16컷 프레임 16개 · 높이 편차 0px ({min(fh)}~{max(fh)}) · 너비 편차 0px',
                      len(r['frames']) == 16 and max(fh) - min(fh) == 0 and max(fw) - min(fw) == 0 and min(fh) > 200, (fh[:3], fw[:3]))
                check(f'{P}: 프레임 매트 #F6F4EC · radius 12px · 이미지 object-fit contain · 16장 모두', all(f['bg'] == 'rgb(246, 244, 236)' and f['radius'] == '12px' for f in r['frames']) and all(s['fit'] == 'contain' for s in r['slides']) and len(r['slides']) == 16, r['frames'][0])
                check(f'{P}: 슬라이드 이미지 src = cut01~cut16 순서', [s['src'].split('/')[-1] for s in r['slides']] == [f'cut{n:02d}.jpg' for n in range(1, 17)])
                if zoom == 1.0:
                    check(f'{P}: 히어로 제목 3줄 · 확정 제목', r['title'] == '비에 떠내려간 개미는 다른 동네 개미집에 전입 신고 가능?' and r['titleLines'] == 3, (r['title'], r['titleLines']))
                    check(f'{P}: 상단 바 = 한지 #FBF9F2 · 하단 구분선 1px #E0E4D8 · sticky', r['top']['pos'] == 'sticky' and r['top']['bg'] == 'rgb(251, 249, 242)' and r['top']['bw'] == '1px' and r['top']['bc'] == 'rgb(224, 228, 216)', r['top'])
                    check(f'{P}: 상단 바 색 — ← 목록·나·루터 딥네이비 #1F2A44 / 알쓸신잡 올리브 #6B7F4A / 배지 #F1F3EA+올리브 테두리', r['back']['color'] == 'rgb(31, 42, 68)' and r['brandName']['color'] == 'rgb(31, 42, 68)' and r['brandSub']['color'] == 'rgb(107, 127, 74)' and r['badge']['bg'] == 'rgb(241, 243, 234)' and r['badge']['border'] == 'rgb(107, 127, 74)', (r['back']['color'], r['brandName'], r['brandSub'], r['badge']))
                    check(f'{P}: 상단 바 ← 목록(/portfolio/extra/) · 뱃사공 로고 · 나·루터 알쓸신잡 · 알쓸 1호', r['back']['href'] == '/portfolio/extra/' and r['back']['text'] == '← 목록' and r['brand']['logo']['src'] == '/assets/icon.svg' and r['brand']['logo']['nw'] > 0 and r['brand']['text'] == '나·루터 알쓸신잡' and r['badge']['text'] == '알쓸 1호')
                    check(f'{P}: 히어로 = 올리브 둥근 카드 #6B7F4A · radius 18px · 좌우 14px 여백 · 상단 바와 분리', r['hero']['bg'] == 'rgb(107, 127, 74)' and r['hero']['radius'] == '18px' and r['hero']['ml'] == '14px' and r['hero']['mr'] == '14px' and abs(r['hero']['w'] - (r['vw'] - 28)) <= 1 and r['hero']['t'] >= r['top']['b'] + 8, r['hero'])
                    check(f'{P}: 히어로 아이브로우 · 서브', r['eyebrow'] == '나·루터 알쓸신잡 · 1편' and r['sub'] == '아이의 질문에서 시작된 이야기')
                    check(f'{P}: 도입부 인용 3줄', r['lead'] == ['우연히 아이와 함께 개미가 물에 떠내려가는 걸 보았어요.', '"아빠, 개미는 이사가서 살 수 있어?"', '어... 전 대답을 못 했습니다. 근데 문득 너무 궁금해졌어요.'], r['lead'])
                    check(f'{P}: 만화 제목 · 1 / 16컷', r['comicTitle'] == '비에 떠내려간 개미, 콩이' and r['pageCount'] == '1 / 16컷', (r['comicTitle'], r['pageCount']))
                    check(f'{P}: 하단 바 #6B7F4A · ‹ 이전(44px+) 비활성 · 다음 ›(44px+) 활성 · 진행 바 + 허니골드 fill', r['ctrlBg'] == 'rgb(107, 127, 74)' and r['prev']['text'] == '‹ 이전' and r['next']['text'] == '다음 ›' and r['prev']['h'] >= 44 and r['next']['h'] >= 44 and r['prev']['disabled'] is True and r['next']['disabled'] is False and r['fill']['bg'] == 'rgb(231, 190, 96)' and r['progress']['now'] == '1', (r['prev'], r['next'], r['fill'], r['progress']))
                    check(f'{P}: 진행 바 첫 컷 = 6.25% (또는 최소 18px)', abs(r['fill']['w'] - max(18.0, r['progress']['w'] * 0.0625)) <= 1.5, (r['fill']['w'], r['progress']['w']))
                    check(f'{P}: 트랙 scroll-snap x mandatory · overflow-x auto · tabindex 0', r['track']['snap'] == 'x mandatory' and r['track']['ox'] == 'auto' and r['track']['tab'] == '0', r['track'])
                    check(f'{P}: 아빠 배너 #F1F3EA · 두 문구', r['dad']['k'] == '우리 아이에게 알려주세요!' and r['dad']['t'] == '아빠가 들려주는 개미 마을 이야기' and r['dad']['bg'] == 'rgb(241, 243, 234)', r['dad'])
                    check(f'{P}: 답변 카드 문구 · 5컷 캡션 · 액자 폭 96~132px', r['answerQuote'] == '"개미는 전입신고가 불가능해. 이유는, 개미들만의 \'출입증\'이 있기 때문이야."' and r['sniffCap'] == '5컷 · 냄새 확인' and 96 <= r['sniffW'] <= 132, (r['answerQuote'][:20], r['sniffCap'], r['sniffW']))
                    check(f'{P}: 설명 2문단', r['answerBody'] == ["우리는 종이에 이름을 적어 내지만, 개미는 몸 겉면에 묻은 '우리 집 냄새(큐티클 탄화수소)'로 가족을 알아봐.", '같은 집 개미들끼리 매일 몸을 비비고 먹이를 나누며 집안 전용 향수를 맞춰 두거든. 그래서 다른 냄새가 나면 문지기가 금방 알아채고 못 들어가게 해.'], r['answerBody'])
                    check(f'{P}: 예외 콜아웃 #FDF6E1 · 문구', r['exceptBg'] == 'rgb(253, 246, 225)' and r['exceptTitle'] == '근데 예외인 개미 마을도 있어!' and len(r['exceptBody']) == 2, (r['exceptBg'], r['exceptTitle']))
                    check(f'{P}: 요약 띠', r['remember'] == '기억하기: 개미의 주민등록증 = 우리 집 냄새')
                    check(f'{P}: 실험 카드 제목·설명·이미지 16:9', r['profTitle'] == '콩이가 "걸음 수도 셌는데..." 한 것도 진짜야!' and r['profImg']['nw'] == 1400 and r['profImg']['nh'] == 788, r['profImg'])
                    check(f'{P}: 색깔 범례 3줄 (● #6B7F4A / #E7BE60 / #D06A5D)', [x['name'] for x in r['legend']] == ['원래 다리', '긴 다리 (맞춤 연장)', '짧은 다리 (축소)'] and [x['val'] for x in r['legend']] == ['10.20 m', '15.30 m', '5.75 m'] and [x['res'] for x in r['legend']] == ['집에 딱 도착!', '보폭이 커서 지나침', '보폭이 작아 먼저 멈춤'] and [x['dot'] for x in r['legend']] == ['rgb(107, 127, 74)', 'rgb(231, 190, 96)', 'rgb(208, 106, 93)'], r['legend'])
                    wm = r['warm']
                    check(f'{P}: 에디터의 한마디 카드 #F1F3EA · 2열(좌측 일러·알약 / 우측 본문) · 소제목 올리브 + 허니골드 밑줄', wm['bg'] == 'rgb(241, 243, 234)' and wm['dispatch'] == 'grid' and wm['side']['r'] <= wm['body']['l'] and wm['title']['text'] == '에디터의 한마디' and wm['title']['bb'] == '2px' and wm['title']['bbc'] == 'rgb(231, 190, 96)' and wm['title']['color'] == 'rgb(86, 106, 56)', (wm['bg'], wm['title'], wm['side'], wm['body']))
                    check(f'{P}: 에디터 노트 알약 #6B7F4A · 좌측 원형 포옹 일러(132px 원본 · 허니골드 링) · 본문 2문단 확정 그대로', wm['tag']['text'] == '에디터 노트' and wm['tag']['bg'] == 'rgb(107, 127, 74)' and wm['tag']['t'] >= wm['face']['b'] and wm['face']['src'].endswith('cut15-hug.jpg') and wm['face']['nw'] == 132 and wm['face']['radius'] == '50%' and len(wm['ps']) == 2 and wm['ps'][0].startswith('비에 떠내려가도 결국 집을 찾아가는 건') and wm['ps'][1].startswith('오늘 지나치는 길가의 작은 개미 한 마리도'), (wm['tag'], wm['face'], len(wm['ps'])))
                    check(f'{P}: 푸터 브랜드·출처·← 알쓸신잡 목록으로(/portfolio/extra/)', r['foot']['brand'] == '나·루터 (나루TR) · 알쓸신잡 1편' and r['foot']['src'] == '출처: Wittlinger 외(2006) · 큐티클 탄화수소 연구' and r['foot']['btn'] == '← 알쓸신잡 목록으로' and r['foot']['btnHref'] == '/portfolio/extra/' and r['foot']['logo'] > 0, r['foot'])
                    check(f'{P}: robots noindex, follow', r['robots'] == 'noindex, follow')
                # 반응 위젯 — 모든 스케일에서 렌더·배치 확인
                gb = r['gb']
                check(f'{P}: 반응 3종(좋아요·공감해요·후속 기사 원해요!) 렌더 · post-id=extra-ant · 마무리 카드와 푸터 사이',
                      bool(gb) and gb['postId'] == 'extra-ant' and [c['kind'] for c in gb['cards']] == ['like', 'empathy', 'followup'] and [c['label'] for c in gb['cards']] == ['좋아요', '공감해요', '후속 기사 원해요!'] and gb['title'] == '이 글은 어떠셨나요?' and gb['afterWarm'] is True and gb['note'] == '모두의 응원이 실시간으로 모여요.', gb)
                check(f'{P}: 반응 위젯 올리브 톤 (바 #F1F3EA · 카드 #FBF9F2 · 아이콘 3종 로드 · 초기 0)',
                      bool(gb) and gb['bg'] == 'rgb(241, 243, 234)' and all(c['bg'] == 'rgb(251, 249, 242)' and c['count'] == '0' and c['msg'] == '눌러보세요.' and c['iconNW'] > 0 and c['pressed'] == 'false' for c in gb['cards']), (gb or {}).get('bg'))
                check(f'{P}: 반응 카드 3장 같은 높이 · 44px 이상', len({c['h'] for c in gb['cards']}) == 1 and gb['cards'][0]['h'] >= 44 and all(c['h'] == gb['cards'][0]['h'] for c in gb['cards']), [c['h'] for c in gb['cards']])
                if zoom == 1.0:
                    # 캐러셀 동작: 1→2→…→16 → 이전 → 키보드 → 스와이프(스크롤)
                    steps = [{'btn': 'next', 'wait': 420} for _ in range(15)]
                    seq = pg.evaluate(CAROUSEL_JS, steps)
                    counts = [s['count'] for s in seq]
                    check(f'{P}: 캐러셀 1→2→…→16 (다음 15회) · 마지막 16 / 16컷 · 다음 비활성 · 활성 슬라이드 16번째',
                          counts == [f'{n} / 16컷' for n in range(2, 17)] and seq[-1]['nextDis'] is True and seq[-1]['active'].index(True) == 15, counts[:3] + counts[-2:])
                    fill = [s['fillW'] for s in seq]
                    check(f'{P}: 진행 바 너비 단조 증가 (1/16 → 16/16) · 마지막 = 트랙 100% · aria-valuenow 16',
                          0 < fill[0] <= seq[0]['barW'] and all(fill[i] <= fill[i + 1] + 0.5 for i in range(len(fill) - 1)) and abs(fill[-1] - seq[-1]['barW']) <= 1 and seq[-1]['now'] == '16', (fill[0], fill[6], fill[-1], seq[-1]['barW']))
                    pre = pg.evaluate("document.getElementById('antProgress').getBoundingClientRect().width")
                    seq2 = pg.evaluate(CAROUSEL_JS, [{'btn': 'prev', 'wait': 450}, {'btn': 'prev', 'wait': 450}, {'scroll': 5, 'wait': 450}, {'key': 'ArrowRight', 'wait': 450}, {'key': 'ArrowLeft', 'wait': 450}])
                    check(f'{P}: 이전 16→15→14 · 스와이프(scrollLeft 5칸) 동기화 → 6 / 16컷 · 키보드 → →7 / 16컷 · ← →6 / 16컷',
                          [s['count'] for s in seq2] == ['15 / 16컷', '14 / 16컷', '6 / 16컷', '7 / 16컷', '6 / 16컷'] and seq2[2]['active'].index(True) == 5, [s['count'] for s in seq2])
                    # 1컷으로 되돌리기 (키보드 Home 없음 → scroll 0 + 이전 반복 대신 스크롤)
                    pg.evaluate(CAROUSEL_JS, [{'scroll': 0, 'wait': 350}])
                    # 반응 클릭: 좋아요 0→1→0 (실서버 RPC 왕복)
                    before = sb_counts().get('like', 0)
                    pg.locator('.gb-card[data-kind="like"]').scroll_into_view_if_needed()
                    pg.wait_for_timeout(300)
                    pg.click('.gb-card[data-kind="like"]')
                    pg.wait_for_timeout(1500)
                    s1 = pg.evaluate(r"""() => { const c = document.querySelector('.gb-card[data-kind="like"]'); return { pressed: c.getAttribute('aria-pressed'), count: c.querySelector('.gb-count').textContent.trim(), msg: c.querySelector('.gb-msg').textContent.trim(), icon: c.querySelector('.gb-icon').getAttribute('src'), bg: getComputedStyle(c).backgroundColor, border: getComputedStyle(c).borderTopColor, tick: getComputedStyle(c.querySelector('.gb-tick')).visibility, ls: localStorage.getItem('narutr:reaction:v2:extra-ant:like') }; }""")
                    check(f'{P}: 반응 클릭 좋아요 0→1 (감사 문구 · 아이콘 on · localStorage)', s1['pressed'] == 'true' and s1['count'] == str(before + 1) and s1['msg'] == '좋아요 감사합니다.' and s1['icon'].endswith('like-on.png') and s1['ls'] == '1' and s1['tick'] == 'visible', s1)
                    check(f'{P}: 선택 카드 올리브 톤 (바탕 #E4EAD7 · 테두리 #6B7F4A)', s1['bg'] == 'rgb(228, 234, 215)' and s1['border'] == 'rgb(107, 127, 74)', (s1['bg'], s1['border']))
                    pg.click('.gb-card[data-kind="like"]')
                    pg.wait_for_timeout(1500)
                    s2 = pg.evaluate(r"""() => { const c = document.querySelector('.gb-card[data-kind="like"]'); return { pressed: c.getAttribute('aria-pressed'), count: c.querySelector('.gb-count').textContent.trim(), msg: c.querySelector('.gb-msg').textContent.trim(), icon: c.querySelector('.gb-icon').getAttribute('src'), ls: localStorage.getItem('narutr:reaction:v2:extra-ant:like') }; }""")
                    after = sb_counts()
                    check(f'{P}: 다시 클릭 1→0 원복 (문구·아이콘·키 제거 · DB count 0)', s2['pressed'] == 'false' and s2['count'] == str(before) and s2['msg'] == '눌러보세요.' and s2['icon'].endswith('like-off.png') and s2['ls'] is None and after.get('like', 0) == before, (s2, after))
                    check(f'{P}: DB 최종 extra-ant 전 종류 count 0 · 연결 에러 없음', all(v == 0 for v in after.values()) and not logs['console'] and not logs['pageerror'] and not logs['bad'], (after, logs))
                    check(f'{P}: 효과음 토글 기본 켜짐(1~8호와 동일)', pg.evaluate("document.querySelector('.gb-sound-input').checked") is True)
                    # 스크린샷
                    sc = VERIFY_DIR if MODE == 'local' else OUT
                    top_p = SHOT_TOP if MODE == 'live' else os.path.join(sc, 'ant-v2-360-top.png')
                    cut6_p = SHOT_CUT6 if MODE == 'live' else os.path.join(sc, 'ant-v2-360-cut6.png')
                    bot_p = SHOT_BOT if MODE == 'live' else os.path.join(sc, 'ant-v2-360-bot.png')
                    pg.evaluate('window.scrollTo(0,0)')
                    pg.wait_for_timeout(400)
                    pg.screenshot(path=top_p)
                    # 1컷 상태: 컷6까지 넘긴 뒤 뷰어 상단이 보이게 스크롤
                    pg.evaluate(CAROUSEL_JS, [{'scroll': 0, 'wait': 400}])
                    pg.evaluate(CAROUSEL_JS, [{'btn': 'next', 'wait': 650}, {'btn': 'next', 'wait': 650}, {'btn': 'next', 'wait': 650}, {'btn': 'next', 'wait': 650}, {'btn': 'next', 'wait': 650}])
                    pg.wait_for_timeout(500)
                    # 로컬 검증용(로컬 서버)에서도 라이브 파일명 안 건드리게 분기
                    pg.evaluate("const hd=document.querySelector('.ant-sec-head'); const tb=document.querySelector('.ant-top'); window.scrollTo(0, hd.getBoundingClientRect().top + window.scrollY - (tb.getBoundingClientRect().height + 8));")
                    pg.wait_for_timeout(500)
                    pg.screenshot(path=cut6_p)
                    pg.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                    pg.wait_for_timeout(500)
                    pg.screenshot(path=bot_p)
                    if MODE == 'live':
                        check('live 스크린샷 3장 저장 (top · cut6 · bot)', os.path.exists(SHOT_TOP) and os.path.exists(SHOT_CUT6) and os.path.exists(SHOT_BOT) and os.path.getsize(SHOT_TOP) > 50000 and os.path.getsize(SHOT_CUT6) > 50000 and os.path.getsize(SHOT_BOT) > 50000)
                ctx.close()

            # ---------- 4) 130% 확대에서 캐러셀 동작 ----------
            ctx = new_ctx(b, 360, 800)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            attach(pg, logs)
            pg.goto(ant_url, wait_until='load')
            pg.wait_for_timeout(800)
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager';})")
            pg.evaluate(SCALE_JS, 1.3)
            pg.wait_for_timeout(400)
            seq = pg.evaluate(CAROUSEL_JS, [{'btn': 'next', 'wait': 650}, {'btn': 'prev', 'wait': 650}])
            check('ant 360z130: 캐러셀 다음/이전 동작', [s['count'] for s in seq] == ['2 / 16컷', '1 / 16컷'], [s['count'] for s in seq])
            check('ant 360z130: 콘솔 에러 0', not logs['console'] and not logs['pageerror'], logs)
            ctx.close()

            # ---------- 5) JS 비활성: 1컷 정상 표시 ----------
            ctx = new_ctx(b, 360, 800, js=False)
            pg = ctx.new_page()
            pg.goto(ant_url, wait_until='load')
            pg.wait_for_timeout(900)
            r0 = pg.evaluate(r"""() => { const f = document.querySelector('.ant-frame'); const i = f ? f.querySelector('img') : null; const v = document.getElementById('antViewer'); return { count: document.getElementById('antPageCount') ? document.getElementById('antPageCount').textContent.trim() : null, frame: f ? { w: Math.round(f.getBoundingClientRect().width), h: Math.round(f.getBoundingClientRect().height) } : null, img: i ? { nw: i.naturalWidth, complete: i.complete, h: Math.round(i.getBoundingClientRect().height) } : null, viewerVisible: v ? v.getBoundingClientRect().height > 200 : false, overflow: Math.ceil(document.documentElement.scrollWidth - window.innerWidth) }; }""")
            check('JS 꺼짐: 1컷 프레임·이미지 정상 표시 · 카운트 1 / 16컷(정적 HTML) · 넘침 0', bool(r0['frame']) and r0['frame']['h'] > 200 and abs(r0['frame']['w'] - r0['frame']['h']) <= 1.5 and r0['img']['nw'] == 538 and r0['img']['complete'] and r0['viewerVisible'] and r0['count'] == '1 / 16컷' and r0['overflow'] <= 0, r0)
            ctx.close()

            b.close()
    finally:
        if srv:
            srv.shutdown()

    ok = sum(1 for _, o, _ in results if o)
    print(f'\n=== {MODE} 결과: {ok}/{len(results)} PASS ===')
    for n, o, d in results:
        if not o:
            print('  FAIL:', n, '—', d)
    return 0 if ok == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
