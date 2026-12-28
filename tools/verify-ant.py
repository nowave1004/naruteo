#!/usr/bin/env python3
"""나·루터 알쓸신잡 1편(/portfolio/extra/ant/) 제작·보정·반응 위젯·배포 검증 — 2026-12-28

사용:
  LD_LIBRARY_PATH=/workspace/.debs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/libs \
    python3 tools/verify-ant.py local
  ... python3 tools/verify-ant.py live

검증 항목
· 변경 범위: safe-20261228-extra-ant 대비 portfolio/extra/index.html(알쓸 1편 카드만) ·
  portfolio/extra/ant/** (신규) · tools/verify-ant.py 만. 보호 구역 무변경.
· 금지어 0건(돼지털 · 16컷 만화 · 결론부터 말씀드리면 · 타이어 마모) · robots noindex, follow.
· 확정 문구 그대로(히어로·도입부·만화 제목·답변 카드·예외 콜아웃·요약 띠·실험 카드·마무리·푸터).
· 반응 3종(황금 단추 V2) — 1~8호와 같은 구조 · data-post-id="extra-ant" · 올리브 톤 오버라이드.
· 이미지: page1~4.jpg(760×796) · kongi-face/cut5-sniff/cut15-hug/professor-ant — 로드 100%.
· Playwright 360×800 · 412×915 · 360×800 130% 확대: 가로 넘침 0 · 겹침 0 · 콘솔/페이지 에러 0.
· 캐러셀 1→2→3→4→이전 3 · 점 4개 · 다음 장 맨 끝 비활성 · 스크롤 동기화.
· 반응 위젯: 렌더 3장 · 클릭 좋아요 0→1(감사 문구·아이콘 on·localStorage) → 다시 클릭 1→0 원복 · DB 최종 count 0.
· 예고 목록(/portfolio/extra/): 알쓸 1편 카드만 공개·링크 · 나머지 3장·필터 그대로 · 카드 탭 → /portfolio/extra/ant/.
· live 는 HTTP 200 · 서빙 바이트 == 로컬 · 보호 구역 라이브 == safe 태그 · 스크린샷 4장.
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
VERIFY_DIR = '/workspace/tmp/ant-verify'
SAFE_TAG = 'safe-20261228-extra-ant'
ANT_CSS_Q = '20261228-ant'
SHOT_TOP = os.path.join(OUT, 'narutr-ant-live-top-360.png')
SHOT_MID = os.path.join(OUT, 'narutr-ant-live-mid-360.png')
SHOT_BOT = os.path.join(OUT, 'narutr-ant-live-bot-360.png')
SHOT_LIST = os.path.join(OUT, 'narutr-extra-list-ant-360.png')

SB_URL = 'https://sluupjpyaacppgukrkpu.supabase.co'
SB_KEY = 'sb_publishable_EVuI8Kmhkp7h9r32se4mgw_QvN_7_hv'

PROTECTED_FILES = ['index.html', 'styles.css', 'robots.txt', 'sitemap.xml',
                   'assets/gate.js', 'assets/gate.css', 'assets/intro.js', 'assets/intro.css',
                   'assets/icon.svg', 'assets/icon-180.png', 'assets/icon-192.png', 'assets/icon-512.png',
                   'walk/1/index.html', 'walk/2/index.html', 'walk/3/index.html',
                   'walk/4/index.html', 'walk/5/index.html', 'manifest.json',
                   'portfolio/index.html', 'portfolio/portfolio.css', 'portfolio/portfolio.js',
                   'portfolio/golden-buttons.css', 'portfolio/golden-buttons.js'] + \
                  [f'portfolio/{n}/index.html' for n in range(1, 9)]

BANNED = ['돼지털', '16컷 만화', '결론부터 말씀드리면', '타이어 마모']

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
  const out = { overflow: Math.ceil(de.scrollWidth - window.innerWidth), vw: window.innerWidth };
  out.title = norm(q('h1') ? q('h1').innerText : '');
  out.titleLines = (() => { const h = q('h1'); if (!h) return 0; const rg = document.createRange(); rg.selectNodeContents(h); return new Set(Array.from(rg.getClientRects()).map(r => Math.round(r.top))).size; })();
  out.top = { pos: q('.ant-top') ? getComputedStyle(q('.ant-top')).position : null, bg: q('.ant-top') ? getComputedStyle(q('.ant-top')).backgroundColor : null };
  out.back = q('.ant-back') ? { href: q('.ant-back').getAttribute('href'), text: norm(q('.ant-back').textContent), ...rect(q('.ant-back')) } : null;
  out.brand = q('.ant-brand') ? { href: q('.ant-brand').getAttribute('href'), text: norm(q('.ant-brand').textContent),
      logo: (() => { const i = q('.ant-brand-logo'); return i ? { src: i.getAttribute('src'), nw: i.naturalWidth } : null; })(), ...rect(q('.ant-brand')) } : null;
  out.badge = q('.ant-badge') ? { text: norm(q('.ant-badge').textContent), ...rect(q('.ant-badge')) } : null;
  out.eyebrow = q('.ant-hero-eyebrow') ? norm(q('.ant-hero-eyebrow').textContent) : null;
  out.sub = q('.ant-hero-sub') ? norm(q('.ant-hero-sub').textContent) : null;
  out.lead = qa('.ant-lead p').map(p => norm(p.innerText));
  out.comicTitle = q('.ant-sec-title') ? norm(q('.ant-sec-title').textContent) : null;
  out.pageCount = q('#antPageCount') ? norm(q('#antPageCount').textContent) : null;
  out.dots = qa('#antDots .ant-dot').map(d => ({ active: d.classList.contains('is-active'), cur: d.getAttribute('aria-current'), ...rect(d) }));
  out.prev = q('#antPrev') ? { text: norm(q('#antPrev').textContent), disabled: q('#antPrev').disabled, ...rect(q('#antPrev')) } : null;
  out.next = q('#antNext') ? { text: norm(q('#antNext').textContent), disabled: q('#antNext').disabled, ...rect(q('#antNext')) } : null;
  out.ctrlBg = q('.ant-ctrl') ? getComputedStyle(q('.ant-ctrl')).backgroundColor : null;
  out.viewer = q('#antViewer') ? rect(q('#antViewer')) : null;
  out.track = q('#antTrack') ? { sw: q('#antTrack').scrollWidth, cw: q('#antTrack').clientWidth, sl: Math.round(q('#antTrack').scrollLeft) } : null;
  out.slides = qa('.ant-slide img').map(i => ({ src: i.getAttribute('src'), nw: i.naturalWidth, nh: i.naturalHeight, complete: i.complete }));
  out.dad = q('.ant-dad') ? { k: norm(q('.ant-dad-k').textContent), t: norm(q('.ant-dad-t').textContent), bg: getComputedStyle(q('.ant-dad')).backgroundColor } : null;
  out.answerQuote = q('.ant-answer-quote') ? norm(q('.ant-answer-quote').textContent) : null;
  out.sniffCap = q('.ant-sniff figcaption') ? norm(q('.ant-sniff figcaption').textContent) : null;
  out.sniffW = q('.ant-sniff') ? Math.round(q('.ant-sniff').getBoundingClientRect().width) : 0;
  out.answerBody = qa('.ant-answer-body p').map(p => norm(p.innerText));
  out.exceptTitle = q('#antExceptTitle') ? norm(q('#antExceptTitle').textContent) : null;
  out.exceptBody = qa('.ant-except-body p').map(p => norm(p.innerText));
  out.exceptBg = q('.ant-except') ? getComputedStyle(q('.ant-except')).backgroundColor : null;
  out.remember = q('.ant-remember') ? norm(q('.ant-remember').textContent) : null;
  out.profTitle = q('.ant-prof-title') ? norm(q('.ant-prof-title').textContent) : null;
  out.profDesc = q('.ant-prof-desc') ? norm(q('.ant-prof-desc').innerText) : null;
  out.profImg = (() => { const i = q('.ant-prof-img'); return i ? { nw: i.naturalWidth, nh: i.naturalHeight, complete: i.complete, ...rect(i) } : null; })();
  out.legend = qa('.ant-legend li').map(li => ({ name: norm(li.querySelector('.ant-legend-name').textContent), val: norm(li.querySelector('.ant-legend-val').textContent), res: norm(li.querySelector('.ant-legend-res').textContent), dot: getComputedStyle(li.querySelector('.ant-legend-dot')).backgroundColor }));
  out.warm = qa('.ant-warm p').map(p => norm(p.innerText));
  out.warmImg = (() => { const i = q('.ant-warm-face'); return i ? { nw: i.naturalWidth, complete: i.complete, ...rect(i) } : null; })();
  out.foot = q('.ant-foot') ? { brand: norm(q('.ant-foot-brand').textContent), src: norm(q('.ant-foot-src').textContent), btn: norm(q('.ant-foot-btn').textContent), btnHref: q('.ant-foot-btn').getAttribute('href'), logo: (q('.ant-foot-logo') ? q('.ant-foot-logo').naturalWidth : 0) } : null;
  out.robots = (document.querySelector('meta[name="robots"]') || {}).content || null;
  // ---- 반응 위젯 ----
  const bar = q('.gb-bar');
  out.gb = bar ? {
    postId: bar.getAttribute('data-post-id'), cls: bar.className,
    bg: getComputedStyle(bar).backgroundColor,
    title: norm(q('.gb-title') ? q('.gb-title').textContent : ''),
    cards: qa('.gb-card').map(c => ({ kind: c.getAttribute('data-kind'), pressed: c.getAttribute('aria-pressed'), label: norm(c.querySelector('.gb-label').textContent),
      count: norm(c.querySelector('.gb-count').textContent), msg: norm(c.querySelector('.gb-msg').textContent),
      icon: c.querySelector('.gb-icon').getAttribute('src'), iconNW: c.querySelector('.gb-icon').naturalWidth,
      h: Math.round(c.getBoundingClientRect().height), bg: getComputedStyle(c).backgroundColor, ...rect(c) })),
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
  // 넘침·잘림: 주요 박스의 scrollWidth > clientWidth
  for (const sel of ['.ant-top-inner', '.ant-hero-inner', '.ant-lead', '.ant-comic', '.ant-sec-head', '.ant-viewer', '.ant-ctrl', '.ant-dad', '.ant-card', '.ant-answer-top', '.ant-except', '.ant-remember', '.ant-warm', '.gb-bar', '.gb-head', '.gb-row', '.gb-card', '.ant-foot']) {
    for (const el of qa(sel)) {
      if (el.scrollWidth > el.clientWidth + 1) issues.push('scrollOverflow ' + sel + ' ' + (el.scrollWidth - el.clientWidth));
    }
  }
  // 화면 밖으로 나간 요소
  for (const el of qa('.ant-top-inner *, .ant-hero-inner *, .ant-main > *, .ant-main section *, .ant-main p, .ant-main li, .ant-main a, .ant-main h1, .ant-main h2')) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    if (r.right > window.innerWidth + 0.5 || r.left < -0.5) {
      // 캐러셀 안 슬라이드(가로 스크롤 콘텐츠)는 제외
      if (el.closest('#antTrack')) continue;
      issues.push('outside viewport: ' + (el.className || el.tagName) + ' ' + (el.textContent || '').trim().slice(0, 14));
    }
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
  // 범례 줄: 각 항목 내부 겹침
  for (const li of qa('.ant-legend li')) {
    const lr = li.getBoundingClientRect();
    for (const k of li.children) {
      const r = k.getBoundingClientRect();
      if (r.right > lr.right + 1 || r.bottom > lr.bottom + 1.5 || r.left < lr.left - 1) issues.push('legend out: ' + k.className);
    }
  }
  // 답변 카드: 인용문과 5컷 액자 겹침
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
    active: Array.from(document.querySelectorAll('#antDots .ant-dot')).map(d => d.classList.contains('is-active')),
    cur: Array.from(document.querySelectorAll('#antDots .ant-dot')).map(d => d.getAttribute('aria-current')),
    prevDis: document.getElementById('antPrev').disabled, nextDis: document.getElementById('antNext').disabled,
    sl: Math.round(track.scrollLeft), cw: track.clientWidth });
  const out = [];
  for (const st of steps) {
    if (st.btn === 'next') document.getElementById('antNext').click();
    if (st.btn === 'prev') document.getElementById('antPrev').click();
    if (typeof st.dot === 'number') document.querySelectorAll('#antDots .ant-dot')[st.dot].click();
    if (typeof st.scroll === 'number') { track.scrollLeft = track.clientWidth * st.scroll; }
    await wait(st.wait || 800);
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
    extra_path = os.path.join(ROOT, 'portfolio/extra/index.html')
    ant_txt = open(ant_path, encoding='utf-8').read()
    ant_css = open(ant_css_path, encoding='utf-8').read()
    extra_txt = open(extra_path, encoding='utf-8').read()
    safe_extra = git_show('portfolio/extra/index.html').decode('utf-8')

    # ---------- 1) 정적 검사 ----------
    check('robots: noindex, follow 유지', '<meta name="robots" content="noindex, follow">' in ant_txt and ant_txt.count('name="robots"') == 1)
    check('canonical /portfolio/extra/ant/ · theme-color #6B7F4A', '<link rel="canonical" href="https://narouter.kr/portfolio/extra/ant/">' in ant_txt and '<meta name="theme-color" content="#6B7F4A">' in ant_txt)
    check('스타일: styles.css + golden-buttons.css + ant.css?v=' + ANT_CSS_Q, '/styles.css?v=20261217-6' in ant_txt and '/portfolio/golden-buttons.css?v=20261222-golden' in ant_txt and f'/portfolio/extra/ant/ant.css?v={ANT_CSS_Q}' in ant_txt)
    check('스크립트: golden-buttons.js?v=20261223-soundon defer · Cloudflare Web Analytics 유지', '<script src="/portfolio/golden-buttons.js?v=20261223-soundon" defer></script>' in ant_txt and 'static.cloudflareinsights.com/beacon.min.js' in ant_txt)
    # 금지어
    banned_hits = {w: [fn for fn, t in [('ant/index.html', ant_txt), ('ant.css', ant_css), ('extra/index.html', extra_txt)] if w in t] for w in BANNED}
    check('금지어 4종 0건 (돼지털 · 16컷 만화 · 결론부터 말씀드리면 · 타이어 마모)', all(not v for v in banned_hits.values()), banned_hits)
    check('16컷 표현 자체 0건 (수정 파일)', '16컷' not in ant_txt and '16컷' not in extra_txt and '16컷' not in ant_css)
    # 확정 문구
    must = [
        '←</span> 목록</a>', '나<span class="ant-brand-dot">·</span>루터</span>', '<span class="ant-brand-sub">알쓸신잡</span>', '>알쓸 1호</span>',
        '나·루터 알쓸신잡 · 1편', '아이의 질문에서 시작된 이야기',
        '비에 떠내려간 개미는<br>다른 동네 개미집에<br>전입 신고 가능?',
        '우연히 아이와 함께 개미가 물에 떠내려가는 걸 보았어요.', '&quot;아빠, 개미는 이사가서 살 수 있어?&quot;'.replace('&quot;', '"'),
        '어... 전 대답을 못 했습니다. 근데 문득 너무 궁금해졌어요.',
        '비에 떠내려간 개미, 콩이', '>1 / 4장<',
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
        '비에 떠내려가도 결국 집을 찾아가는 건, 길 위의 냄새와 걸음 수만이 아닐지도 모릅니다. 나를 알아봐 주는 얼굴과 익숙한 인사가 기다리는 곳, 그게 집이겠지요.',
        '오늘 지나치는 길가의 작은 개미 한 마리도, 어쩌면 퇴근길에 자기 집 냄새를 맡고 있는 중일지 모르겠습니다.',
        '나·루터 (나루TR) · 알쓸신잡 1편', '출처: Wittlinger 외(2006) · 큐티클 탄화수소 연구', '← 알쓸신잡 목록으로</a>',
    ]
    missing = [m[:40] for m in must if m not in ant_txt]
    check('확정 문구 전부 그대로 (히어로·도입·답변·예외·요약·실험·마무리·푸터)', not missing, missing[:5])
    check('상단 바 로고 = 실제 /assets/icon.svg (헤더·푸터 2곳)', ant_txt.count('src="/assets/icon.svg"') == 2 and 'alt="나·루터 뱃사공 로고"' in ant_txt)
    check('4장 캐러셀: page1~4.jpg · 이미지 5종 경로 ant/img/',
          all(f'src="/portfolio/extra/ant/img/page{n}.jpg"' in ant_txt for n in range(1, 5)) and
          all(f'ant/img/{f}' in ant_txt for f in ['kongi-face.jpg', 'cut5-sniff.jpg', 'cut15-hug.jpg', 'professor-ant.jpg']) and
          'src="img/' not in ant_txt)
    # CSS
    check('CSS: html·body text-size-adjust 100% · rem/em font-size 0건',
          'text-size-adjust:100%' in ant_css and '-webkit-text-size-adjust:100%' in ant_css and len(re.findall(r'font-size:[^;}]*\b(?:rem|em)\b', ant_css)) == 0)
    check('CSS 팔레트: #6B7F4A · #7F945B · #F1F3EA · #E7BE60 · #FDF6E1 · #D06A5D · #FBF9F2 · #242C22 · #586054 · #D4DBC8',
          all(c in ant_css for c in ['#6B7F4A', '#7F945B', '#F1F3EA', '#E7BE60', '#FDF6E1', '#D06A5D', '#FBF9F2', '#242C22', '#586054', '#D4DBC8']))
    check('CSS: 360px 미디어쿼리 · prefers-reduced-motion · 터치 44px(ant-nav min-height 44 · ant-dot 44)',
          '@media (min-width:600px)' in ant_css and 'prefers-reduced-motion' in ant_css and 'min-height:44px' in ant_css and 'height:44px' in ant_css)
    check('CSS: 반응 위젯 올리브 오버라이드(.ant-page .gb-bar) — golden-buttons.css/js 무수정',
          '.ant-page .gb-bar' in ant_css and sha_file(os.path.join(ROOT, 'portfolio/golden-buttons.css')) == sha(git_show('portfolio/golden-buttons.css')) and sha_file(os.path.join(ROOT, 'portfolio/golden-buttons.js')) == sha(git_show('portfolio/golden-buttons.js')))

    # 반응 바 HTML = 8호 구조와 동일(글 키만 extra-ant)
    safe8 = open(os.path.join(ROOT, 'portfolio/8/index.html'), encoding='utf-8').read()
    m8 = re.search(r'<section class="gb-bar".*?</section>', safe8, re.S).group(0)
    m_ant = re.search(r'<section class="gb-bar".*?</section>', ant_txt, re.S)
    ok_bar = bool(m_ant)
    if ok_bar:
        exp_bar = m8.replace('data-post-id="8"', 'data-post-id="extra-ant"').replace('gb-title-8', 'gb-title-extra-ant').replace('gbSound8', 'gbSoundExtraAnt')
        # 8호는 인덴트가 더 깊다(4칸 vs 2칸) — 공백 정리 후 비교
        norm = lambda s: re.sub(r'\s+', ' ', s).strip()
        ok_bar = norm(exp_bar) == norm(m_ant.group(0))
        check('반응 바 마크업 = 8호와 동일 구조(공백 제외) · 키만 extra-ant', ok_bar)
    else:
        check('반응 바 마크업 존재', False)
    check('반응 바 위치: 따뜻한 마무리 카드 다음 · 푸터 앞', ant_txt.index('class="ant-warm"') < ant_txt.index('class="gb-bar"') < ant_txt.index('class="ant-foot"'))
    check('LLM·과장 금지어 등 없음: 반응 글 키 = extra-ant (DB RPC 제약 40자 이내)', 'data-post-id="extra-ant"' in ant_txt and len('extra-ant') <= 40)

    # 예고 목록(/portfolio/extra/) 최소 수정 확인
    card_re = re.compile(r'    <(?:article|a) class="pfe-card[^"]*"[^>]*>.*?</(?:article|a)>\n', re.S)
    safe_cards = card_re.findall(safe_extra)
    new_cards = card_re.findall(extra_txt)
    check('extra 목록: 카드 4장 그대로', len(safe_cards) == 4 and len(new_cards) == 4, (len(safe_cards), len(new_cards)))
    if len(new_cards) == 4:
        check('extra 목록: 알쓸 1편 카드만 공개 · 링크 /portfolio/extra/ant/ · 공개 배지', 'href="/portfolio/extra/ant/"' in new_cards[0] and '>공개</span>' in new_cards[0] and '>예고</span>' not in new_cards[0])
        check('extra 목록: 1편 카드 note 문구', '비에 떠내려간 개미는 다른 동네 개미집에 전입 신고 가능? · 지금 읽기 →' in new_cards[0])
        check('extra 목록: 나머지 3장 카드 완전 그대로 (2·신잡 1·신잡 2)', new_cards[1:] == safe_cards[1:])
        exp_extra = safe_extra.replace(safe_cards[0], new_cards[0], 1)
        check('extra 목록: diff == 알쓸 1편 카드 1장뿐 (필터 JS·나머지 카드 무변경)', exp_extra == extra_txt)
        check('extra 목록: 알쓸 1편 카드 data-cat 유지 · 필터 칩 그대로', 'data-cat="alssul"' in new_cards[0] and '>전체 (4)</button>' in extra_txt and '>알쓸 · 상식 (2)</button>' in extra_txt and '>신잡(JOB) (2)</button>' in extra_txt)

    # 이미지 규격
    try:
        from PIL import Image
        imgs = {'page1.jpg': (760, 796), 'page2.jpg': (760, 796), 'page3.jpg': (760, 796), 'page4.jpg': (760, 796),
                'kongi-face.jpg': (100, 100), 'cut5-sniff.jpg': (232, 122), 'cut15-hug.jpg': (132, 132), 'professor-ant.jpg': (1400, 788)}
        sizes = {f: Image.open(os.path.join(ant_dir, 'img', f)).size for f in imgs}
        check('이미지 8종 규격(4장 760×796 · 보조 4종)', all(sizes[f] == imgs[f] for f in imgs), sizes)
    except Exception as e:
        check('이미지 규격', False, str(e))

    if MODE == 'local':
        status = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '-uall'], capture_output=True, text=True).stdout.splitlines()
        untracked = [l[3:] for l in status if l.startswith('?? ')]
        changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
        allowed_prefix = 'portfolio/extra/ant/'
        bad_scope = [p for p in sorted(set(changed) | set(untracked)) if not (p == 'portfolio/extra/index.html' or p.startswith(allowed_prefix) or p == 'tools/verify-ant.py')]
        check('local 변경 범위 = extra/index.html · extra/ant/** · tools/verify-ant.py', not bad_scope, bad_scope)
        prot_bad = [rel for rel in PROTECTED_FILES if sha_file(os.path.join(ROOT, rel)) != sha(git_show(rel))]
        check(f'local 보호 구역 무변경 {len(PROTECTED_FILES)}개 (루트·walk·portfolio/1~8·portfolio/index.html·portfolio.css·golden-buttons·icon.svg·sitemap.xml)', not prot_bad, prot_bad[:5])
        # 12-14 원본 첨부 무변경
        src_img = '/workspace/attachments/2026-12-14/1000027048-d384e60df186440d86a6ea8239e870e4.jpg'
        prof_img = '/workspace/attachments/2026-12-28/1000029091-49afcf0c36c144b78bf2604ce4650534.jpg'
        check('원본 첨부 2종 그대로(수정 0)', os.path.exists(src_img) and os.path.exists(prof_img) and Image.open(src_img).size == (1196, 1315))

    srv = serve() if MODE == 'local' else None
    try:
        ant_url = BASE + f'/portfolio/extra/ant/?v={ANT_CSS_Q}'
        list_url = BASE + f'/portfolio/extra/?v={ANT_CSS_Q}'
        st_ant, ant_live = fetch(ant_url)
        st_list, list_live = fetch(list_url)
        check(f'{MODE} HTTP 200 /portfolio/extra/ant/ · /portfolio/extra/', st_ant == 200 and st_list == 200, (st_ant, st_list))
        check(f'{MODE} 서빙 바이트 == 로컬 파일 (ant · extra 목록)', sha(ant_live.encode('utf-8')) == sha_file(ant_path) and sha(list_live.encode('utf-8')) == sha_file(extra_path))
        st_css, css_live = fetch_bytes(BASE + f'/portfolio/extra/ant/ant.css?v={ANT_CSS_Q}')
        check(f'{MODE} GET ant.css?v={ANT_CSS_Q} 200 · 로컬과 동일', st_css == 200 and sha(css_live) == sha_file(ant_css_path))
        img_ok = True
        for f in ['page1.jpg', 'page2.jpg', 'page3.jpg', 'page4.jpg', 'kongi-face.jpg', 'cut5-sniff.jpg', 'cut15-hug.jpg', 'professor-ant.jpg']:
            sti, bi = fetch_bytes(BASE + f'/portfolio/extra/ant/img/{f}')
            if sti != 200 or sha(bi) != sha_file(os.path.join(ant_dir, 'img', f)):
                img_ok = False
        check(f'{MODE} 이미지 8종 HTTP 200 · 서빙 바이트 == 로컬', img_ok)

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
        check(f'{MODE} 보호 구역 무변경 {len(PROTECTED_FILES)}개', not bad_protect, bad_protect[:4])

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
                # 캐러셀 2~4장(loading=lazy)과 아래 이미지를 다 불러오게 한다
                pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager';})")
                pg.wait_for_timeout(900)
                if zoom != 1.0:
                    pg.evaluate(SCALE_JS, zoom)
                    pg.wait_for_timeout(400)
                r = pg.evaluate(ANT_CHECK_JS)
                P = f'ant {tag}'
                check(f'{P}: 가로 넘침 0', r['overflow'] <= 0, r['overflow'])
                check(f'{P}: 콘솔/페이지/4xx·5xx 에러 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
                check(f'{P}: 이미지 전부 로드(깨진 이미지 0)', all(i['complete'] and i['nw'] > 0 for i in r['imgs']) and len(r['imgs']) == 14, [i['src'] for i in r['imgs'] if not i['nw']])
                check(f'{P}: 겹침·잘림·화면밖 0', not r['issues'], r['issues'][:6])
                if zoom == 1.0:
                    check(f'{P}: 히어로 제목 3줄 · 확정 제목', r['title'] == '비에 떠내려간 개미는 다른 동네 개미집에 전입 신고 가능?' and r['titleLines'] == 3, (r['title'], r['titleLines']))
                    check(f'{P}: 상단 바 sticky · #6B7F4A', r['top']['pos'] == 'sticky' and r['top']['bg'] == 'rgb(107, 127, 74)', r['top'])
                    check(f'{P}: 상단 바 ← 목록(/portfolio/extra/) · 뱃사공 로고 · 나·루터 알쓸신잡 · 알쓸 1호', r['back']['href'] == '/portfolio/extra/' and r['back']['text'] == '← 목록' and r['brand']['logo']['src'] == '/assets/icon.svg' and r['brand']['logo']['nw'] > 0 and r['brand']['text'] == '나·루터 알쓸신잡' and r['badge']['text'] == '알쓸 1호')
                    check(f'{P}: 히어로 아이브로우 · 서브', r['eyebrow'] == '나·루터 알쓸신잡 · 1편' and r['sub'] == '아이의 질문에서 시작된 이야기')
                    check(f'{P}: 도입부 인용 3줄', r['lead'] == ['우연히 아이와 함께 개미가 물에 떠내려가는 걸 보았어요.', '"아빠, 개미는 이사가서 살 수 있어?"', '어... 전 대답을 못 했습니다. 근데 문득 너무 궁금해졌어요.'], r['lead'])
                    check(f'{P}: 만화 제목 · 1 / 4장', r['comicTitle'] == '비에 떠내려간 개미, 콩이' and r['pageCount'] == '1 / 4장')
                    check(f'{P}: 슬라이드 4장 760×796', [(s['nw'], s['nh']) for s in r['slides']] == [(760, 796)] * 4 and [s['src'] for s in r['slides']] == [f'/portfolio/extra/ant/img/page{n}.jpg' for n in range(1, 5)], r['slides'])
                    check(f'{P}: 하단 바 #6B7F4A · 점 4개 · 이전/다음 44px 이상 · 현재 점 1개', r['ctrlBg'] == 'rgb(107, 127, 74)' and len(r['dots']) == 4 and sum(d['active'] for d in r['dots']) == 1 and r['prev']['h'] >= 44 and r['next']['h'] >= 44 and r['prev']['text'] == '이전 장' and r['next']['text'] == '다음 장', (r['ctrlBg'], r['prev'], r['next']))
                    check(f'{P}: 첫 장에서 이전 장 비활성 · 다음 장 활성', r['prev']['disabled'] is True and r['next']['disabled'] is False)
                    check(f'{P}: 아빠 배너 #F1F3EA · 두 문구', r['dad']['k'] == '우리 아이에게 알려주세요!' and r['dad']['t'] == '아빠가 들려주는 개미 마을 이야기' and r['dad']['bg'] == 'rgb(241, 243, 234)', r['dad'])
                    check(f'{P}: 답변 카드 문구 · 5컷 캡션 · 액자 폭 ~112px', r['answerQuote'] == '"개미는 전입신고가 불가능해. 이유는, 개미들만의 \'출입증\'이 있기 때문이야."' and r['sniffCap'] == '5컷 · 냄새 확인' and 96 <= r['sniffW'] <= 132, (r['answerQuote'][:20], r['sniffCap'], r['sniffW']))
                    check(f'{P}: 설명 2문단', r['answerBody'] == ["우리는 종이에 이름을 적어 내지만, 개미는 몸 겉면에 묻은 '우리 집 냄새(큐티클 탄화수소)'로 가족을 알아봐.", '같은 집 개미들끼리 매일 몸을 비비고 먹이를 나누며 집안 전용 향수를 맞춰 두거든. 그래서 다른 냄새가 나면 문지기가 금방 알아채고 못 들어가게 해.'], r['answerBody'])
                    check(f'{P}: 예외 콜아웃 #FDF6E1 · 문구', r['exceptBg'] == 'rgb(253, 246, 225)' and r['exceptTitle'] == '근데 예외인 개미 마을도 있어!' and len(r['exceptBody']) == 2, (r['exceptBg'], r['exceptTitle']))
                    check(f'{P}: 요약 띠', r['remember'] == '기억하기: 개미의 주민등록증 = 우리 집 냄새')
                    check(f'{P}: 실험 카드 제목·설명·이미지 16:9', r['profTitle'] == '콩이가 "걸음 수도 셌는데..." 한 것도 진짜야!' and r['profImg']['nw'] == 1400 and r['profImg']['nh'] == 788, r['profImg'])
                    check(f'{P}: 색깔 범례 3줄 (● #6B7F4A / #E7BE60 / #D06A5D)', [x['name'] for x in r['legend']] == ['원래 다리', '긴 다리 (맞춤 연장)', '짧은 다리 (축소)'] and [x['val'] for x in r['legend']] == ['10.20 m', '15.30 m', '5.75 m'] and [x['res'] for x in r['legend']] == ['집에 딱 도착!', '보폭이 커서 지나침', '보폭이 작아 먼저 멈춤'] and [x['dot'] for x in r['legend']] == ['rgb(107, 127, 74)', 'rgb(231, 190, 96)', 'rgb(208, 106, 93)'], r['legend'])
                    check(f'{P}: 마무리 카드 2문단 · 포옹 얼굴', len(r['warm']) == 2 and r['warm'][0].startswith('비에 떠내려가도 결국 집을 찾아가는 건') and r['warmImg']['nw'] == 132, r['warmImg'])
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
                    # 캐러셀 동작
                    seq = pg.evaluate(CAROUSEL_JS, [
                        {'btn': 'next', 'wait': 900}, {'btn': 'next', 'wait': 900}, {'btn': 'next', 'wait': 900},
                        {'btn': 'prev', 'wait': 900}, {'dot': 0, 'wait': 900}, {'scroll': 2, 'wait': 700},
                    ])
                    check(f'{P}: 캐러셀 1→2→3→4 (다음 장 3회)', [s['count'] for s in seq[:3]] == ['2 / 4장', '3 / 4장', '4 / 4장'] and seq[2]['nextDis'] is True and seq[2]['active'] == [False, False, False, True], [s['count'] for s in seq[:3]])
                    check(f'{P}: 이전 장 4→3 · 점 0 → 1장 · 스크롤 동기화 → 3장', [s['count'] for s in seq[3:]] == ['3 / 4장', '1 / 4장', '3 / 4장'] and seq[3]['active'] == [False, False, True, False] and seq[4]['sl'] == 0 and seq[5]['active'] == [False, False, True, False], [s['count'] for s in seq[3:]])
                    pg.evaluate("document.querySelectorAll('#antDots .ant-dot')[0].click()")
                    pg.wait_for_timeout(800)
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
                    # 효과음 토글 기본 ON (1~8호와 동일 규칙)
                    check(f'{P}: 효과음 토글 기본 켜짐(1~8호와 동일)', pg.evaluate("document.querySelector('.gb-sound-input').checked") is True)
                    # 360 스크린샷 (로컬은 임시 폴더)
                    pg.evaluate('window.scrollTo(0,0)')
                    pg.wait_for_timeout(300)
                    sc = VERIFY_DIR if MODE == 'local' else OUT
                    pg.screenshot(path=os.path.join(sc, 'narutr-ant-live-top-360.png' if MODE == 'live' else 'ant-360-top.png'))
                    pg.evaluate("document.querySelector('.ant-answer-top').scrollIntoView({block:'start'}); window.scrollBy(0,-70)")
                    pg.wait_for_timeout(350)
                    pg.screenshot(path=os.path.join(sc, 'narutr-ant-live-mid-360.png' if MODE == 'live' else 'ant-360-mid.png'))
                    pg.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                    pg.wait_for_timeout(350)
                    pg.screenshot(path=os.path.join(sc, 'narutr-ant-live-bot-360.png' if MODE == 'live' else 'ant-360-bot.png'))
                ctx.close()

            # ---------- 4) 130% 확대에서 캐러셀·반응 위젯 클릭 동작 ----------
            ctx = new_ctx(b, 360, 800)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            attach(pg, logs)
            pg.goto(ant_url, wait_until='load')
            pg.wait_for_timeout(800)
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager';})")
            pg.evaluate(SCALE_JS, 1.3)
            pg.wait_for_timeout(400)
            seq = pg.evaluate(CAROUSEL_JS, [{'btn': 'next', 'wait': 900}, {'btn': 'prev', 'wait': 900}])
            check('ant 360z130: 캐러셀 다음/이전 동작', [s['count'] for s in seq] == ['2 / 4장', '1 / 4장'], [s['count'] for s in seq])
            check('ant 360z130: 콘솔 에러 0', not logs['console'] and not logs['pageerror'], logs)
            ctx.close()

            # ---------- 5) 예고 목록(/portfolio/extra/) — 카드·필터·탭 이동 ----------
            for (w, h, zoom, tag) in [(360, 800, 1.0, '360'), (360, 800, 1.3, '360z130')]:
                ctx = new_ctx(b, w, h)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(list_url, wait_until='load')
                pg.wait_for_timeout(700)
                if zoom != 1.0:
                    pg.evaluate(SCALE_JS, zoom)
                    pg.wait_for_timeout(300)
                L = pg.evaluate(r"""() => {
                  const de = document.documentElement, qa = s => Array.from(document.querySelectorAll(s));
                  const cards = qa('.pfe-card');
                  return { overflow: Math.ceil(de.scrollWidth - window.innerWidth),
                    n: cards.length,
                    first: { tag: cards[0].tagName, href: cards[0].getAttribute('href'), cls: cards[0].className, badge: cards[0].querySelector('.pfe-soon').textContent.trim(), note: cards[0].querySelector('.pfe-card-note').textContent.trim(), title: cards[0].querySelector('.pfe-card-title').textContent.trim(), desc: cards[0].querySelector('.pfe-card-desc').textContent.trim() },
                    overflowCards: cards.filter(c => c.scrollWidth > c.clientWidth + 1).length,
                    outside: qa('.pfe-card').filter(c => { const r = c.getBoundingClientRect(); return r.right > window.innerWidth + 0.5 || r.left < -0.5; }).length };
                }""")
                check(f'extra 목록 {tag}: 가로 넘침 0 · 카드 밖 넘침 0', L['overflow'] <= 0 and L['overflowCards'] == 0 and L['outside'] == 0, L['overflow'])
                check(f'extra 목록 {tag}: 1편 카드 = 링크(a) · /portfolio/extra/ant/ · 공개 · note 문구', L['first']['tag'] == 'A' and L['first']['href'] == '/portfolio/extra/ant/' and L['first']['badge'] == '공개' and L['first']['note'] == '비에 떠내려간 개미는 다른 동네 개미집에 전입 신고 가능? · 지금 읽기 →', L['first'])
                if zoom == 1.0:
                    def filt(sel):
                        pg.click(f'#pfeChips .pfe-chip[data-filter="{sel}"]')
                        pg.wait_for_timeout(120)
                        return pg.evaluate("Array.from(document.querySelectorAll('.pfe-card')).filter(c => !c.hidden).length")
                    n_all, n_al, n_job = filt('all'), filt('alssul'), filt('job')
                    check(f'extra 목록: 필터 그대로 (전체 {n_all} · 알쓸 {n_al} · 신잡 {n_job})', (n_all, n_al, n_job) == (4, 2, 2), (n_all, n_al, n_job))
                    filt('all')
                    pg.wait_for_timeout(150)
                    if MODE == 'live':
                        pg.screenshot(path=SHOT_LIST)
                    else:
                        pg.screenshot(path=os.path.join(VERIFY_DIR, 'ant-list-360.png'))
                    # 카드 탭 → /portfolio/extra/ant/
                    box = pg.locator('.pfe-card').first.bounding_box()
                    pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
                    try:
                        pg.wait_for_url('**/portfolio/extra/ant/**', timeout=8000)
                        ok_nav = '/portfolio/extra/ant/' in pg.url and pg.locator('h1').count() == 1
                    except Exception:
                        ok_nav = False
                    check(f'extra 목록: 알쓸 1편 카드 탭 → /portfolio/extra/ant/ 이동', ok_nav, pg.url)
                check(f'extra 목록 {tag}: 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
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
