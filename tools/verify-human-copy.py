#!/usr/bin/env python3
"""나·루터 /portfolio/ 대문 탈AI 문구 5곳 교체 검증 — 2026-12-30

사용:
  LD_LIBRARY_PATH=/workspace/.debs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/root/usr/lib/x86_64-linux-gnu:/workspace/tmp-libs/libs \
    python3 tools/verify-human-copy.py local
  ... python3 tools/verify-human-copy.py live

· 변경 범위: portfolio/index.html 1개만(5곳 문구) + tools/verify-human-copy.py. 그 외 전 파일 = safe-20261230-human-copy 태그와 동일.
· 문구 5곳: ① 대문 한 줄 ② 6호 카드 요약 ③ 7호 카드 요약 ④ 제보 배너 ⑤ 푸터 3단락.
· 기존 문구 6종 0건(HTML 원문 + 화면 innerText).
· Playwright 360×800(주 기준) · 360×800 130% 글꼴 확대 · 1280×800(PC, 6·7호 요약 노출).
  가로 넘침 0 · 콘솔/페이지/4xx·5xx 0 · 이미지 로드 · 대문 한 줄 2줄 호흡(어절 끊김 0) · 푸터 3단락.
· live: HTTP 200 · 서빙 바이트 == 로컬 파일 · 스크린샷 2장(downloads/narutr-human-copy-top-360.png · -bot-360.png).
"""
import functools
import hashlib
import os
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
VERIFY_DIR = '/workspace/tmp/human-copy-verify'
SAFE_TAG = 'safe-20261230-human-copy'
CACHE_Q = '20261230-human-copy'
SHOT_TOP = os.path.join(OUT, 'narutr-human-copy-top-360.png')
SHOT_BOT = os.path.join(OUT, 'narutr-human-copy-bot-360.png')

OLD = [
    '익숙한 거리에도 새로운 이야기가 있습니다. 오늘도 우리 동네를 조금 더 가까이 들여다봅니다.',
    '문이 잠긴 줄 알았던 24시간 무인 쉼터. 문밖 유리 너머로 확인한 내부와 QR 출입 방법까지 정리했어요.',
    '하나카드 전용 IC카드로 재발급하는 기간과 선한영향력가게 3곳, 웅상권 식사 가맹점 참고 목록 30곳을 모았어요.',
    '우리 동네에서 꼭 알아야 할 소식이 있나요? 제보·취재 요청을 보내 주시면 직접 확인해 기록합니다.',
    '현장과 공식 자료를 확인한 범위에서 전합니다. 가기 전에 전화로 한 번 더 확인해 두시면 좋아요.',
    '글은 세 필명으로 나눠 써요. 뱃사공은 현장 기록·에세이, 지킴이는 생활정보, 나그네는 동네 쉼표입니다. 현장 확인·촬영·최종 판단은 제가 직접 하고, 문장 정리에는 AI 도구를 활용합니다.',
]

HERO_1 = '맨날 지나던 길인데'
HERO_2 = '어느 날 문득 ‘저건 뭐지?’ 싶을 때 있잖아요.'
DESC6 = '문이 잠겨 있으면 보통 그냥 돌아서잖아요. 여긴 QR로 여는 24시간 무인 쉼터예요. 안이 어떤지 밖에서 먼저 보고, 들어가는 법도 챙겨 가세요.'
DESC7 = '아이 급식카드, 지금 쓰는 건 12월 31일 밤까지예요. 하나카드 IC카드 새로 받는 것부터 챙기세요. 밥 먹을 곳은 선한영향력가게 3곳, 웅상권 식사 가맹점 30곳을 보시면 돼요.'
REPORT = '“여기 이거 바뀌었던데?” 그런 거 있으면 툭 알려 주세요. 확인해 볼게요.'
FOOT = [
    '가시기 전엔 전화 한 통 해 보세요. 현장과 공식 자료로 확인한 데까지만 적은 거라, 그새 달라졌을 수 있어요.',
    '글에는 이름이 셋 나와요. 현장 이야기와 에세이는 뱃사공, 살림에 필요한 정보는 지킴이가 씁니다. 나그네 글은 잠깐 쉬어 가는 동네 쉼표고요.',
    '현장 확인과 촬영, 마지막 결정은 제가 직접 해요. 문장을 다듬을 땐 AI 도구의 손도 빌립니다.',
]
NEW_HTML = [
    f'<p class="pf-intro-sub">{HERO_1}<br>{HERO_2}</p>',
    f'<span class="pf-feat-desc">{DESC6}</span>',
    f'<span class="pf-feat-desc">{DESC7}</span>',
    f'<p class="pf-report-desc">{REPORT}</p>',
    f'<p class="pf-foot-desc">{FOOT[0]}</p>',
    f'<p class="pf-foot-desc pf-foot-pen">{FOOT[1]}</p>',
    f'<p class="pf-foot-desc">{FOOT[2]}</p>',
]

results = []


def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  -> ' + str(detail)), flush=True)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(QuietHandler, directory=ROOT)
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def fetch_bytes(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'narutr-verify/1.0', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    return sha(open(p, 'rb').read())


def git_show(rel):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{SAFE_TAG}:{rel}'], capture_output=True, check=True).stdout


def new_ctx(b, width=360, height=800):
    ctx = b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=2,
                        is_mobile=(width < 800), has_touch=(width < 800), locale='ko-KR')
    if MODE == 'local':
        ctx.route('https://static.cloudflareinsights.com/**',
                  lambda route: route.fulfill(status=200, content_type='application/javascript', body=''))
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


PAGE_JS = r"""
() => {
  const de = document.documentElement;
  const q = s => document.querySelector(s);
  const qa = s => Array.from(document.querySelectorAll(s));
  const norm = t => (t || '').replace(/\s+/g, ' ').trim();
  const cs = (el, p) => getComputedStyle(el)[p];
  const out = { overflow: Math.ceil(de.scrollWidth - window.innerWidth), vw: window.innerWidth };
  // 대문 한 줄: 2줄 호흡 (Range 줄 사각형)
  const sub = q('.pf-intro-sub');
  if (sub) {
    const rg = document.createRange();
    rg.selectNodeContents(sub);
    const rects = Array.from(rg.getClientRects()).filter(r => r.width > 0);
    const tops = Array.from(new Set(rects.map(r => Math.round(r.top))));
    out.sub = {
      text: sub.innerText,
      html: sub.innerHTML,
      display: cs(sub, 'display'),
      lines: tops.length,
      maxRight: Math.round(Math.max(...rects.map(r => r.right)) * 10) / 10,
      boxRight: Math.round(sub.getBoundingClientRect().right * 10) / 10,
      boxLeft: Math.round(sub.getBoundingClientRect().left * 10) / 10,
      sw: sub.scrollWidth, cw: sub.clientWidth,
      h: Math.round(sub.getBoundingClientRect().height),
    };
  }
  out.introTitle = q('.pf-intro-title') ? norm(q('.pf-intro-title').innerText) : null;
  out.region = q('.pf-intro-region') ? norm(q('.pf-intro-region').innerText) : null;
  out.feats = qa('.pf-feat').map(a => ({
    href: a.getAttribute('href'),
    title: norm(a.querySelector('.pf-feat-title') ? a.querySelector('.pf-feat-title').textContent : ''),
    desc: a.querySelector('.pf-feat-desc') ? norm(a.querySelector('.pf-feat-desc').textContent) : null,
    descDisplay: a.querySelector('.pf-feat-desc') ? cs(a.querySelector('.pf-feat-desc'), 'display') : null,
    descH: a.querySelector('.pf-feat-desc') ? Math.round(a.querySelector('.pf-feat-desc').getBoundingClientRect().height) : 0,
    descSW: a.querySelector('.pf-feat-desc') ? a.querySelector('.pf-feat-desc').scrollWidth : 0,
    descCW: a.querySelector('.pf-feat-desc') ? a.querySelector('.pf-feat-desc').clientWidth : 0,
    h: Math.round(a.getBoundingClientRect().height),
  }));
  out.rows = qa('.pf-row').length;
  out.report = q('.pf-report-desc') ? {
    text: norm(q('.pf-report-desc').innerText), display: cs(q('.pf-report-desc'), 'display'),
    h: Math.round(q('.pf-report-desc').getBoundingClientRect().height),
    sw: q('.pf-report-desc').scrollWidth, cw: q('.pf-report-desc').clientWidth,
  } : null;
  out.reportBtn = q('.pf-report-btn') ? { text: norm(q('.pf-report-btn').textContent), href: q('.pf-report-btn').getAttribute('href') } : null;
  out.foot = qa('.pf-foot-desc').map(p => ({ text: norm(p.innerText), cls: p.className, display: cs(p, 'display') }));
  out.footBrand = q('.pf-foot-brand') ? norm(q('.pf-foot-brand').innerText) : null;
  out.footCopy = q('.pf-foot-copy') ? norm(q('.pf-foot-copy').innerText) : null;
  out.bodyText = norm(document.body.innerText);
  out.imgs = qa('img').map(i => ({ src: i.getAttribute('src'), nw: i.naturalWidth, complete: i.complete }));
  out.issues = [];
  for (const el of qa('.pf-main *, .pf-foot *')) {
    if (el.closest('.sr-only')) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    if (r.right > window.innerWidth + 0.5 || r.left < -0.5) {
      out.issues.push('outside viewport: ' + (el.className || el.tagName) + ' ' + norm(el.innerText || '').slice(0, 14));
    }
    if (el.scrollWidth > el.clientWidth + 1 && !['pf-row-tag'].includes(el.className)) {
      out.issues.push('scrollOverflow: ' + (el.className || el.tagName) + ' ' + (el.scrollWidth - el.clientWidth));
    }
  }
  return out;
}
"""

SCALE_JS = """
(factor) => {
  const els = Array.from(document.querySelectorAll('body *'));
  const base = els.map(el => parseFloat(getComputedStyle(el).fontSize));
  els.forEach((el, i) => { el.style.fontSize = (base[i] * factor).toFixed(2) + 'px'; });
  return els.length;
}
"""


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(VERIFY_DIR, exist_ok=True)

    idx_path = os.path.join(ROOT, 'portfolio/index.html')
    idx = open(idx_path, encoding='utf-8').read()
    safe_idx = git_show('portfolio/index.html').decode('utf-8')

    # ---------- 1) 정적 검사 ----------
    hits = {o[:16]: idx.count(o) for o in OLD if o in idx}
    check('기존 문구 6종 HTML 원문 0건', not hits, hits)
    miss = [n[:36] for n in NEW_HTML if n not in idx]
    check('교체 문구 7줄(대문 1 · 6호/7호 요약 2 · 제보 1 · 푸터 3단락) 그대로 반영', not miss, miss)
    check('대문 한 줄 = 2줄 호흡(<br>) · 6호/7호 카드 요약 · 제보 배너 각 1곳',
          idx.count(HERO_1) == 1 and idx.count(DESC6) == 1 and idx.count(DESC7) == 1 and idx.count(REPORT) == 1,
          (idx.count(HERO_1), idx.count(DESC6), idx.count(DESC7), idx.count(REPORT)))
    check('푸터 = pf-foot-desc 3단락(2번째 pf-foot-pen 유지) · 기존 2단락 구조 대체',
          idx.count('class="pf-foot-desc">' + FOOT[0]) == 1 and idx.count('class="pf-foot-desc pf-foot-pen">' + FOOT[1]) == 1 and idx.count('class="pf-foot-desc">' + FOOT[2]) == 1)
    # head 완전 무변경
    head_now = idx.split('</head>', 1)[0]
    head_safe = safe_idx.split('</head>', 1)[0]
    check('head 완전 무변경 (title·description·robots·canonical·og·twitter·JSON-LD·css/js 링크)', head_now == head_safe)
    # 변경이 5곳 문구 줄에만 한정: 줄 단위 비교
    old_lines = safe_idx.splitlines()
    new_lines = idx.splitlines()
    removed = [l.strip() for l in old_lines if l not in new_lines]
    added = [l.strip() for l in new_lines if l not in old_lines]
    exp_removed = {
        f'<p class="pf-intro-sub">{OLD[0]}</p>',
        f'<span class="pf-feat-desc">{OLD[1]}</span>',
        f'<span class="pf-feat-desc">{OLD[2]}</span>',
        f'<p class="pf-report-desc">{OLD[3]}</p>',
        f'<p class="pf-foot-desc">{OLD[4]}</p>',
        f'<p class="pf-foot-desc pf-foot-pen">{OLD[5]}</p>',
    }
    exp_added = {n for n in NEW_HTML}
    check('줄 단위 diff = 교체 문구 줄에만 한정 (다른 마크업 무변경)', set(removed) == exp_removed and set(added) == exp_added,
          {'removed': sorted(set(removed) - exp_removed)[:2], 'added': sorted(set(added) - exp_added)[:2],
           'missing_removed': sorted(exp_removed - set(removed))[:2], 'missing_added': sorted(exp_added - set(added))[:2]})
    check('줄 수 변화 0 (6줄 제거 → 7줄 추가 = +1, 푸터 2→3단락)', len(new_lines) - len(old_lines) == 1, len(new_lines) - len(old_lines))

    if MODE == 'local':
        untracked = [l[3:] for l in subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '-uall'], capture_output=True, text=True).stdout.splitlines() if l.startswith('?? ')]
        changed = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', SAFE_TAG], capture_output=True, text=True).stdout.split()
        allowed = {'portfolio/index.html', 'tools/verify-human-copy.py'}
        bad_scope = [p for p in sorted(set(changed) | set(untracked)) if p not in allowed]
        check('local 변경 범위 = portfolio/index.html · tools/verify-human-copy.py 만 (보호 구역 무변경)', not bad_scope, bad_scope)
        check('safe 태그 = 1dccf11 (복원점)', subprocess.run(['git', '-C', ROOT, 'rev-parse', SAFE_TAG + '^{commit}'], capture_output=True, text=True).stdout.strip().startswith('1dccf11'))

    srv = serve() if MODE == 'local' else None
    try:
        page_url = BASE + f'/portfolio/?v={CACHE_Q}'
        st, raw = fetch_bytes(page_url)
        check(f'{MODE} HTTP 200 /portfolio/?v={CACHE_Q}', st == 200, st)
        live_txt = raw.decode('utf-8', errors='replace')
        check(f'{MODE} 서빙 바이트 == 로컬 portfolio/index.html', sha(raw) == sha_file(idx_path))

        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])

            # ---------- 2) 360×800 ----------
            ctx = new_ctx(b, 360, 800)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            attach(pg, logs)
            pg.goto(page_url, wait_until='load')
            pg.wait_for_timeout(900)
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager';})")
            pg.wait_for_timeout(900)
            r = pg.evaluate(PAGE_JS)
            check('360: 가로 넘침 0', r['overflow'] <= 0, r['overflow'])
            check('360: 콘솔/페이지/4xx·5xx 에러 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
            check('360: 이미지 전부 로드(깨진 이미지 0) · 9장', all(i['complete'] and i['nw'] > 0 for i in r['imgs']) and len(r['imgs']) == 9, (len(r['imgs']), [i['src'] for i in r['imgs'] if not i['nw']]))
            check('360: 화면밖·내부 넘침 0', not r['issues'], r['issues'][:6])
            check('360: 대문 한 줄 = 새 문구 2줄 호흡 (어절 끊김 0 · 상자 안)', r['sub']['lines'] == 2 and r['sub']['text'] == HERO_1 + '\n' + HERO_2 and r['sub']['maxRight'] <= r['sub']['boxRight'] + 0.5 and r['sub']['sw'] <= r['sub']['cw'] + 1, r['sub'])
            check('360: 대문 제목·지역 칩 무변경', r['introTitle'] == '우리가 미처 몰랐던 동네의 작은 이야기' and r['region'] == '양산 웅상권 (덕계·평산·서창·소주)', (r['introTitle'], r['region']))
            check('360: 6호·7호 카드 = 새 요약(DOM) · 카드 2장 · 피드 6장', len(r['feats']) == 2 and r['feats'][0]['desc'] == DESC6 and r['feats'][1]['desc'] == DESC7 and r['rows'] == 6, [f['desc'][:18] for f in r['feats']])
            check('360: 제보 배너 = 새 문구 · 버튼 mailto 유지', r['report']['text'] == REPORT and r['report']['display'] != 'none' and r['reportBtn']['text'] == '제보·요청 보내기' and r['reportBtn']['href'] == 'mailto:narutr.desk@gmail.com', r['report'])
            check('360: 푸터 3단락 = 새 문구 그대로', [f['text'] for f in r['foot']] == FOOT and all(f['display'] != 'none' for f in r['foot']), [f['text'][:18] for f in r['foot']])
            check('360: 기존 문구 0건 (화면 innerText)', not any(o in r['bodyText'] for o in OLD))

            # 360 스크린샷(로컬 확인용)
            pg.evaluate('window.scrollTo(0,0)')
            pg.wait_for_timeout(400)
            top_p = SHOT_TOP if MODE == 'live' else os.path.join(VERIFY_DIR, 'human-copy-top-360.png')
            bot_p = SHOT_BOT if MODE == 'live' else os.path.join(VERIFY_DIR, 'human-copy-bot-360.png')
            pg.screenshot(path=top_p)
            pg.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
            pg.wait_for_timeout(500)
            pg.screenshot(path=bot_p)
            check('360: 스크린샷 2장 저장 (top · bot)', os.path.exists(top_p) and os.path.exists(bot_p) and os.path.getsize(top_p) > 50000 and os.path.getsize(bot_p) > 50000,
                  (os.path.getsize(top_p) if os.path.exists(top_p) else 0, os.path.getsize(bot_p) if os.path.exists(bot_p) else 0))
            ctx.close()

            # ---------- 3) 360×800 130% 글꼴 확대 — 넘침 0 ----------
            ctx = new_ctx(b, 360, 800)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            attach(pg, logs)
            pg.goto(page_url, wait_until='load')
            pg.wait_for_timeout(800)
            pg.evaluate(SCALE_JS, 1.3)
            pg.wait_for_timeout(400)
            r2 = pg.evaluate(PAGE_JS)
            check('360z130: 가로 넘침 0 · 화면밖·내부 넘침 0', r2['overflow'] <= 0 and not r2['issues'], (r2['overflow'], r2['issues'][:4]))
            check('360z130: 콘솔/페이지 에러 0', not logs['console'] and not logs['pageerror'] and not logs['bad'], logs)
            check('360z130: 새 문구 5곳 그대로 · 푸터 3단락', r2['sub']['text'] == HERO_1 + '\n' + HERO_2 and r2['feats'][0]['desc'] == DESC6 and r2['feats'][1]['desc'] == DESC7 and r2['report']['text'] == REPORT and [f['text'] for f in r2['foot']] == FOOT)
            ctx.close()

            # ---------- 4) 1280×800 (PC — 6·7호 요약 노출) ----------
            ctx = new_ctx(b, 1280, 800)
            pg = ctx.new_page()
            logs = {'console': [], 'pageerror': [], 'bad': []}
            attach(pg, logs)
            pg.goto(page_url, wait_until='load')
            pg.wait_for_timeout(900)
            pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager';})")
            pg.wait_for_timeout(900)
            r3 = pg.evaluate(PAGE_JS)
            check('1280: 가로 넘침 0 · 콘솔 에러 0 · 넘침 0', r3['overflow'] <= 0 and not logs['console'] and not logs['pageerror'] and not logs['bad'] and not r3['issues'], (r3['overflow'], logs, r3['issues'][:4]))
            check('1280: 6호·7호 카드 요약 = 새 문구가 실제로 보임(display block)', all(f['descDisplay'] == 'block' and f['descH'] > 0 for f in r3['feats']) and r3['feats'][0]['desc'] == DESC6 and r3['feats'][1]['desc'] == DESC7, r3['feats'])
            check('1280: 대문 한 줄 2줄 호흡 · 제보·푸터 3단락 새 문구', r3['sub']['lines'] == 2 and r3['report']['text'] == REPORT and [f['text'] for f in r3['foot']] == FOOT, (r3['sub']['lines'], r3['report']['text'][:16], len(r3['foot'])))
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
