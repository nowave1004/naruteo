#!/usr/bin/env python3
"""나·루터 7호 희망양산 아동급식카드 — 오해 방지 문구 수정 + 배지·요약 박스 폴리싱 검증 (2026-12-24)

사용:
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-meal7.py local
  LD_LIBRARY_PATH=/workspace/tmp-libs/libs python3 tools/verify-meal7.py live

검증 항목 (2차 폴리싱 — 복원점 safe-20261224-mealcard7-polish 대비)
· 대문 7호 배지 '12.31 마감' → '교체 안내' (스타일 유지 · 360·130% 1줄)
· 7호 요약 박스 리드: 첫 문장만 <strong> 17px/800, 뒤 안내 문장 .pf-yukha-lead-sub 14.5px/400/1.55
· 4쪽(/portfolio/, 6/, 7/, 8/) HTTP 200 (live 는 ?v=20261224-meal7b 포함) · 서빙 HTML == 로컬 파일 바이트
· 7호: title·og:title·twitter:title·JSON-LD headline·h1 = '희망양산 아동급식카드, 새해 전에 재발급받으세요'
  · 옛 제목('12월 31일 밤 11시 59분에 끝나요') 4쪽 0건
  · meta description·JSON-LD description: 기존 카드 사용만 12/31 23:59 종료(급식 지원 자체 종료 아님) ·
    12/25~27 연휴 · 12/28~31 주소지 행정복지센터 업무시간 확인 후 방문
  · og:image:alt 새 문구
  · 요약 박스: .pf-deadline 1개 '교체 안내' + 승인 문구 원문 · 언제 행 '기존 카드 사용 … / 방문 재발급은 12/28~31 평일 업무시간'
  · 옛 '마감 12/31'·'12월 31일까지입니다.' 0건 · 양산시 공식 보도자료 출처 2곳(요약 박스·출처 목록) · 출처 7개 유지
· 대문: JSON-LD name 새 제목 · 7호 카드 aria-label '7호 생활정보 전문 읽기 — 희망양산 급식카드 재발급 안내'
  · .pf-feat-title '희망양산 급식카드 재발급 안내' · 옛 대문 제목 0건 · 배지 줄(히트·12.31 마감) 유지
· 6·8호 하단 walk-more 7호 제목 새 제목
· 표지 원본(cover-mealcard.svg/.png) safe 태그 대비 바이트 동일 · 미변경
· 보호 구역(safe 태그 대비) 무변경: 본진 index.html·styles.css·robots·sitemap·walk/1~5·portfolio/1~5·
  portfolio.js·golden-buttons.*·assets/posts/mealcare-7/*(notice-hankki.jpg 포함)
· portfolio.css diff == 추가한 리드 폴리싱 블록뿐(기존 규칙 무변경)
· local diff == 승인된 변경뿐(대문·7호·portfolio.css·검증 스크립트)
· 360×800 DPR2 Playwright: 4쪽 콘솔/페이지 에러 0 · 4xx/5xx 0 · 가로 넘침 0 · 텍스트 넘침 0 · 이미지 로드
  · 7호 h1·요약 박스·육하원칙 6행·출처 링크 겹침/잘림 0 · 대문 7호 카드 제목 잘림 0
· 130% 글꼴 확대(모든 요소 font-size ×1.3) 모사: 4쪽 가로 넘침 0 · 글자·카드 밖 넘침 0 · 잘림 0
· 스크린샷: local → /workspace/tmp/meal7-verify/*.png · live → downloads/narutr-meal7b-home-360.png
  · downloads/narutr-meal7b-callout-360.png · downloads/narutr-meal7b-post-360.png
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
VERIFY_DIR = '/workspace/tmp/meal7-verify'
PORT = 8896
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
Q = '20261224-meal7b'
SAFE_TAG = 'safe-20261224-mealcard7-polish'
CSS_OLD_HOME = '/portfolio/portfolio.css?v=20261223-tapcue'
CSS_OLD_7 = '/portfolio/portfolio.css?v=20261223-fontdef'
CSS_NEW = '/portfolio/portfolio.css?v=20261224-meal7b'

OLD_TITLE = '희망양산 아동급식카드, 12월 31일 밤 11시 59분에 끝나요'
NEW_TITLE = '희망양산 아동급식카드, 새해 전에 재발급받으세요'
OLD_DESC = '기존 희망양산 아동급식카드는 2026년 12월 31일 23:59 종료 — 2027년 1월 1일부터 하나카드 아동급식 전용 IC카드로 바뀝니다. 재발급 방법, 웅상권 선한영향력가게 3곳, 덕계·평산·서창·소주 식사 가맹점 후보 30곳을 2026.12.21 확인 기준으로 정리했습니다. · 나·루터(나루TR) 공개 포트폴리오'
NEW_DESC = '기존 카드 사용만 2026년 12월 31일 23:59 종료(급식 지원 자체 종료 아님). 2027년 1월 1일부터 하나카드 아동급식 전용 IC카드로 개편. 12/25~27 연휴로 재발급은 12/28~31 중 주소지 행정복지센터 업무시간을 확인해 방문하세요. 재발급 방법, 웅상권 선한영향력가게 3곳, 덕계·평산·서창·소주 식사 가맹점 후보 30곳을 2026.12.21 확인 기준으로 정리했습니다. · 나·루터(나루TR) 공개 포트폴리오'
OLD_ALT = '7호 생활정보 — 희망양산 아동급식카드, 12월 31일 23시 59분 사용 종료, 2027년 1월 1일부터 하나카드 아동급식 전용 IC카드'
NEW_ALT = '7호 생활정보 — 희망양산 아동급식카드, 새해 전에 재발급받으세요 (기존 카드 사용은 2026년 12월 31일 23시 59분까지, 2027년 1월 1일부터 하나카드 아동급식 전용 IC카드)'
KEY_SENTENCE = '기존 카드 사용은 12/31 23:59까지입니다.'
SUB_SENTENCE = '급식 지원 자체가 끝나는 것은 아니며, 12/25~27 연휴로 방문 재발급은 12/28~31 중 주소지 행정복지센터 업무시간을 확인해 방문하세요.'
OLD_LEAD = '<p class="pf-yukha-lead"><span class="pf-deadline">교체 안내</span> 기존 카드 사용은 12/31 23:59까지입니다. 급식 지원 자체가 끝나는 것은 아니며, 12/25~27 연휴로 방문 재발급은 12/28~31 중 주소지 행정복지센터 업무시간을 확인해 방문하세요.</p>'
NEW_LEAD = '<p class="pf-yukha-lead"><span class="pf-deadline">교체 안내</span> <strong>기존 카드 사용은 12/31 23:59까지입니다.</strong> <span class="pf-yukha-lead-sub">급식 지원 자체가 끝나는 것은 아니며, 12/25~27 연휴로 방문 재발급은 12/28~31 중 주소지 행정복지센터 업무시간을 확인해 방문하세요.</span></p>'
LEAD_TEXT = '교체 안내 기존 카드 사용은 12/31 23:59까지입니다. 급식 지원 자체가 끝나는 것은 아니며, 12/25~27 연휴로 방문 재발급은 12/28~31 중 주소지 행정복지센터 업무시간을 확인해 방문하세요.'
OLD_BADGE_POLISH = '<span class="pf-feat-badge pf-feat-badge--deadline">12.31 마감</span>'
NEW_BADGE_POLISH = '<span class="pf-feat-badge pf-feat-badge--deadline">교체 안내</span>'
CSS_ANCHOR = '.pf-deadline{\n  display:inline-flex;'
CSS_ADDED = '''/* 2026-12-24 폴리싱 — 리드 첫 문장(기존 17px bold)만 강조, 뒤 안내 문장은 보통 굵기·작은 크기로 분리 */
.pf-callout .pf-yukha-lead strong{font-weight:800}
.pf-callout .pf-yukha-lead-sub{
  flex:1 1 100%;min-width:0;margin-top:1px;
  font-size:14.5px;font-weight:400;
  line-height:1.55;letter-spacing:-.01em;
  color:var(--navy);
}
'''
OLD_WHEN = '<div class="pf-yukha-row"><dt>언제</dt><dd>2026년 12월 31일 23시 59분까지</dd></div>'
NEW_WHEN = '<div class="pf-yukha-row"><dt>언제</dt><dd>기존 카드 사용 2026년 12월 31일 23시 59분까지 / 방문 재발급은 12/28~31 평일 업무시간</dd></div>'
WHEN_TEXT = '기존 카드 사용 2026년 12월 31일 23시 59분까지 / 방문 재발급은 12/28~31 평일 업무시간'
OLD_FEAT = '<span class="pf-feat-title">희망양산 급식카드 12.31 마감</span>'
NEW_FEAT = '<span class="pf-feat-title">희망양산 급식카드 재발급 안내</span>'
OLD_ARIA = 'aria-label="7호 생활정보 전문 읽기 — 희망양산 급식카드 12.31 마감"'
NEW_ARIA = 'aria-label="7호 생활정보 전문 읽기 — 희망양산 급식카드 재발급 안내"'
OLD_WALK_MORE = '<span class="walk-more-name">희망양산 아동급식카드, 12월 31일 밤 11시 59분에 끝나요</span>'
NEW_WALK_MORE = '<span class="walk-more-name">희망양산 아동급식카드, 새해 전에 재발급받으세요</span>'
OFFICIAL = 'https://www.yangsan.go.kr/portal/saeol/news/view.do?mid=0105010000&newsEpctNo=28766'

PAGES = ['/portfolio/', '/portfolio/6/', '/portfolio/7/', '/portfolio/8/']
PROTECTED_FILES = ['index.html', 'styles.css', 'robots.txt', 'sitemap.xml',
                   'walk/1/index.html', 'walk/2/index.html', 'walk/3/index.html',
                   'walk/4/index.html', 'walk/5/index.html',
                   'portfolio/1/index.html', 'portfolio/2/index.html', 'portfolio/3/index.html',
                   'portfolio/4/index.html', 'portfolio/5/index.html',
                   'portfolio/portfolio.js',
                   'portfolio/golden-buttons.css', 'portfolio/golden-buttons.js',
                   'assets/posts/mealcare-7/cover-mealcard.svg', 'assets/posts/mealcare-7/cover-mealcard.png',
                   'assets/posts/mealcare-7/notice-hankki.jpg']
ALLOWED_CHANGED = {'portfolio/index.html', 'portfolio/7/index.html', 'portfolio/portfolio.css',
                   'tools/verify-meal7.py'}

SHOT_HOME = os.path.join(OUT, 'narutr-meal7b-home-360.png')
SHOT_POST = os.path.join(OUT, 'narutr-meal7b-post-360.png')
SHOT_CALLOUT = os.path.join(OUT, 'narutr-meal7b-callout-360.png')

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
  for (const el of els) {
    const cs = getComputedStyle(el);
    base.push(parseFloat(cs.fontSize));
  }
  els.forEach((el, i) => { el.style.setProperty('font-size', (base[i] * factor).toFixed(2) + 'px', 'important'); });
  return els.length;
}"""

ZOOM_OVERFLOW_JS = """() => {
  const vw = window.innerWidth;
  const vOver = Math.ceil(document.documentElement.scrollWidth - vw);
  const out = [];
  const sel = '.pf-card, .pf-chip, .pf-chip span, .pf-feat-badge, .pf-badge-flag, .pf-feat-title, .pf-feat-desc, .pf-feat-meta,' +
    '.pf-row-title, .pf-row-tag, .pf-row-meta, .walk-title, .walk-sub, .walk-eyebrow, .walk-more-name, .walk-more-no,' +
    '.pf-yukha-title, .pf-yukha-lead, .pf-deadline, .pf-yukha-row dt, .pf-yukha-row dd, .pf-yukha-src, .pf-sources li, .pf-note, .walk-ending, .gb-label';
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    const box = el.closest('.pf-card, .pf-chip, .pf-yukha, .walk-article, .gb-card, .walk-more-card');
    const br = box ? box.getBoundingClientRect() : null;
    const badView = r.right > vw + 1 || r.left < -1;
    let badBox = false;
    if (br) badBox = r.right > Math.round(br.right) + 1 || r.left < Math.round(br.left) - 1;
    if (badView || badBox) out.push({cls: el.className, text: (el.textContent || '').trim().slice(0, 20), left: Math.round(r.left), right: Math.round(r.right)});
  }
  const clipped = [];
  for (const c of document.querySelectorAll('.pf-feat-title, .pf-feat-meta, .pf-row-title, .pf-row-meta, .pf-chip, .walk-title, .pf-yukha-lead')) {
    const cs = getComputedStyle(c);
    if (c.scrollWidth > c.clientWidth + 1 && cs.overflow !== 'visible') clipped.push(c.className);
  }
  const cardOver = [];
  for (const c of document.querySelectorAll('.pf-feat, .pf-row, .pf-yukha')) {
    if (c.scrollWidth > c.clientWidth + 1) cardOver.push({cls: c.className, sw: c.scrollWidth, cw: c.clientWidth});
  }
  return {vOver, out, clipped, cardOver};
}"""

CARD7_JS = """() => {
  const c = document.querySelector('.pf-card.pf-feat[href="/portfolio/7/"]');
  if (!c) return null;
  const t = c.querySelector('.pf-feat-title');
  const tr = t.getBoundingClientRect();
  const badges = c.querySelector('.pf-feat-badges');
  const aria = c.getAttribute('aria-label');
  const dl = c.querySelector('.pf-feat-badge--deadline');
  const dlcs = dl ? getComputedStyle(dl) : null;
  const dlr = dl ? dl.getBoundingClientRect() : null;
  const hit = c.querySelector('.pf-badge-flag');
  const hitr = hit ? hit.getBoundingClientRect() : null;
  const dlLh = dlcs ? parseFloat(dlcs.lineHeight) : null;
  return {
    aria, title: t.textContent.trim(), titleH: Math.round(tr.height), titleW: Math.round(tr.width),
    titleClipped: t.scrollHeight > t.clientHeight + 1 || t.scrollWidth > t.clientWidth + 1,
    badgeText: badges ? badges.textContent.replace(/\\s+/g, ' ').trim() : null,
    badge: dl ? dl.textContent.trim() : null,
    badgeFs: dlcs ? dlcs.fontSize : null, badgeFw: dlcs ? dlcs.fontWeight : null,
    badgeBorder: dlcs ? dlcs.borderTopWidth + ' ' + dlcs.borderTopColor : null,
    badgeH: dlr ? Math.round(dlr.height) : null, badgeLh: dlLh,
    badgeOneLine: dlr && dlcs ? dlr.height < dlLh * 1.5 : false,
    badgeInsideCard: dlr ? (dlr.left >= tr.left - 1 && dlr.right <= c.getBoundingClientRect().right + 1) : false,
    hitAndBadgeSameRow: dlr && hitr ? Math.abs(dlr.top - hitr.top) < 6 : false,
    deadlineCount: document.querySelectorAll('.pf-feat-badge--deadline').length,
    oldDeadline: document.body.textContent.includes('12.31 마감'),
    insideCard: (() => { const cr = c.getBoundingClientRect(); return tr.left >= cr.left - 1 && tr.right <= cr.right + 1; })(),
  };
}"""

POST7_JS = """() => {
  const h1 = document.getElementById('walk7-title');
  const sub = document.querySelector('.walk-sub');
  const lead = document.querySelector('.pf-yukha-lead');
  const call = document.querySelector('.pf-yukha');
  const deadline = document.querySelector('.pf-deadline');
  const rows = [...document.querySelectorAll('.pf-yukha-row')];
  const when = rows.find(r => r.querySelector('dt') && r.querySelector('dt').textContent.trim() === '언제');
  const srcLink = document.querySelector('.pf-sources a[href*="newsEpctNo=28766"]');
  const callSrcLink = document.querySelector('.pf-yukha-src a[href*="newsEpctNo=28766"]');
  const src = document.querySelector('.pf-sources');
  const r = el => { const b = el.getBoundingClientRect(); return {l: Math.round(b.left), r: Math.round(b.right), t: Math.round(b.top), b: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height)}; };
  const cr = call ? call.getBoundingClientRect() : null;
  const insideCall = el => { if (!el || !cr) return false; const b = el.getBoundingClientRect(); return b.top >= cr.top - 1 && b.bottom <= cr.bottom + 1 && b.left >= cr.left - 1 && b.right <= cr.right + 1; };
  const hb = h1 ? h1.getBoundingClientRect() : null;
  const sb = sub ? sub.getBoundingClientRect() : null;
  const lb = lead ? lead.getBoundingClientRect() : null;
  const key = lead ? lead.querySelector('strong') : null;
  const subx = lead ? lead.querySelector('.pf-yukha-lead-sub') : null;
  const kcs = key ? getComputedStyle(key) : null;
  const scs = subx ? getComputedStyle(subx) : null;
  const kb = key ? key.getBoundingClientRect() : null;
  const sxb = subx ? subx.getBoundingClientRect() : null;
  return {
    h1: h1 ? h1.textContent : null, sub: sub ? sub.textContent : null,
    lead: lead ? lead.textContent : null, deadline: deadline ? deadline.textContent : null,
    deadlineCount: document.querySelectorAll('.pf-deadline').length,
    keyText: key ? key.textContent : null, keyFs: kcs ? kcs.fontSize : null, keyFw: kcs ? kcs.fontWeight : null,
    keyInsideCall: insideCall(key),
    subText: subx ? subx.textContent : null, subFs: scs ? scs.fontSize : null, subFw: scs ? scs.fontWeight : null,
    subLhRatio: scs ? +(parseFloat(scs.lineHeight) / parseFloat(scs.fontSize)).toFixed(3) : null,
    subInsideCall: insideCall(subx), subBelowKey: (kb && sxb) ? sxb.top >= kb.bottom - 1 : false,
    subAboveList: sxb && rows.length ? sxb.bottom <= rows[0].getBoundingClientRect().top + 1 : false,
    keyLines: kb && kcs ? +(kb.height / parseFloat(kcs.lineHeight)).toFixed(2) : null,
    subLines: sxb && scs ? +(sxb.height / parseFloat(scs.lineHeight)).toFixed(2) : null,
    when: when ? when.querySelector('dd').textContent : null,
    rowCount: rows.length,
    leadInsideCall: insideCall(lead), deadlineInsideCall: insideCall(deadline),
    rowsInsideCall: rows.every(insideCall),
    h1AboveCall: hb && cr ? (hb.bottom <= cr.top + 1) : false,
    h1AboveLead: hb && lb ? (hb.bottom <= lb.top + 1) : false,
    leadAboveList: lb && rows.length ? (lb.bottom <= rows[0].getBoundingClientRect().top + 1) : false,
    leadLines: lead ? Math.round(lb.height / parseFloat(getComputedStyle(lead).lineHeight)) : 0,
    deadlineOneLine: deadline ? deadline.getBoundingClientRect().height < 26 : false,
    h1Rect: h1 ? r(h1) : null, callRect: call ? r(call) : null, leadRect: lead ? r(lead) : null,
    srcCount: src ? src.querySelectorAll('li').length : 0,
    officialInCall: !!callSrcLink, officialInSources: !!srcLink,
    oldBadge: document.body.innerHTML.includes('마감 12/31'),
  };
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


def scroll_all(pg, has_reader):
    for _ in range(90):
        if has_reader:
            done = pg.evaluate("""() => { const b=document.getElementById('readerScroll'); const before=b.scrollTop; b.scrollTop = before + 500; return b.scrollTop === before || b.scrollTop + b.clientHeight >= b.scrollHeight - 1; }""")
        else:
            done = pg.evaluate("""() => { const before=window.scrollY; window.scrollTo(0, before + 600); return window.scrollY === before || innerHeight + window.scrollY >= document.body.scrollHeight - 1; }""")
        pg.wait_for_timeout(70)
        if done:
            break
    pg.wait_for_timeout(300)


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)

    # ---------- 1) 로컬 파일 검사 (승인 diff 범위 · 보호 구역 · 표지 원본) ----------
    local = {p: open(os.path.join(ROOT, p.lstrip('/'), 'index.html'), encoding='utf-8').read() for p in PAGES}
    safe = {p: git_show(p.lstrip('/') + 'index.html').decode('utf-8') for p in PAGES}

    exp7 = safe['/portfolio/7/']
    exp7 = exp7.replace(OLD_LEAD, NEW_LEAD)
    exp7 = exp7.replace(CSS_OLD_7, CSS_NEW)
    check('local 7호 diff == 승인된 폴리싱(요약 박스 리드 분리 · CSS 버전)뿐', exp7 == local['/portfolio/7/'])

    exph = safe['/portfolio/']
    exph = exph.replace(OLD_BADGE_POLISH, NEW_BADGE_POLISH)
    exph = exph.replace(CSS_OLD_HOME, CSS_NEW)
    check('local 대문 diff == 승인된 폴리싱(배지 교체 안내 · CSS 버전)뿐', exph == local['/portfolio/'])

    for n in ['6', '8']:
        check(f'local {n}호 무변경', safe[f'/portfolio/{n}/'] == local[f'/portfolio/{n}/'])

    css_now = open(os.path.join(ROOT, 'portfolio/portfolio.css'), encoding='utf-8').read()
    css_safe = git_show('portfolio/portfolio.css').decode('utf-8')
    check('local portfolio.css diff == 추가한 리드 폴리싱 블록뿐(기존 규칙 무변경)',
          css_safe.replace(CSS_ANCHOR, CSS_ADDED + CSS_ANCHOR, 1) == css_now)

    for rel in PROTECTED_FILES:
        base = git_show(rel)
        now = open(os.path.join(ROOT, rel), 'rb').read()
        check(f'local 보호 무변경 {rel}', sha(now) == sha(base), f'{sha(now)[:12]} vs {sha(base)[:12]}')

    if MODE == 'local':
        changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
        status = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain'], capture_output=True, text=True).stdout.splitlines()
        untracked = [l[3:] for l in status if l.startswith('?? ')]
        check('local 변경 파일 범위 = 승인 3파일 + 검증 스크립트', set(changed) | set(untracked) <= ALLOWED_CHANGED, sorted(set(changed) | set(untracked)))
        check('local 변경 파일 핵심 4개 포함', {'portfolio/index.html', 'portfolio/7/index.html', 'portfolio/portfolio.css', 'tools/verify-meal7.py'} <= set(changed) | set(untracked), sorted(set(changed) | set(untracked)))
        imgs = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG, '--', 'assets'], capture_output=True, text=True).stdout.strip()
        check('local assets/ 무변경(표지 SVG·PNG 포함)', imgs == '', imgs)

    srv = serve() if MODE == 'local' else None
    try:
        # ---------- 2) HTTP 200 · 서빙 바이트 · 문구 ----------
        htmls = {}
        for path in PAGES:
            url = BASE + path + (f'?v={Q}' if MODE == 'live' else '')
            st, h = fetch(url)
            htmls[path] = h
            check(f'{MODE} HTTP {st} {path}{("?v=" + Q) if MODE == "live" else ""}', st == 200, st)
            check(f'{MODE} 서빙 {path} == 로컬 파일 바이트', sha(h.encode('utf-8')) == sha(local[path].encode('utf-8')))

        h7 = htmls['/portfolio/7/']
        head7 = h7.split('</head>')[0]
        check(f'{MODE} 7호 <title> 새 제목', f'<title>{NEW_TITLE} — 나·루터 (나루TR) 공개 포트폴리오</title>' in head7)
        check(f'{MODE} 7호 og:title 새 제목', f'<meta property="og:title" content="{NEW_TITLE}">' in head7)
        check(f'{MODE} 7호 twitter:title 새 제목', f'<meta name="twitter:title" content="{NEW_TITLE}">' in head7)
        check(f'{MODE} 7호 JSON-LD headline 새 제목', f'"headline": "{NEW_TITLE}"' in head7)
        check(f'{MODE} 7호 h1 새 제목', f'<h1 class="walk-title" id="walk7-title">{NEW_TITLE}</h1>' in h7)
        check(f'{MODE} 7호 meta description 새 취지', f'<meta name="description" content="{NEW_DESC}">' in head7)
        check(f'{MODE} 7호 JSON-LD description 새 취지', f'"description": "{NEW_DESC}"' in head7)
        check(f'{MODE} 7호 설명에 핵심 4구(기존 카드 사용만·급식 지원 자체 종료 아님·12/25~27·12/28~31)',
              all(s in NEW_DESC and s in head7 for s in ['기존 카드 사용만 2026년 12월 31일 23:59 종료(급식 지원 자체 종료 아님)', '12/25~27 연휴', '12/28~31 중 주소지 행정복지센터 업무시간을 확인해 방문']))
        check(f'{MODE} 7호 og:image:alt 새 문구', f'<meta property="og:image:alt" content="{NEW_ALT}">' in head7)
        check(f'{MODE} 7호 요약 박스 리드 — 첫 문장 strong · 뒤 안내 .pf-yukha-lead-sub', NEW_LEAD in h7)
        check(f'{MODE} 7호 요약 박스 옛 한덩어리 리드 0건', OLD_LEAD not in h7)
        check(f'{MODE} 7호 리드 첫 문장 강조 원문', f'<strong>{KEY_SENTENCE}</strong>' in h7)
        check(f'{MODE} 7호 리드 뒤 안내 보통 문장 원문', f'<span class="pf-yukha-lead-sub">{SUB_SENTENCE}</span>' in h7)
        check(f'{MODE} 7호 요약 박스 .pf-deadline 1개', h7.count('class="pf-deadline"') == 1 and h7.count('>교체 안내</span>') == 1, h7.count('class="pf-deadline"'))
        check(f'{MODE} 7호 CSS 링크 {CSS_NEW}', CSS_NEW in h7)
        check(f'{MODE} 7호 언제 행 정리 문구', NEW_WHEN in h7)
        check(f'{MODE} 7호 옛 마감 문구 0건', '>마감 12/31<' not in h7 and '12월 31일까지입니다.' not in h7)
        src7 = h7.split('class="pf-sources"')[1].split('</div>')[0]
        check(f'{MODE} 7호 양산시 공식 보도자료 링크(요약 박스·출처 목록)', OFFICIAL in h7 and h7.count(OFFICIAL) >= 2, h7.count(OFFICIAL))
        check(f'{MODE} 7호 출처 7개 유지', src7.count('<li>') == 7, src7.count('<li>'))

        for path, h in htmls.items():
            check(f'{MODE} {path}: 옛 제목 0건', OLD_TITLE not in h)

        hi = htmls['/portfolio/']
        check(f'{MODE} 대문 JSON-LD 7호 name 새 제목', f'"name": "{NEW_TITLE}"' in hi)
        check(f'{MODE} 대문 7호 카드 aria-label', NEW_ARIA in hi)
        check(f'{MODE} 대문 7호 카드 .pf-feat-title', NEW_FEAT in hi)
        check(f'{MODE} 대문 7호 옛 카드 제목 0건', '급식카드 12.31 마감' not in hi)
        check(f'{MODE} 대문 7호 배지 교체 안내 · 히트 유지', NEW_BADGE_POLISH in hi and '>히트</span>' in hi)
        check(f'{MODE} 대문 옛 배지 12.31 마감 0건', OLD_BADGE_POLISH not in hi and '12.31 마감' not in hi and hi.count('pf-feat-badge--deadline') == 1)
        check(f'{MODE} 대문 CSS 링크 {CSS_NEW}', CSS_NEW in hi)

        stc, css_live = fetch(BASE + '/portfolio/portfolio.css?v=' + Q if MODE == 'live' else BASE + '/portfolio/portfolio.css')
        check(f'{MODE} HTTP {stc} portfolio.css · 리드 폴리싱 규칙 내려옴',
              stc == 200 and '.pf-callout .pf-yukha-lead-sub{' in css_live and 'font-size:14.5px;font-weight:400;' in css_live
              and 'line-height:1.55' in css_live and '.pf-callout .pf-yukha-lead strong{font-weight:800}' in css_live)

        for n in ['6', '8']:
            hn = htmls[f'/portfolio/{n}/']
            wm = hn.split('class="walk-more"')[1]
            check(f'{MODE} {n}호 walk-more 7호 제목 새 제목', NEW_WALK_MORE in wm and OLD_WALK_MORE not in wm)

        for rel in ['assets/posts/mealcare-7/cover-mealcard.svg', 'assets/posts/mealcare-7/cover-mealcard.png']:
            sti, ib = fetch_bytes(BASE + '/' + rel)
            check(f'{MODE} HTTP {sti} {rel.split("/")[-1]} · safe 태그 원본 바이트 동일', sti == 200 and sha(ib) == sha(git_show(rel)), sti)

        # ---------- 3) Playwright 360×800 ----------
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])
            for path in PAGES:
                ctx = new_ctx(b)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(BASE + path + (f'?v={Q}' if MODE == 'live' else ''), wait_until='load')
                pg.wait_for_timeout(900)
                has_reader = pg.evaluate("() => !!document.getElementById('readerScroll')")
                scroll_all(pg, has_reader)
                if has_reader:
                    pg.evaluate("() => document.getElementById('readerScroll').scrollTop = 0")
                else:
                    pg.evaluate("() => window.scrollTo(0, 0)")
                pg.wait_for_timeout(250)
                tag = f'{MODE} 360 {path}'
                check(f'{tag}: 콘솔 에러 0', not logs['console'], logs['console'])
                check(f'{tag}: 페이지 에러 0', not logs['pageerror'], logs['pageerror'])
                check(f'{tag}: 4xx/5xx 0', not logs['bad'], logs['bad'])
                ov = pg.evaluate(GENERIC_OVERFLOW_JS)
                check(f'{tag}: 가로 넘침·텍스트 넘침 0', not ov, ov)
                imgs = pg.evaluate("() => [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
                check(f'{tag}: 이미지 로드', not imgs, imgs)

                if path == '/portfolio/':
                    c7 = pg.evaluate(CARD7_JS)
                    check(f'{tag}: 7호 카드 제목·aria-label 새 문구',
                          c7 and c7['title'] == '희망양산 급식카드 재발급 안내' and c7['aria'] == '7호 생활정보 전문 읽기 — 희망양산 급식카드 재발급 안내', c7)
                    check(f'{tag}: 7호 카드 제목 잘림 0 · 카드 안 · 배지 줄 유지(히트 · 교체 안내)',
                          c7 and not c7['titleClipped'] and c7['insideCard'] and c7['titleH'] > 0 and '히트' in (c7['badgeText'] or '') and '교체 안내' in (c7['badgeText'] or '') and '12.31 마감' not in (c7['badgeText'] or ''), c7['badgeText'] if c7 else None)
                    check(f'{tag}: 7호 카드 배지 = 교체 안내 1개 · 1줄 · 카드 안(히트와 같은 줄)',
                          c7 and c7['badge'] == '교체 안내' and c7['deadlineCount'] == 1 and c7['badgeOneLine'] and c7['badgeInsideCard'] and c7['hitAndBadgeSameRow'],
                          {k: c7[k] for k in ('badge', 'badgeH', 'badgeLh', 'badgeFs', 'badgeFw', 'deadlineCount')} if c7 else None)
                    check(f'{tag}: 7호 카드 배지 스타일 유지(--deadline 11px/800)',
                          c7 and c7['badgeFs'] == '11px' and c7['badgeFw'] == '800', (c7['badgeFs'], c7['badgeFw']) if c7 else None)
                    check(f'{tag}: 대문 12.31 마감 문구 0건', c7 and c7['oldDeadline'] is False)
                    check(f'{tag}: 대문 7호 카드 제목 1줄 또는 2줄 이내(과도한 줄바꿈 0)', c7 and c7['titleH'] <= 56, c7['titleH'] if c7 else None)

                    pg.evaluate("() => { const c=document.querySelector('.pf-card.pf-feat[href=\"/portfolio/7/\"]'); c.scrollIntoView({block:'center'}); }")
                    pg.wait_for_timeout(400)
                    shot = SHOT_HOME if MODE == 'live' else os.path.join(VERIFY_DIR, 'meal7b-home-360.png')
                    pg.screenshot(path=shot)
                    check(f'{tag}: 홈 스크린샷 저장', os.path.isfile(shot) and os.path.getsize(shot) > 10000, shot)
                    pg.evaluate("() => window.scrollTo(0, 0)")
                    pg.wait_for_timeout(200)

                if path == '/portfolio/7/':
                    info = pg.evaluate(POST7_JS)
                    check(f'{tag}: h1 새 제목', info['h1'] == NEW_TITLE, info['h1'])
                    check(f'{tag}: 요약 박스 배지·문구 원문', info['lead'] == LEAD_TEXT and info['deadline'] == '교체 안내' and info['deadlineCount'] == 1, info['deadline'])
                    check(f'{tag}: 언제 행 문구', info['when'] == WHEN_TEXT, info['when'])
                    check(f'{tag}: 육하원칙 6행', info['rowCount'] == 6, info['rowCount'])
                    check(f'{tag}: h1 → 요약 박스 → 문구 → 6행 순서(겹침 0)', info['h1AboveCall'] and info['h1AboveLead'] and info['leadAboveList'], {k: info[k] for k in ('h1AboveCall', 'h1AboveLead', 'leadAboveList')})
                    check(f'{tag}: 요약 문구·배지·6행 모두 콜아웃 안', info['leadInsideCall'] and info['deadlineInsideCall'] and info['rowsInsideCall'] and info['deadlineOneLine'])
                    check(f'{tag}: 요약 문구 여러 줄(1~10줄) · 통째로 표시', 2 <= info['leadLines'] <= 10, info['leadLines'])
                    check(f'{tag}: 리드 첫 문장 strong 17px/800 · 안내 문장 14.5px/400/1.55',
                          info['keyText'] == KEY_SENTENCE and info['subText'] == SUB_SENTENCE
                          and info['keyFs'] == '17px' and info['keyFw'] == '800'
                          and info['subFs'] == '14.5px' and info['subFw'] == '400' and info['subLhRatio'] == 1.55,
                          {k: info[k] for k in ('keyFs', 'keyFw', 'subFs', 'subFw', 'subLhRatio')})
                    check(f'{tag}: 리드 안내 문장은 첫 문장 아래 별도 줄 · 콜아웃 안 · 6행 위(겹침 0)',
                          info['subBelowKey'] and info['keyInsideCall'] and info['subInsideCall'] and info['subAboveList'],
                          {k: info[k] for k in ('subBelowKey', 'keyInsideCall', 'subInsideCall', 'subAboveList')})
                    check(f'{tag}: 리드 첫 문장 1~2줄 · 안내 문장 2~6줄', info['keyLines'] is not None and 1 <= info['keyLines'] <= 2.1 and 2 <= info['subLines'] <= 6, (info['keyLines'], info['subLines']))
                    check(f'{tag}: 출처 7개 · 양산시 공식 링크 2곳', info['srcCount'] == 7 and info['officialInCall'] and info['officialInSources'])
                    check(f'{tag}: 옛 마감 배지 문구 0건', info['oldBadge'] is False)

                    shot = SHOT_POST if MODE == 'live' else os.path.join(VERIFY_DIR, 'meal7b-post-360.png')
                    pg.screenshot(path=shot)
                    check(f'{tag}: 포스트 스크린샷 저장', os.path.isfile(shot) and os.path.getsize(shot) > 10000, shot)
                    pg.evaluate("() => document.querySelector('.pf-yukha').scrollIntoView({block:'start'})")
                    pg.wait_for_timeout(350)
                    shot_c = SHOT_CALLOUT if MODE == 'live' else os.path.join(VERIFY_DIR, 'narutr-meal7b-callout-360.png')
                    pg.screenshot(path=shot_c)
                    check(f'{tag}: 요약 박스 스크린샷 저장', os.path.isfile(shot_c) and os.path.getsize(shot_c) > 10000, shot_c)
                ctx.close()

            # 3-2) 130% 글꼴 확대 모사 — 4쪽
            for path in PAGES:
                ctx = new_ctx(b)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(BASE + path + (f'?v={Q}' if MODE == 'live' else ''), wait_until='load')
                pg.wait_for_timeout(800)
                n_el = pg.evaluate(SCALE_JS, 1.3)
                pg.wait_for_timeout(350)
                zo = pg.evaluate(ZOOM_OVERFLOW_JS)
                tag = f'{MODE} 130% {path}'
                check(f'{tag}: 스케일 적용(요소 {n_el}개)', n_el > 50, n_el)
                check(f'{tag}: 가로 넘침 0', zo['vOver'] <= 0, zo['vOver'])
                check(f'{tag}: 글자 화면/카드 밖 넘침 0', len(zo['out']) == 0, str(zo['out'][:4]))
                check(f'{tag}: 카드·콜아웃 내부 넘침 0', len(zo['cardOver']) == 0, str(zo['cardOver'][:4]))
                check(f'{tag}: 글자 잘림 0', len(zo['clipped']) == 0, str(zo['clipped'][:4]))
                check(f'{tag}: 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'], logs)
                if path == '/portfolio/7/':
                    chk = pg.evaluate("""() => { const l=document.querySelector('.pf-yukha-lead'); const c=document.querySelector('.pf-yukha'); const k=l.querySelector('strong'); const s=l.querySelector('.pf-yukha-lead-sub'); const r=e=>e.getBoundingClientRect(); const lr=r(l), cr=r(c); const inside=e=>{const b=r(e);return b.left>=cr.left-1&&b.right<=cr.right+1&&b.bottom<=cr.bottom+1;}; const kcs=getComputedStyle(k), scs=getComputedStyle(s); return {inside: lr.left>=cr.left-1 && lr.right<=cr.right+1 && lr.bottom<=cr.bottom+1 && inside(k) && inside(s), below: r(s).top>=r(k).bottom-1, kfs:kcs.fontSize, kfw:kcs.fontWeight, sfs:scs.fontSize, sfw:scs.fontWeight, slh:+(parseFloat(scs.lineHeight)/parseFloat(scs.fontSize)).toFixed(3), text: l.textContent}; }""")
                    check(f'{tag}: 요약 문구·첫 문장·안내 문장 130%에서도 콜아웃 안', chk['inside'] and chk['text'] == LEAD_TEXT, chk.get('inside'))
                    check(f'{tag}: 리드 순서(첫 문장 아래 안내 문장) 유지', chk['below'] is True)
                    check(f'{tag}: 130%에서 첫 문장 굵게(800) · 안내 문장 보통(400) · 행간 1.55 유지', chk['kfw'] == '800' and chk['sfw'] == '400' and chk['slh'] == 1.55, {k: chk[k] for k in ('kfs', 'kfw', 'sfs', 'sfw', 'slh')})
                    pg.evaluate("() => document.querySelector('.pf-yukha').scrollIntoView({block:'start'})")
                    pg.wait_for_timeout(250)
                    if MODE == 'local':
                        pg.screenshot(path=os.path.join(VERIFY_DIR, 'meal7b-zoom130-callout-360.png'))
                if path == '/portfolio/':
                    c7z = pg.evaluate(CARD7_JS)
                    check(f'{tag}: 대문 7호 배지 130%에서도 교체 안내 1줄 · 카드 안', c7z and c7z['badge'] == '교체 안내' and c7z['badgeOneLine'] and c7z['badgeInsideCard'], {k: c7z[k] for k in ('badge', 'badgeH', 'badgeLh', 'badgeFs', 'hitAndBadgeSameRow')} if c7z else None)
                    if MODE == 'local':
                        pg.evaluate("() => { const c=document.querySelector('.pf-card.pf-feat[href=\"/portfolio/7/\"]'); c.scrollIntoView({block:'center'}); }")
                        pg.wait_for_timeout(250)
                        pg.screenshot(path=os.path.join(VERIFY_DIR, 'meal7b-zoom130-home-360.png'))
                ctx.close()
            b.close()

        if MODE == 'live':
            check('live 홈 스크린샷 파일 존재', os.path.isfile(SHOT_HOME) and os.path.getsize(SHOT_HOME) > 10000, SHOT_HOME)
            check('live 요약 박스 스크린샷 파일 존재', os.path.isfile(SHOT_CALLOUT) and os.path.getsize(SHOT_CALLOUT) > 10000, SHOT_CALLOUT)
            check('live 포스트 스크린샷 파일 존재', os.path.isfile(SHOT_POST) and os.path.getsize(SHOT_POST) > 10000, SHOT_POST)
    finally:
        if srv:
            srv.shutdown()

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f'\n=== {MODE.upper()} SUMMARY: {passed}/{total} PASS, {total - passed} FAIL ===', flush=True)
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
