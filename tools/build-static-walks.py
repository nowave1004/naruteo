#!/usr/bin/env python3
"""나·루터 1~5호 독립 정적 페이지 생성 — work/naruteo/walk/{n}/index.html

index.html 안의 상세 읽기 뷰(article.walk-article) 한 편씩을 그대로 떼어 내어,
JS 없이도 크롤러가 제목·부제·필명·작성일·본문·이미지를 읽을 수 있는 정적 HTML 로 굽는다.

 · <head>: title, description, canonical, og:*, twitter:*, article:*, JSON-LD(BlogPosting)
 · 본문: 기존 styles.css 클래스 그대로 (디자인 동일) — 자산 경로만 /assets/ 로 절대화
 · 뒤로가기·로고 → / , '다른 이야기 이어 보기' 카드 → /walk/{n}/
 · 공유 버튼 → https://narouter.kr/walk/{n}/ 복사 (작은 인라인 스크립트)
"""
import html
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SITE = 'https://narouter.kr'
STYLE_VER = 'styles.css?v=20261222-1'
# 2026-12-20 임시 오픈 준비 PIN 잠금 게이트 — 오픈 베타 때 이 블록·gate.css·gate.js 삭제로 해제
GATE_HEAD = '''<!-- GATE:HEAD — 2026-12-20 임시 오픈 준비 PIN 잠금 게이트. 오픈 베타 때 이 블록과 /assets/gate.css·/assets/gate.js 를 지우면 원상복귀(복원점 safe-20261220-gate) -->
<style>html.gate-locked{overflow:hidden!important;background:#0E1525}html.gate-locked body{display:none!important}</style>
<script>
(function(){try{var d=document.documentElement,t=null;try{t=localStorage.getItem('narouter:gate')}catch(e){}if(t!=='485915bc4c216075d2a3c77ee94bae240e06a8379d010b039e62bbb5c394c96c'){d.classList.add('gate-locked');d.classList.add('skip-intro');d.classList.remove('intro-lock')}}catch(e){d.classList.add('gate-locked')}})();
</script>
<link rel="stylesheet" href="/assets/gate.css?v=20261220-1">
<script src="/assets/gate.js?v=20261220-2"></script>
<!-- /GATE:HEAD -->
'''

src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

# ---- 대문 카드에서 썸네일·폭·높이·지역 태그를 읽는다 ----
cards = {}
for m in re.finditer(r'<a class="walk-card" id="walkCard\d*"[^>]*href="/walk/(\d)/"(.*?)</a>',
                     src, re.S):
    n, body = m.group(1), m.group(2)
    pid = 'walk' + n
    img = re.search(r'<img class="walk-card-thumb([^"]*)" src="([^"]+)" width="(\d+)" height="(\d+)"', body)
    tag = re.search(r'<span class="walk-card-tag">(.*?)</span>', body).group(1)
    cards[pid] = {
        'n': n,
        'tag': tag,                                   # '3호 동네 쉼표 · 양산 덕계'
        'no': tag.split(' · ')[0],                     # '3호 동네 쉼표'
        'thumb': img.group(2),
        'w': img.group(3),
        'h': img.group(4),
        'low': 'walk-card-thumb--low' in img.group(1),
    }

# ---- 본문 article 블록 ----
articles = {}
for m in re.finditer(r'<article class="walk-article"([^>]*)>(.*?)</article>', src, re.S):
    attrs, body = m.group(1), m.group(2)
    pid = re.search(r'data-article="(walk\d)"', attrs).group(1)
    articles[pid] = (attrs, body)

ORDER = ['walk1', 'walk2', 'walk3', 'walk4', 'walk5']
assert sorted(cards) == ORDER and sorted(articles) == ORDER, (sorted(cards), sorted(articles))


def plain(s):
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', ' ', s).strip()


# 각 호 제목(정적 카드용) — 대문 카드/본문과 같은 문자열
TITLES = {pid: plain(re.search(r'<h3 class="walk-title"[^>]*>(.*?)</h3>', articles[pid][1], re.S).group(1))
          for pid in ORDER}


def esc(s):
    return html.escape(s, quote=True)


def build(pid):
    n = cards[pid]['n']
    url = f'{SITE}/walk/{n}/'
    attrs, body = articles[pid]

    eyebrow = plain(re.search(r'<p class="walk-eyebrow">(.*?)</p>', body, re.S).group(1))
    title = plain(re.search(r'<h3 class="walk-title"[^>]*>(.*?)</h3>', body, re.S).group(1))
    sub = plain(re.search(r'<p class="walk-sub">(.*?)</p>', body, re.S).group(1))
    meta = re.findall(r'<span>(.*?)</span>', re.search(r'<p class="walk-meta">(.*?)</p>', body, re.S).group(1))
    author, date = plain(meta[0]), plain(meta[1])
    iso = date.replace('.', '-')

    # 설명: 부제 + 본문 앞부분 세 문단 (실제 본문에서 뽑는다)
    paras = [plain(p) for p in re.findall(r'<p>(.*?)</p>', body, re.S)][:3]
    lead = re.sub(r'\s+', ' ', ' '.join(x for x in paras if x)).strip()
    if len(lead) > 115:
        lead = lead[:113].rstrip() + '…'
    desc = f'{sub} — {lead}' if lead else sub
    if len(desc) > 195:
        desc = desc[:193].rstrip() + '…'

    # ---- 본문 가공 ----
    art = body

    # 1) 상단 제목은 페이지의 h1 으로
    art = art.replace('<h3 class="walk-title"', '<h1 class="walk-title"', 1)
    art = art.replace('</h3>', '</h1>', 1)

    # 2) 공유 버튼 → 이 글의 고유 주소 복사
    art = re.sub(r'data-act="share" data-post="walk\d"', f'data-share="{url}"', art)

    # 3) '다른 이야기 이어 보기' — JS 대신 정적 카드(각 글 주소로 이동)
    idx = ORDER.index(pid)
    order = ORDER[idx + 1:] + ORDER[:idx]
    more = '\n'.join(
        f'            <a class="walk-more-card" href="{SITE}/walk/{cards[o]["n"]}/">\n'
        f'              <img class="walk-more-thumb{" walk-more-thumb--low" if cards[o]["low"] else ""}" '
        f'src="{esc(cards[o]["thumb"])}" alt="" loading="lazy" decoding="async">\n'
        f'              <span class="walk-more-body">\n'
        f'                <span class="walk-more-no">{esc(cards[o]["no"])}</span>\n'
        f'                <span class="walk-more-name">{esc(TITLES[o])}</span>\n'
        f'              </span>\n'
        f'            </a>'
        for o in order)
    art = re.sub(r'<div class="walk-more-list" data-own="walk\d+"></div>', more, art)

    # 4) 글 처음으로 버튼 — 인라인 스크립트가 처리
    art = art.replace('data-act="walk-top"', 'data-top')

    # 5) 이미지·영상 경로 절대화 (/walk/{n}/ 안에서도 대문과 같은 자산)
    art = re.sub(r'(src|poster)="assets/', r'\1="/assets/', art)

    # 6) 대문에서 쓰던 hidden 속성 제거 — 이 페이지에서는 항상 보인다
    open_tag = f'<article class="walk-article"{attrs}>'.replace(' hidden', '')
    open_tag = open_tag.replace('aria-labelledby="walk-title"', 'aria-labelledby="walk-title"')
    article_html = open_tag + art + '</article>'

    ld = {
        '@context': 'https://schema.org',
        '@type': 'BlogPosting',
        'headline': title,
        'description': desc,
        'image': [f'{SITE}/{cards[pid]["thumb"]}'],
        'datePublished': iso,
        'dateModified': iso,
        'author': {'@type': 'Person', 'name': author, 'url': f'{SITE}/'},
        'publisher': {'@type': 'Organization', 'name': '나·루터', 'url': f'{SITE}/'},
        'mainEntityOfPage': {'@type': 'WebPage', '@id': url},
        'inLanguage': 'ko',
        'isPartOf': {'@type': 'Blog', 'name': '나·루터 동네 산책', 'url': f'{SITE}/'},
    }

    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)} — 나·루터</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#1F2A44">
<link rel="icon" type="image/svg+xml" href="/assets/icon.svg">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="manifest" href="/manifest.json">
<meta property="og:type" content="article">
<meta property="og:site_name" content="나·루터">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/{esc(cards[pid]['thumb'])}">
<meta property="og:image:secure_url" content="{SITE}/{esc(cards[pid]['thumb'])}">
<meta property="og:image:width" content="{cards[pid]['w']}">
<meta property="og:image:height" content="{cards[pid]['h']}">
<meta property="og:image:alt" content="{esc(title)}">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{iso}">
<meta property="article:author" content="{esc(author)}">
<meta property="article:section" content="{esc(eyebrow)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/{esc(cards[pid]['thumb'])}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/{STYLE_VER}">
<style>
  /* 정적 페이지 전용 — 리더를 첫 화면부터 띄운 상태로 둔다 */
  body.reader-open{{overflow:hidden}}
  a.reader-back,a.reader-brand,a.walk-more-card{{text-decoration:none;-webkit-tap-highlight-color:transparent}}
  a.reader-back{{color:var(--navy)}}
</style>
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
{GATE_HEAD}</head>
<body class="reader-open">

<section class="reader" id="reader" aria-label="{esc(eyebrow)} 전문">
  <div class="reader-bar">
    <a class="reader-back" href="/" aria-label="나·루터 홈으로 돌아가기">←</a>
    <a class="reader-brand" href="/" aria-label="나·루터 홈 대문으로">
      <img src="/assets/icon.svg" alt="" width="26" height="26">
      <span class="reader-brand-text">나<span class="brand-dot">·</span>루터</span>
    </a>
    <span class="reader-tag">{esc(eyebrow.split(" · ")[0])}</span>
  </div>
  <div class="reader-scroll" id="readerScroll">
        {article_html}
  </div>
</section>

<div id="toast" class="toast" role="status" aria-live="polite" hidden></div>

<script>
(function () {{
  var toastTimer = null;
  function toast(msg) {{
    var t = document.getElementById('toast');
    t.textContent = msg; t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {{ t.hidden = true; }}, 2200);
  }}
  function legacyCopy(text) {{
    try {{
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.top = '-1000px';
      document.body.appendChild(ta); ta.select();
      var ok = document.execCommand('copy');
      ta.parentNode.removeChild(ta);
      return ok;
    }} catch (e) {{ return false; }}
  }}
  function copyLink(url) {{
    var ok = function () {{ toast('글 주소를 복사했어요! 카톡이나 카페에 바로 붙여넣으세요.'); }};
    var fail = function () {{ toast('주소 자동 복사가 안 됐어요 — 주소창의 링크를 길게 눌러 복사해 주세요'); }};
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(url).then(ok, function () {{ if (legacyCopy(url)) ok(); else fail(); }});
      return;
    }}
    if (legacyCopy(url)) ok(); else fail();
  }}
  document.addEventListener('click', function (e) {{
    var s = e.target.closest('[data-share]');
    if (s) {{ e.preventDefault(); copyLink(s.getAttribute('data-share')); return; }}
    var u = e.target.closest('[data-top]');
    if (u) {{
      e.preventDefault();
      var box = document.getElementById('readerScroll');
      if (!box) return;
      var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      box.scrollTo({{ top: 0, behavior: reduce ? 'auto' : 'smooth' }});
    }}
  }});
}})();
</script>
</body>
</html>
'''


for pid in ORDER:
    d = os.path.join(ROOT, 'walk', cards[pid]['n'])
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'index.html')
    open(out, 'w', encoding='utf-8').write(build(pid))
    print('wrote', os.path.relpath(out, ROOT))
