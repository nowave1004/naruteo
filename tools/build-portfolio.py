#!/usr/bin/env python3
"""나·루터 공개 포트폴리오 정적 상세 페이지 생성 — work/naruteo/portfolio/{1~5}/index.html

walk/{n}/index.html(본진 잠금 게이트가 붙은 글)에서 <article class="walk-article"> 본문만 그대로 떼어 내어,
비밀번호 게이트(GATE:HEAD · gate.css · gate.js) 없이 누구나 읽을 수 있는 공개 포트폴리오 상세로 굽는다.

 · 주소: https://narouter.kr/portfolio/{n}/ (canonical · og:url · JSON-LD mainEntityOfPage)
 · <head>: title · description · robots(index, follow) · og · twitter · BlogPosting JSON-LD
 · 상단 바 뒤로가기·로고 → /portfolio/ (잠금 본진 / 로 보내지 않는다)
 · '다른 이야기 이어 보기' 카드 → /portfolio/{m}/ , 공유 버튼 → https://narouter.kr/portfolio/{n}/
 · 본문 문장·사진·영상·클래스는 원본 그대로(색감·배율·구도 변경 0)
 · 기존 walk/1~5 · index.html · assets/gate.* 는 읽기만 하고 한 줄도 수정하지 않는다.

실행: python3 tools/build-portfolio.py
"""
import html
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SITE = 'https://narouter.kr'
STYLE_VER = 'styles.css?v=20261217-6'
PF_CSS_VER = 'portfolio.css?v=20261222-2'
ORDER = ['1', '2', '3', '4', '5']

SHARE_SCRIPT = '''<script>
(function () {
  var toastTimer = null;
  function toast(msg) {
    var t = document.getElementById('toast');
    t.textContent = msg; t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.hidden = true; }, 2200);
  }
  function legacyCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.top = '-1000px';
      document.body.appendChild(ta); ta.select();
      var ok = document.execCommand('copy');
      ta.parentNode.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }
  function copyLink(url) {
    var ok = function () { toast('글 주소를 복사했어요! 카톡이나 카페에 바로 붙여넣으세요.'); };
    var fail = function () { toast('주소 자동 복사가 안 됐어요 — 주소창의 링크를 길게 눌러 복사해 주세요'); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(ok, function () { if (legacyCopy(url)) ok(); else fail(); });
      return;
    }
    if (legacyCopy(url)) ok(); else fail();
  }
  document.addEventListener('click', function (e) {
    var s = e.target.closest('[data-share]');
    if (s) { e.preventDefault(); copyLink(s.getAttribute('data-share')); return; }
    var u = e.target.closest('[data-top]');
    if (u) {
      e.preventDefault();
      var box = document.getElementById('readerScroll');
      if (!box) return;
      var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      box.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    }
  });
})();
</script>'''


def plain(s):
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def esc(s):
    return html.escape(s, quote=True)


def read_walk(n):
    path = os.path.join(ROOT, 'walk', n, 'index.html')
    src = open(path, encoding='utf-8').read()
    head = src.split('</head>', 1)[0]

    def meta(name):
        m = re.search(r'<meta (?:name|property)="' + re.escape(name) + r'" content="(.*?)">', head)
        return html.unescape(m.group(1)) if m else ''

    am = re.search(r'<article class="walk-article".*?</article>', src, re.S)
    assert am, f'walk/{n}: article block not found'
    art = am.group(0)

    eyebrow = plain(re.search(r'<p class="walk-eyebrow">(.*?)</p>', art, re.S).group(1))
    title = plain(re.search(r'<h1 class="walk-title"[^>]*>(.*?)</h1>', art, re.S).group(1))
    sub = plain(re.search(r'<p class="walk-sub">(.*?)</p>', art, re.S).group(1))
    meta_spans = re.findall(r'<span>(.*?)</span>', re.search(r'<p class="walk-meta">(.*?)</p>', art, re.S).group(1))
    author, date = plain(meta_spans[0]), plain(meta_spans[1])
    iso = meta('article:published_time') or date.replace('.', '-')
    og_image = meta('og:image')
    og_w = meta('og:image:width') or '900'
    og_h = meta('og:image:height') or '1200'

    paras = [plain(p) for p in re.findall(r'<p>(.*?)</p>', art, re.S)][:3]
    lead = re.sub(r'\s+', ' ', ' '.join(x for x in paras if x)).strip()
    if len(lead) > 150:
        lead = lead[:148].rstrip() + '…'
    desc_core = f'{sub} — {lead}' if lead else sub
    if len(desc_core) > 132:
        desc_core = desc_core[:130].rstrip() + '…'
    desc = f'{desc_core} · 나·루터(나루TR) 공개 포트폴리오'
    if len(desc) > 200:
        desc = desc[:198].rstrip() + '…'

    return {
        'n': n, 'art': art, 'eyebrow': eyebrow, 'title': title, 'sub': sub,
        'author': author, 'date': date, 'iso': iso,
        'og_image': og_image, 'og_w': og_w, 'og_h': og_h, 'desc': desc,
    }


def rewrite_article(art, n):
    # 1) 공유 버튼 → 공개 포트폴리오 주소 복사
    art = re.sub(r'data-share="https://narouter\.kr/walk/' + n + r'/"',
                 f'data-share="{SITE}/portfolio/{n}/"', art)
    # 2) '다른 이야기 이어 보기' → 잠금 경로 /walk/ 가 아니라 공개 /portfolio/{m}/
    art = re.sub(r'href="https://narouter\.kr/walk/(\d)/"', r'href="/portfolio/\1/"', art)
    # 3) 안전 확인 — 잠금 경로·게이트 흔적이 남아 있으면 실패
    assert '/walk/' not in art, f'portfolio/{n}: /walk/ link remains'
    assert 'gate' not in art.lower(), f'portfolio/{n}: gate markup remains'
    return art


def build(w):
    n = w['n']
    url = f'{SITE}/portfolio/{n}/'
    art = rewrite_article(w['art'], n)

    ld = {
        '@context': 'https://schema.org',
        '@type': 'BlogPosting',
        'headline': w['title'],
        'description': w['desc'],
        'image': [w['og_image']],
        'datePublished': w['iso'],
        'dateModified': w['iso'],
        'author': {'@type': 'Person', 'name': w['author'], 'url': f'{SITE}/portfolio/'},
        'publisher': {'@type': 'Organization', 'name': '나·루터', 'alternateName': '나루TR', 'url': f'{SITE}/portfolio/'},
        'mainEntityOfPage': {'@type': 'WebPage', '@id': url},
        'inLanguage': 'ko',
        'isPartOf': {'@type': 'Blog', 'name': '나·루터 공개 포트폴리오 (나루TR)', 'url': f'{SITE}/portfolio/'},
    }

    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(w['title'])} — 나·루터 (나루TR) 공개 포트폴리오</title>
<meta name="description" content="{esc(w['desc'])}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#1F2A44">
<link rel="icon" type="image/svg+xml" href="/assets/icon.svg">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="manifest" href="/manifest.json">
<meta property="og:type" content="article">
<meta property="og:site_name" content="나·루터">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{esc(w['title'])}">
<meta property="og:description" content="{esc(w['desc'])}">
<meta property="og:image" content="{esc(w['og_image'])}">
<meta property="og:image:secure_url" content="{esc(w['og_image'])}">
<meta property="og:image:width" content="{esc(w['og_w'])}">
<meta property="og:image:height" content="{esc(w['og_h'])}">
<meta property="og:image:alt" content="{esc(w['title'])}">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{esc(w['iso'])}">
<meta property="article:author" content="{esc(w['author'])}">
<meta property="article:section" content="{esc(w['eyebrow'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(w['title'])}">
<meta name="twitter:description" content="{esc(w['desc'])}">
<meta name="twitter:image" content="{esc(w['og_image'])}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/{STYLE_VER}">
<link rel="stylesheet" href="/portfolio/{PF_CSS_VER}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body class="reader-open">

<section class="reader" id="reader" aria-label="{esc(w['eyebrow'])} 전문 — 나·루터 공개 포트폴리오">
  <div class="reader-bar">
    <a class="reader-back" href="/portfolio/" aria-label="포트폴리오 목록으로 돌아가기">←</a>
    <a class="reader-brand" href="/portfolio/" aria-label="나·루터 공개 포트폴리오 목록">
      <img src="/assets/icon.svg" alt="" width="26" height="26">
      <span class="reader-brand-text">나<span class="brand-dot">·</span>루터</span>
    </a>
    <span class="reader-tag">나루TR · 포트폴리오</span>
  </div>
  <div class="reader-scroll" id="readerScroll">
{art}
        <footer class="pf-detail-foot">
          <p class="pf-detail-brand">나<span class="brand-dot">·</span>루터 <b>나루TR</b> — 광고 0% · 양산 웅상권(덕계·평산·서창·소주) 독립 로컬 미디어 · 공개 포트폴리오</p>
          <a class="pf-back-btn" href="/portfolio/">← 포트폴리오 목록으로 돌아가기</a>
        </footer>
  </div>
</section>

<div id="toast" class="toast" role="status" aria-live="polite" hidden></div>

{SHARE_SCRIPT}
</body>
</html>
'''


def main():
    for n in ORDER:
        w = read_walk(n)
        d = os.path.join(ROOT, 'portfolio', n)
        os.makedirs(d, exist_ok=True)
        out = os.path.join(d, 'index.html')
        open(out, 'w', encoding='utf-8').write(build(w))
        print('wrote', os.path.relpath(out, ROOT))


if __name__ == '__main__':
    main()
