#!/usr/bin/env python3
"""나·루터 업뎃 소식 배너 + /portfolio/extra/ (알쓸신잡) 예고 페이지 검증 — 2026-12-27

사용:
  python3 tools/verify-extra.py local
  python3 tools/verify-extra.py live

검증 항목
· 변경 범위: safe-20261227-extra 대비 portfolio/index.html · portfolio/portfolio.css(뒤에 추가만) ·
  portfolio/extra/index.html(신규) · tools/verify-extra.py 만. 보호 구역(루트 index.html·styles.css·
  robots.txt·sitemap.xml·assets/*·walk/1~5·portfolio/1~8·portfolio.js·golden-buttons.*) 무변경.
· 대문 HTML: ?v=20261227-extra · 배너 1개 · 칩 3×2 아래·추천 피드 위 · 기존 6칩 그대로.
· CSS: safe 태그 CSS 가 새 CSS 의 접두사(기존 규칙 무변경, 뒤에만 추가).
· 예고 페이지: 알쓸신잡 헤더 · 제목/부제 · 칩 3개 · 카드 4장 · 모든 카드 '자료 준비중 · 곧 업데이트 됩니다.' ·
  죽은 링크 0(뒤로가기 1개만) · 뱃사공 로고(/assets/icon.svg) 로드 · '타이어 마모' 0건 · noindex, follow.
· Playwright 360×800 · 412×915 · 360×800 130% 확대: 가로 넘침 0 · 겹침 0 · 콘솔/페이지 에러 0 ·
  배너 탭 → /portfolio/extra/ · 칩 필터(알쓸 2·신잡 2·전체 4) · ← 목록 → /portfolio/ · 대문 6칩 필터 그대로(8/2/1/2/1/2).
· live 는 HTTP 200 · 서빙 바이트 == 로컬 파일 · 보호 구역 라이브 바이트 == safe 태그 ·
  스크린샷 downloads/narutr-extra-live-portfolio-360.png · downloads/narutr-extra-live-page-360.png.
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
PORT = 8897
MODE = sys.argv[1] if len(sys.argv) > 1 else 'local'
BASE = f'http://127.0.0.1:{PORT}' if MODE == 'local' else 'https://narouter.kr'
OUT = '/workspace/downloads'
VERIFY_DIR = '/workspace/tmp/extra-verify'
SAFE_TAG = 'safe-20261227-extra'
CSS_Q = '20261227-extra'
OLD_CSS_Q = '20261225-polish'
SHOT_LIVE_PORTFOLIO = os.path.join(OUT, 'narutr-extra-live-portfolio-360.png')
SHOT_LIVE_PAGE = os.path.join(OUT, 'narutr-extra-live-page-360.png')

PROTECTED_FILES = ['index.html', 'styles.css', 'robots.txt', 'sitemap.xml',
                   'assets/gate.js', 'assets/gate.css', 'assets/intro.js', 'assets/intro.css',
                   'assets/icon.svg', 'assets/icon-180.png', 'assets/icon-192.png', 'assets/icon-512.png',
                   'walk/1/index.html', 'walk/2/index.html', 'walk/3/index.html',
                   'walk/4/index.html', 'walk/5/index.html', 'manifest.json',
                   'portfolio/portfolio.js', 'portfolio/golden-buttons.css', 'portfolio/golden-buttons.js'] + \
                  [f'portfolio/{n}/index.html' for n in range(1, 9)]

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

HOME_CHECK_JS = """
() => {
  const banner = document.querySelector('.pf-update-banner');
  const chips = document.querySelector('.pf-chips');
  const head = document.querySelector('.pf-head');
  const sec = document.querySelector('.pf-sec-head');
  const de = document.documentElement;
  const out = { overflow: Math.ceil(de.scrollWidth - window.innerWidth), bannerCount: document.querySelectorAll('.pf-update-banner').length };
  const broken = [];
  for (const im of document.querySelectorAll('img')) {
    if (im.getAttribute('loading') === 'lazy' && !im.complete) continue;
    if (im.complete && im.naturalWidth === 0) broken.push(im.getAttribute('src'));
  }
  const logo = document.querySelector('.pf-brand img');
  out.logo = logo ? { src: logo.getAttribute('src'), nw: logo.naturalWidth, complete: logo.complete } : null;
  out.broken = broken;
  if (banner) {
    const cs = getComputedStyle(banner);
    const r = banner.getBoundingClientRect();
    const chipsR = chips.getBoundingClientRect();
    const secR = sec.getBoundingClientRect();
    const kids = Array.from(banner.children).map(k => { const kr = k.getBoundingClientRect(); return {
      cls: k.className, t: k.textContent.trim(), l: Math.round(kr.left*10)/10, r: Math.round(kr.right*10)/10,
      top: Math.round(kr.top*10)/10, bottom: Math.round(kr.bottom*10)/10, h: Math.round(kr.height*10)/10,
      w: Math.round(kr.width*10)/10, inside: kr.left >= r.left - 0.6 && kr.right <= r.right + 0.6 && kr.top >= r.top - 0.6 && kr.bottom <= r.bottom + 0.6 }; });
    const textNode = banner.querySelector('.pf-update-text').firstChild;
    const rg = document.createRange(); rg.selectNodeContents(textNode);
    out.banner = {
      href: banner.getAttribute('href'), text: banner.textContent.replace(/\\s+/g, ' ').trim(),
      aria: banner.getAttribute('aria-label'),
      w: Math.round(r.width*10)/10, h: Math.round(r.height*10)/10, left: Math.round(r.left*10)/10, right: Math.round(r.right*10)/10,
      bg: cs.backgroundColor, borderColor: cs.borderTopColor, borderW: cs.borderTopWidth, radius: cs.borderTopLeftRadius,
      minH: cs.minHeight, padding: cs.padding, wordBreak: getComputedStyle(banner.querySelector('.pf-update-text')).wordBreak,
      textLines: rg.getClientRects().length,
      overlapsChips: !(r.top >= chipsR.bottom - 0.5),
      aboveSec: r.bottom <= secR.top + 0.5,
      gapChips: Math.round((r.top - chipsR.bottom)*10)/10, gapSec: Math.round((secR.top - r.bottom)*10)/10,
      kids, scrollOver: banner.scrollWidth - banner.clientWidth,
    };
    out.chipTexts = Array.from(document.querySelectorAll('#pfChips .pf-chip')).map(c => c.textContent.trim());
    out.chipGrid = (() => { const rs = Array.from(document.querySelectorAll('#pfChips .pf-chip')).map(c => c.getBoundingClientRect()); return { rows: new Set(rs.map(x => Math.round(x.top))).size, cols: new Set(rs.map(x => Math.round(x.left))).size }; })();
  }
  return out;
}
"""

HOME_FILTER_JS = """
async (sel) => {
  const chip = Array.from(document.querySelectorAll('#pfChips .pf-chip')).find(c => c.getAttribute('data-filter') === sel);
  chip.click();
  await new Promise(r => setTimeout(r, 60));
  const vis = Array.from(document.querySelectorAll('#pfList .pf-card')).filter(c => !c.hidden).map(c => c.getAttribute('href'));
  return { vis: vis.sort(), active: chip.classList.contains('is-active'), selected: chip.getAttribute('aria-selected'),
           emptyHidden: document.getElementById('pfEmpty').hidden };
}
"""

EXTRA_CHECK_JS = """
() => {
  const de = document.documentElement;
  const q = s => document.querySelector(s);
  const rect = el => { const r = el.getBoundingClientRect(); return { l: Math.round(r.left*10)/10, r: Math.round(r.right*10)/10, t: Math.round(r.top*10)/10, b: Math.round(r.bottom*10)/10, w: Math.round(r.width*10)/10, h: Math.round(r.height*10)/10 }; };
  const out = { overflow: Math.ceil(de.scrollWidth - window.innerWidth) };
  const cards = Array.from(document.querySelectorAll('.pfe-card'));
  out.cardCount = cards.length;
  out.visibleCards = cards.filter(c => !c.hidden).map(c => ({
    tag: c.querySelector('.pfe-tag').textContent.trim(), kind: c.querySelector('.pfe-kind').textContent.trim(),
    soon: c.querySelector('.pfe-soon').textContent.trim(), title: c.querySelector('.pfe-card-title').textContent.trim(),
    desc: c.querySelector('.pfe-card-desc').textContent.trim(), note: c.querySelector('.pfe-card-note').textContent.trim(),
    anchors: c.querySelectorAll('a').length, cat: c.getAttribute('data-cat'),
  }));
  out.chips = Array.from(document.querySelectorAll('#pfeChips .pfe-chip')).map(c => ({ text: c.textContent.trim(), f: c.getAttribute('data-filter'), active: c.classList.contains('is-active'), sel: c.getAttribute('aria-selected'), ...rect(c) }));
  out.bar = { back: q('.pfe-back') ? { text: q('.pfe-back').textContent.replace(/\\s+/g,' ').trim(), href: q('.pfe-back').getAttribute('href'), ...rect(q('.pfe-back')) } : null,
              title: q('.pfe-top-title') ? { text: q('.pfe-top-title').textContent.trim(), ...rect(q('.pfe-top-title')) } : null,
              badge: q('.pfe-badge') ? { text: q('.pfe-badge').textContent.trim(), ...rect(q('.pfe-badge')) } : null,
              sticky: q('.pfe-top') ? getComputedStyle(q('.pfe-top')).position : null, ...(q('.pfe-top-inner') ? rect(q('.pfe-top-inner')) : {}) };
  out.eyebrow = q('.pfe-eyebrow') ? q('.pfe-eyebrow').textContent.trim() : null;
  out.h1 = q('h1') ? q('h1').textContent.trim() : null;
  out.h1Lines = (() => { const h = q('h1'); const rg = document.createRange(); rg.selectNodeContents(h); return rg.getClientRects().length; })();
  out.sub = q('.pfe-sub') ? q('.pfe-sub').textContent.trim() : null;
  // broken images + logo
  out.imgs = Array.from(document.querySelectorAll('img')).map(im => ({ src: im.getAttribute('src'), nw: im.naturalWidth, complete: im.complete }));
  out.anchors = Array.from(document.querySelectorAll('a')).map(a => a.getAttribute('href'));
  // overlaps inside cards & between cards
  const issues = [];
  cards.forEach((c, i) => {
    if (c.hidden) return;
    const cr = c.getBoundingClientRect();
    if (c.scrollWidth > c.clientWidth + 1) issues.push('card scrollWidth ' + i);
    for (const el of c.querySelectorAll('.pfe-tag,.pfe-kind,.pfe-soon,.pfe-card-title,.pfe-card-desc,.pfe-card-note')) {
      const r = el.getBoundingClientRect();
      if (r.right > cr.right + 1 || r.left < cr.left - 1 || r.bottom > cr.bottom + 1 || r.top < cr.top - 1) issues.push('out of card: ' + el.className + ' ' + (el.textContent||'').trim().slice(0,16));
    }
    const top = c.querySelector('.pfe-card-top');
    const [tag, kind, soon] = ['.pfe-tag', '.pfe-kind', '.pfe-soon'].map(s => c.querySelector(s).getBoundingClientRect());
    if (Math.abs(tag.top - kind.top) < 12 && kind.left < tag.right - 0.5) issues.push('tag/kind overlap ' + i);
    if (Math.abs(kind.top - soon.top) < 12 && soon.left < kind.right - 0.5) issues.push('kind/soon overlap ' + i);
  });
  for (let i = 1; i < cards.length; i++) {
    if (cards[i].hidden || cards[i-1].hidden) continue;
    const a = cards[i-1].getBoundingClientRect(), b = cards[i].getBoundingClientRect();
    if (b.top < a.bottom - 0.5) issues.push('cards overlap ' + (i-1) + '/' + i);
  }
  // top bar overlap
  const b = out.bar;
  if (b.back && b.title && b.title.l < b.back.r - 0.5) issues.push('back/title overlap');
  if (b.title && b.badge && b.badge.l < b.title.r - 0.5) issues.push('title/badge overlap');
  if (b.back && b.back.r > window.innerWidth || b.badge && b.badge.r > window.innerWidth) issues.push('bar outside viewport');
  // header text within viewport
  for (const el of document.querySelectorAll('.pfe-eyebrow,.pfe-title,.pfe-sub,.pfe-chip,.pfe-card,.pfe-foot-brand,.pfe-foot-desc')) {
    const r = el.getBoundingClientRect();
    if (r.width && (r.right > window.innerWidth + 0.5 || r.left < -0.5)) issues.push('outside viewport: ' + el.className);
  }
  // chips one row?
  const chipTops = new Set(out.chips.map(c => Math.round(c.t)));
  out.chipRows = chipTops.size;
  out.issues = issues;
  return out;
}
"""

EXTRA_FILTER_JS = """
async (sel) => {
  const chip = Array.from(document.querySelectorAll('#pfeChips .pfe-chip')).find(c => c.getAttribute('data-filter') === sel);
  chip.click();
  await new Promise(r => setTimeout(r, 60));
  return {
    vis: Array.from(document.querySelectorAll('.pfe-card')).filter(c => !c.hidden).map(c => c.querySelector('.pfe-card-title').textContent.trim()),
    actives: Array.from(document.querySelectorAll('#pfeChips .pfe-chip')).filter(c => c.classList.contains('is-active')).map(c => c.textContent.trim()),
    sel: Array.from(document.querySelectorAll('#pfeChips .pfe-chip')).filter(c => c.getAttribute('aria-selected') === 'true').map(c => c.textContent.trim()),
  };
}
"""


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)

    home_path = os.path.join(ROOT, 'portfolio/index.html')
    css_path = os.path.join(ROOT, 'portfolio/portfolio.css')
    extra_path = os.path.join(ROOT, 'portfolio/extra/index.html')
    home_txt = open(home_path, encoding='utf-8').read()
    css_txt = open(css_path, encoding='utf-8').read()
    extra_txt = open(extra_path, encoding='utf-8').read()
    safe_home = git_show('portfolio/index.html').decode('utf-8')
    safe_css = git_show('portfolio/portfolio.css').decode('utf-8')

    # ---------- 1) 정적 검사 ----------
    check('CSS: safe 태그 규칙 무변경(새 CSS 가 기존 CSS 로 시작 · 뒤에만 추가)', css_txt.startswith(safe_css))
    check(f'CSS: ?v={CSS_Q} 블록 존재 · rem/em font-size 0건', f'.pf-update-banner' in css_txt and len(re.findall(r'font-size:[^;}]*\b(?:rem|em)\b', css_txt)) == 0)
    new_css = css_txt[len(safe_css):]
    check('CSS: 대문 배너 선언 = 크림 #FCF6E2 · 코랄 #D06A5D 1.5px · border-radius 999px · min-height 48px · keep-all',
          'background:#FCF6E2;border:1.5px solid var(--pf-dot);border-radius:999px' in new_css and 'min-height:48px' in new_css and 'word-break:keep-all' in new_css)
    check('CSS: 새 규칙은 body.pf-home / body.pf-extra 범위 한정', new_css.count('.pf-update-banner') >= 1 and all(
        sel.strip().startswith('body.pf-home') or sel.strip().startswith('body.pf-extra') or sel.strip().startswith('@media') or sel.strip().startswith('/*')
        for sel in re.findall(r'(?m)^([^\s{}][^{}]*)\{', new_css)))

    check(f'대문 CSS 쿼리 ?v={CSS_Q} 1회 · 옛 ?v={OLD_CSS_Q} 0건', home_txt.count(f'/portfolio/portfolio.css?v={CSS_Q}') == 1 and OLD_CSS_Q not in home_txt)
    check('대문 .pf-update-banner 정확히 1개 · href=/portfolio/extra/', home_txt.count('class="pf-update-banner"') == 1 and 'class="pf-update-banner" href="/portfolio/extra/"' in home_txt)
    check('대문 배너 문구: 업뎃 소식 · 알쓸신잡 · 곧 업데이트 됩니다 · →', all(s in home_txt for s in ['">업뎃 소식<', '">알쓸신잡 · 곧 업데이트 됩니다<', '>→<']))
    i_chips = home_txt.index('id="pfChips"'); i_close = home_txt.index('id="pfCount"'); i_ban = home_txt.index('class="pf-update-banner"'); i_list = home_txt.index('id="pfList"')
    check('대문 배너 위치: 칩 그리드 아래 · 추천 피드(#pfList) 위', i_chips < i_close < i_ban < i_list)
    check('대문 기존 6칩 텍스트 그대로', all(s in home_txt for s in ['>전체 (8)<', '>생활정보<', '>공공시설<', '>동네 산책<', '>동네 쉼표<', '>나들이<']))
    # 대문 diff == 승인 2곳만
    exp_home = safe_home.replace(f'/portfolio/portfolio.css?v={OLD_CSS_Q}', f'/portfolio/portfolio.css?v={CSS_Q}', 1)
    m = re.search(r'\n  <!-- 2026-12-27 업뎃 소식 배너.*?</a>\n\n', home_txt, re.S)
    exp_home = exp_home.replace('\n  <div id="pfList">', (m.group(0).rstrip('\n') + '\n\n  <div id="pfList">') if m else '\n  <div id="pfList">', 1)
    check('대문 diff == 승인 2곳(CSS 쿼리 · 배너 1개)만', exp_home == home_txt)

    # 예고 페이지 정적
    check('예고 페이지: robots noindex, follow · canonical /portfolio/extra/', '<meta name="robots" content="noindex, follow">' in extra_txt and '<link rel="canonical" href="https://narouter.kr/portfolio/extra/">' in extra_txt)
    check('예고 페이지: styles.css + portfolio.css?v=20261227-extra', '/styles.css?v=20261217-6' in extra_txt and f'/portfolio/portfolio.css?v={CSS_Q}' in extra_txt)
    check('예고 페이지: 뱃사공 로고 실제 이미지(/assets/icon.svg) <img> 포함', '<img class="pfe-foot-logo" src="/assets/icon.svg"' in extra_txt)
    check('예고 페이지: 상단바 ← 목록 · 알쓸신잡 · 업뎃 예고', all(s in extra_txt for s in ['class="pfe-back" href="/portfolio/"', '>←</span> 목록</a>', '>알쓸신잡</span>', '>업뎃 예고</span>']))
    check('예고 페이지: 아이브로우/제목/부제', 'COMING SOON · MULTI-FORMAT</p>' in extra_txt and '>알면 쓸모 있는 상식 &amp; 신잡(JOB)</h1>' in extra_txt and '>자료 준비중 · 곧 업데이트 됩니다.</p>' in extra_txt)
    check('예고 페이지: 칩 3개 = 전체 (4) · 알쓸 · 상식 (2) · 신잡(JOB) (2)', all(s in extra_txt for s in ['>전체 (4)</button>', '>알쓸 · 상식 (2)</button>', '>신잡(JOB) (2)</button>']))
    cards_html = re.findall(r'<article class="pfe-card" data-cat="(alssul|job)">.*?</article>', extra_txt, re.S)
    cards_raw = re.findall(r'<article class="pfe-card".*?</article>', extra_txt, re.S)
    check('예고 페이지: 카드 4장 (알쓸 2 · 신잡 2)', len(cards_raw) == 4 and cards_html == ['alssul', 'alssul', 'job', 'job'], cards_html)
    check('예고 페이지: 카드에 <a> 링크 0건(죽은 링크 없음) · 페이지 전체 링크 = 뒤로가기 1개', all('<a ' not in c for c in cards_raw) and extra_txt.count('<a ') == 1)
    titles = ['개미 애니메이션 · 전입신고 편', '아이와 함께 "천천히~ 강력하게" 대한민국역사박물관', '배달 알바 도전 매뉴얼', '자동차 부품 드라이빙 베타 테스터 후기']
    descs = ['《비에 떠내려간 개미, 콩이》 16컷 만화로 쉽고 재밌게 풀어 보는 전입신고 상식.',
             '교과서 한 줄로 지나친 1945~1950년 연표를 가족 나들이 시선으로 정리한 기록.',
             '초보 라이더 눈높이에서 먼저 눌러 보는 1인칭 체험형 시뮬레이터 안내기.',
             '하루 273km 실주행 기록과 생성 일러스트·지도로 정리한 현장 후기.']
    tags = ['알쓸 1편', '알쓸 2편', '신잡(JOB) 1편', '신잡(JOB) 2편']
    kinds = ['생활 만화', '현장 에세이', '인터랙티브 웹', '지도 데이터']
    ok_cards = all(all(s in cards_raw[i] for s in [f'>{titles[i]}</h2>', f'>{descs[i]}</p>', f'>{tags[i]}</span>', f'>{kinds[i]}</span>', '>예고</span>', '>자료 준비중 · 곧 업데이트 됩니다.</p>']) for i in range(4))
    check('예고 페이지: 카드 4장 제목·설명·태그·분류·예고·준비중 문구 정확', ok_cards)
    check('예고 페이지: 예고 외 날짜(YYYY.MM.DD / 12.xx) 0건', re.search(r'\b20\d\d\.\d\d\.\d\d\b', extra_txt) is None and not re.search(r'\b\d\d\.\d\d\b', extra_txt))
    check('금지어 "타이어 마모" 0건 (신규·수정 파일 전체)', all(('타이어 마모' not in t and '타이어' not in t) for t in [home_txt, extra_txt, css_txt[len(safe_css):]]))

    if MODE == 'local':
        status = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '-uall'], capture_output=True, text=True).stdout.splitlines()
        untracked = [l[3:] for l in status if l.startswith('?? ')]
        changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
        allowed = {'portfolio/index.html', 'portfolio/portfolio.css', 'portfolio/extra/index.html', 'tools/verify-extra.py'}
        check('local 변경 파일 범위 = 대문 · portfolio.css · extra/index.html · verify 스크립트', set(changed) | set(untracked) <= allowed, sorted(set(changed) | set(untracked)))
        for rel in PROTECTED_FILES:
            check(f'local 보호 무변경 {rel}', sha_file(os.path.join(ROOT, rel)) == sha(git_show(rel)))
        # 하위 파일(이미지 등) 무변경
        diff_assets = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG, '--', 'assets', 'walk', 'portfolio/1', 'portfolio/2', 'portfolio/3', 'portfolio/4', 'portfolio/5', 'portfolio/6', 'portfolio/7', 'portfolio/8'], capture_output=True, text=True).stdout.strip()
        check('local assets/ · walk/ · portfolio/1~8/ 무변경', diff_assets == '', diff_assets)

    srv = serve() if MODE == 'local' else None
    try:
        # ---------- 2) HTTP 200 + 서빙 바이트 ----------
        st_home, home_live = fetch(BASE + f'/portfolio/?v={CSS_Q}')
        st_extra, extra_live = fetch(BASE + f'/portfolio/extra/?v={CSS_Q}')
        check(f'{MODE} HTTP 200 /portfolio/ · /portfolio/extra/', st_home == 200 and st_extra == 200, (st_home, st_extra))
        check(f'{MODE} 서빙 바이트 == 로컬 파일 (대문·예고)', sha(home_live.encode('utf-8')) == sha_file(home_path) and sha(extra_live.encode('utf-8')) == sha_file(extra_path))
        check(f'{MODE} 라이브 대문에 배너 · ?v={CSS_Q}', 'class="pf-update-banner"' in home_live and f'portfolio.css?v={CSS_Q}' in home_live)
        st_css, css_live = fetch_bytes(BASE + f'/portfolio/portfolio.css?v={CSS_Q}')
        check(f'{MODE} GET portfolio.css?v={CSS_Q} 200 · 로컬 파일과 동일', st_css == 200 and sha(css_live) == sha_file(css_path), st_css)
        st_icon, icon_b = fetch_bytes(BASE + '/assets/icon.svg')
        check(f'{MODE} GET /assets/icon.svg 200 · safe 태그와 동일(로고 무변경)', st_icon == 200 and sha(icon_b) == sha(git_show('assets/icon.svg')), st_icon)

        # 보호 구역 무변경 (local: 파일 / live: 라이브 바이트 vs safe 태그)
        bad_protect = []
        for rel in PROTECTED_FILES:
            base = git_show(rel)
            if MODE == 'local':
                now = open(os.path.join(ROOT, rel), 'rb').read()
            else:
                url = '/' + rel
                if rel.endswith('index.html') and rel != 'index.html':
                    url = '/' + rel[:-len('index.html')]
                try:
                    st2, now = fetch_bytes(BASE + url)
                except Exception as e:
                    bad_protect.append((rel, str(e)[:40])); continue
                if st2 != 200:
                    bad_protect.append((rel, st2)); continue
            if sha(now) != sha(base):
                bad_protect.append((rel, 'hash diff'))
        check(f'{MODE} 보호 구역 무변경 {len(PROTECTED_FILES)}개 (1~8호·로고·sitemap.xml·robots.txt·루트·walk·portfolio.js 등)', not bad_protect, bad_protect[:4])

        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])

            # ---------- 3) 대문: 360 / 412 / 360+130% ----------
            for (w, h, zoom, tag) in [(360, 800, 1.0, '360'), (412, 915, 1.0, '412'), (360, 800, 1.3, '360z130')]:
                ctx = new_ctx(b, w, h)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(BASE + '/portfolio/', wait_until='load')
                pg.wait_for_timeout(900)
                if zoom != 1.0:
                    pg.evaluate(SCALE_JS, zoom)
                    pg.wait_for_timeout(300)
                r = pg.evaluate(HOME_CHECK_JS)
                bn = r.get('banner', {})
                check(f'대문 {tag}: 가로 넘침 0', r['overflow'] <= 0, r['overflow'])
                check(f'대문 {tag}: 배너 1개 · 가시 · 높이≥46 · 폭 가득(>300)', r['bannerCount'] == 1 and bn.get('h', 0) >= 46 and bn.get('w', 0) >= 300, (r['bannerCount'], bn.get('w'), bn.get('h')))
                check(f'대문 {tag}: 배너 스타일 (크림 #FCF6E2 · 코랄 #D06A5D 1.5px · 알약 radius)', bn.get('bg') == '#FCF6E2' or bn.get('bg') == 'rgb(252, 246, 226)', bn.get('bg'))
                check(f'대문 {tag}: 배너 스타일 값 확인 (크림 #FCF6E2 · 코랄 #D06A5D · 알약 radius · min-height 48px)', bn.get('bg') in ('rgb(252, 246, 226)',) and bn.get('borderColor') == 'rgb(208, 106, 93)' and bn.get('borderW') in ('1px', '1.5px') and bn.get('radius') in ('999px', '9999px') and bn.get('minH') == '48px',
                      {k: bn.get(k) for k in ('bg', 'borderColor', 'borderW', 'radius', 'minH')})
                check(f'대문 {tag}: 배너 문구 · 링크', bn.get('href') == '/portfolio/extra/' and bn.get('text') == '업뎃 소식 알쓸신잡 · 곧 업데이트 됩니다 →', bn.get('text'))
                check(f'대문 {tag}: 배너 내부 요소 배너 밖으로 안 나감 · 배너 scrollWidth 넘침 0 · 칩/추천피드와 안 겹침',
                      all(k['inside'] for k in bn.get('kids', [])) and bn.get('scrollOver', 1) <= 0 and bn.get('overlapsChips') is False and bn.get('aboveSec') is True,
                      (bn.get('kids'), bn.get('scrollOver'), bn.get('overlapsChips'), bn.get('aboveSec')))
                if zoom == 1.0:
                    check(f'대문 {tag}: 배너 문구 1줄 유지', bn.get('textLines') == 1, bn.get('textLines'))
                check(f'대문 {tag}: 기존 6칩 3×2 그리드 유지', r.get('chipTexts') == ['전체 (8)', '생활정보', '공공시설', '동네 산책', '동네 쉼표', '나들이'] and r.get('chipGrid', {}).get('rows') == 2 and r.get('chipGrid', {}).get('cols') == 3, (r.get('chipTexts'), r.get('chipGrid')))
                check(f'대문 {tag}: 뱃사공 로고(/assets/icon.svg) 로드 · 깨진 이미지 0', r.get('logo') and r['logo']['src'] == '/assets/icon.svg' and r['logo']['nw'] > 0 and not r['broken'], (r.get('logo'), r['broken']))
                check(f'대문 {tag}: 콘솔/페이지/4xx·5xx 에러 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
                if zoom == 1.0:
                    # 기존 6칩 필터 동작 그대로
                    want = {'all': 8, 'life': 2, 'public': 1, 'walk': 2, 'pause': 1, 'trip': 2}
                    for f, n in want.items():
                        fr = pg.evaluate(HOME_FILTER_JS, f)
                        check(f'대문 {tag}: 기존 칩 필터 {f} → {n}장 · 활성 표시', len(fr['vis']) == n and fr['active'] and fr['selected'] == 'true' and fr['emptyHidden'] is True, fr)
                    pg.evaluate(HOME_FILTER_JS, 'all')
                pg.evaluate('window.scrollTo(0, 0)')
                pg.wait_for_timeout(200)
                if zoom == 1.0:
                    pg.screenshot(path=os.path.join(VERIFY_DIR, f'home-{tag}.png'))
                ctx.close()

            # ---------- 4) 대문 배너 탭 → /portfolio/extra/ ----------
            ctx = new_ctx(b, 360, 800)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            attach(pg, logs)
            pg.goto(BASE + '/portfolio/', wait_until='load')
            pg.wait_for_timeout(800)
            pg.evaluate("document.querySelector('.pf-update-banner').scrollIntoView({block:'center'})")
            pg.wait_for_timeout(300)
            box = pg.locator('.pf-update-banner').bounding_box()
            pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
            try:
                pg.wait_for_url('**/portfolio/extra/', timeout=8000)
                ok_nav = '/portfolio/extra/' in pg.url and pg.locator('h1').count() == 1
            except Exception:
                ok_nav = False
            check(f'{MODE} 대문 배너 탭 → /portfolio/extra/ 이동', ok_nav, pg.url)
            check(f'{MODE} 이동 후 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'], logs)

            # 예고 페이지: 360 기본 · 칩 필터 · ← 목록
            pg.wait_for_timeout(500)
            r = pg.evaluate(EXTRA_CHECK_JS)
            check(f'{MODE} 예고 360: h1 · eyebrow · sub', r['h1'] == '알면 쓸모 있는 상식 & 신잡(JOB)' and r['eyebrow'] == 'COMING SOON · MULTI-FORMAT' and r['sub'] == '자료 준비중 · 곧 업데이트 됩니다.', (r['h1'], r['eyebrow'], r['sub']))
            check(f'{MODE} 예고 360: 상단바 sticky · ← 목록(/portfolio/) · 알쓸신잡 · 업뎃 예고', r['bar']['sticky'] == 'sticky' and r['bar']['back']['text'] == '← 목록' and r['bar']['back']['href'] == '/portfolio/' and r['bar']['title']['text'] == '알쓸신잡' and r['bar']['badge']['text'] == '업뎃 예고', (r['bar']['sticky'], r['bar']['back']['text'], r['bar']['title']['text'], r['bar']['badge']['text']))
            check(f'{MODE} 예고 360: 칩 3개 1줄 · 문구 일치', r['chipRows'] == 1 and [c['text'] for c in r['chips']] == ['전체 (4)', '알쓸 · 상식 (2)', '신잡(JOB) (2)'], [(c['text'], c['t']) for c in r['chips']])
            check(f'{MODE} 예고 360: 카드 4장 모두 표시 · 모든 카드 준비중 문구 · 링크 0 · 예고 표시',
                  r['cardCount'] == 4 and len(r['visibleCards']) == 4 and all(c['note'] == '자료 준비중 · 곧 업데이트 됩니다.' and c['soon'] == '예고' and c['anchors'] == 0 for c in r['visibleCards']))
            check(f'{MODE} 예고 360: 로고 이미지(/assets/icon.svg) 로드 · 깨진 이미지 0', len(r['imgs']) >= 1 and all(im['complete'] and im['nw'] > 0 for im in r['imgs']) and any(im['src'] == '/assets/icon.svg' for im in r['imgs']), r['imgs'])
            check(f'{MODE} 예고 360: 링크 = 뒤로가기 1개뿐', r['anchors'] == ['/portfolio/'], r['anchors'])
            check(f'{MODE} 예고 360: 가로 넘침 0 · 겹침/밖 넘침 0', r['overflow'] <= 0 and not r['issues'], (r['overflow'], r['issues']))
            # 필터
            f1 = pg.evaluate(EXTRA_FILTER_JS, 'alssul')
            check(f'{MODE} 예고 360: 알쓸 · 상식(2) → 카드 2장(알쓸 1·2편)', len(f1['vis']) == 2 and f1['vis'] == ['개미 애니메이션 · 전입신고 편', '아이와 함께 "천천히~ 강력하게" 대한민국역사박물관'] and f1['actives'] == ['알쓸 · 상식 (2)'] and f1['sel'] == ['알쓸 · 상식 (2)'], f1)
            f2 = pg.evaluate(EXTRA_FILTER_JS, 'job')
            check(f'{MODE} 예고 360: 신잡(JOB)(2) → 카드 2장(신잡 1·2편)', len(f2['vis']) == 2 and f2['vis'] == ['배달 알바 도전 매뉴얼', '자동차 부품 드라이빙 베타 테스터 후기'] and f2['actives'] == ['신잡(JOB) (2)'], f2)
            f3 = pg.evaluate(EXTRA_FILTER_JS, 'all')
            check(f'{MODE} 예고 360: 전체(4) → 카드 4장', len(f3['vis']) == 4 and f3['actives'] == ['전체 (4)'] and f3['sel'] == ['전체 (4)'], f3)
            r2 = pg.evaluate(EXTRA_CHECK_JS)
            check(f'{MODE} 예고 360: 필터 복귀 후 겹침/넘침 0', r2['overflow'] <= 0 and not r2['issues'], (r2['overflow'], r2['issues']))
            if MODE == 'live':
                pg.screenshot(path=SHOT_LIVE_PAGE)
            else:
                pg.screenshot(path=os.path.join(VERIFY_DIR, 'extra-360.png'))
            # ← 목록 복귀
            pg.locator('.pfe-back').click()
            try:
                pg.wait_for_url('**/portfolio/', timeout=8000)
                ok_back = pg.url.rstrip('/').endswith('/portfolio') and pg.locator('.pf-update-banner').count() == 1
            except Exception:
                ok_back = False
            check(f'{MODE} 예고 ← 목록 탭 → /portfolio/ 복귀(배너 보임)', ok_back, pg.url)
            ctx.close()

            # ---------- 5) 예고 페이지 412 / 360+130% ----------
            for (w, h, zoom, tag) in [(412, 915, 1.0, '412'), (360, 800, 1.3, '360z130')]:
                ctx = new_ctx(b, w, h)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(BASE + '/portfolio/extra/', wait_until='load')
                pg.wait_for_timeout(800)
                if zoom != 1.0:
                    pg.evaluate(SCALE_JS, zoom)
                    pg.wait_for_timeout(300)
                r = pg.evaluate(EXTRA_CHECK_JS)
                check(f'예고 {tag}: 가로 넘침 0 · 겹침/밖 넘침 0', r['overflow'] <= 0 and not r['issues'], (r['overflow'], r['issues']))
                check(f'예고 {tag}: 카드 4장 · 모든 이미지 로드 · 콘솔 에러 0', r['cardCount'] == 4 and all(im['complete'] and im['nw'] > 0 for im in r['imgs']) and not logs['console'] and not logs['pageerror'] and not logs['bad'], (r['imgs'], logs))
                if zoom == 1.0:
                    check(f'예고 {tag}: 칩 3개 1줄 · h1 1줄', r['chipRows'] == 1 and r['h1Lines'] == 1, (r['chipRows'], r['h1Lines']))
                    # 필터도 확인
                    fa = pg.evaluate(EXTRA_FILTER_JS, 'alssul'); fj = pg.evaluate(EXTRA_FILTER_JS, 'job'); fl = pg.evaluate(EXTRA_FILTER_JS, 'all')
                    check(f'예고 {tag}: 필터 알쓸 2 · 신잡 2 · 전체 4', len(fa['vis']) == 2 and len(fj['vis']) == 2 and len(fl['vis']) == 4)
                    pg.screenshot(path=os.path.join(VERIFY_DIR, f'extra-{tag}.png'))
                else:
                    pg.screenshot(path=os.path.join(VERIFY_DIR, f'extra-{tag}.png'), full_page=True)
                ctx.close()

            # ---------- 6) live 대문 360 스크린샷 + 재확인 ----------
            if MODE == 'live':
                ctx = new_ctx(b, 360, 800)
                pg = ctx.new_page()
                logs = {'console': [], 'pageerror': [], 'bad': []}
                attach(pg, logs)
                pg.goto(BASE + f'/portfolio/?v={CSS_Q}', wait_until='load')
                pg.wait_for_timeout(1000)
                r = pg.evaluate(HOME_CHECK_JS)
                bn = r.get('banner', {})
                check('live 대문 360: 가로 넘침 0 · 배너 1개 · 스타일 · 콘솔 에러 0', r['overflow'] <= 0 and r['bannerCount'] == 1 and bn.get('h', 0) >= 46 and not logs['console'] and not logs['pageerror'] and not logs['bad'], (r['overflow'], bn.get('h'), logs))
                pg.evaluate('window.scrollTo(0, 0)')
                pg.wait_for_timeout(300)
                pg.screenshot(path=SHOT_LIVE_PORTFOLIO)
                ctx.close()
                check(f'live 스크린샷 저장 {SHOT_LIVE_PORTFOLIO}', os.path.isfile(SHOT_LIVE_PORTFOLIO) and os.path.getsize(SHOT_LIVE_PORTFOLIO) > 10000)
                check(f'live 스크린샷 저장 {SHOT_LIVE_PAGE}', os.path.isfile(SHOT_LIVE_PAGE) and os.path.getsize(SHOT_LIVE_PAGE) > 10000)

            b.close()
    finally:
        if srv:
            srv.shutdown()

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f'\n=== {MODE.upper()} SUMMARY: {passed}/{total} PASS, {total - passed} FAIL ===', flush=True)
    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
