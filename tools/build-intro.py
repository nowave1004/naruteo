#!/usr/bin/env python3
"""나·루터 홈 배사공 해돋이 인트로(2.3초 · 쑤욱 열림 줌아웃 퇴장) 마크업 주입 — 2026-12-20

· 홈은 매 방문 재생(2026-12-20 이정석 님 지시) — 재방문 건너뛰기(localStorage) 제거.
· 잠금 중에는 page <head>의 GATE:HEAD(별도 블록, 이 스크립트가 건드리지 않음)가 skip-intro로 막는다.

· apps/naruteo-intro-preview/index.html 의 세로(600×1000) 구도와
  assets/hero.svg 원본(1200×430)의 가로 구도를 합쳐 인라인 SVG 오버레이를 만든다.
· index.html 의
    1) <head>  : intro.css 링크 + 재방문/모션 줄이기 즉시 건너뛰기 인라인 스크립트
    2) <body>  : 인트로 오버레이 + intro.js 스크립트
  를 표식(<!-- INTRO:HEAD --> / <!-- INTRO:OVERLAY:START ~ END -->) 사이에 멱등하게 넣는다.
· /walk/1~5/ 정적 페이지와 본문·메타·sitemap·robots 는 건드리지 않는다.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent            # work/naruteo
WS = ROOT.parent.parent                                   # /workspace
PREVIEW = WS / 'apps' / 'naruteo-intro-preview' / 'index.html'
HERO = ROOT / 'assets' / 'hero.svg'
INDEX = ROOT / 'index.html'

V = '20261220-1'


def extract_between(text, start_marker, end_marker, include_end=False):
    i = text.index(start_marker)
    j = text.index(end_marker, i)
    if include_end:
        j += len(end_marker)
    return text[i:j]


def main():
    preview = PREVIEW.read_text(encoding='utf-8')
    hero = HERO.read_text(encoding='utf-8')
    html = INDEX.read_text(encoding='utf-8')

    # ── 세로 구도 조각 (preview) ─────────────────────────────
    p_mount = extract_between(
        preview,
        '<g transform="translate(-310, 340) scale(0.82)">',
        '</g>', include_end=True)
    # 부두 그룹은 안쪽 <g fill="#3A455D">가 있어 첫 </g>에서 끊으면 안 된다 — 보트 주석 직전까지
    p_pier = preview[preview.index('<g transform="translate(-265, 340) scale(0.82)">'):
                     preview.index('<!-- 7. Boatman')].rstrip()
    assert p_pier.endswith('</g>')
    p_pier = p_pier.replace('<g transform="translate(-265, 340) scale(0.82)">',
                            '<g class="js-intro-pier" transform="translate(-265, 340) scale(0.82)">', 1)
    # 보트 블록: <g id="boatGroup" ...> ~ </g> (뒤의 </svg> 직전까지)
    p_boat_full = extract_between(
        preview,
        '<g id="boatGroup" transform="translate(80, 12)">',
        '\n    </svg>').rstrip()
    assert p_boat_full.endswith('</g>')
    p_boat_inner = p_boat_full[len('<g id="boatGroup" transform="translate(80, 12)">'):]
    p_boat_inner = p_boat_inner.rstrip()[:-len('</g>')].rstrip()   # 바깥 g 제거
    p_boat_inner = p_boat_inner.replace('class="oar-anim"', 'class="intro-oar"')

    # ── 가로 구도 조각 (hero.svg 1200×430) ───────────────────
    hero_lines = hero.splitlines()
    w_mount_lines = [ln for ln in hero_lines
                     if any(f'fill="{c}"' in ln for c in ('#D4D9E2', '#C2C9D6', '#AFB8C9'))]
    assert len(w_mount_lines) == 3, len(w_mount_lines)
    w_mount = '<g>\n' + '\n'.join('  ' + ln.strip() for ln in w_mount_lines) + '\n</g>'

    w_pier = extract_between(
        hero,
        '<g>\n    <g fill="#3A455D">',
        '\n  </g>', include_end=True)
    w_pier = w_pier.replace('<g>\n    <g fill="#3A455D">',
                            '<g class="js-intro-pier">\n    <g fill="#3A455D">', 1)

    w_boat_inner = extract_between(
        hero,
        '<g opacity="0.46">',
        '\n  </g>', include_end=True)
    w_boat_inner = w_boat_inner.replace('<g opacity="0.46">', '<g opacity="0.62">', 1)
    # opacity 그룹 통째로(자체 </g> 포함) 유지 — 바깥 닫기는 템플릿이 담당
    assert w_boat_inner.rstrip().endswith('</g>')
    oar_old = '<path d="M638.5 331.8 L677.2 368.4" fill="none" stroke="#1F2A44" stroke-width="3.4" stroke-linecap="round"/>'
    oar_new = ('<g class="intro-oar"><path d="M638.5 331.8 L677.2 368.4" fill="none" '
               'stroke="#1F2A44" stroke-width="3.4" stroke-linecap="round"/></g>')
    assert oar_old in w_boat_inner
    w_boat_inner = w_boat_inner.replace(oar_old, oar_new)

    # ── head 블록 ───────────────────────────────────────────
    head_block = f'''<!-- INTRO:HEAD — 홈 첫 방문 배사공 해돋이 인트로(2.3초 · 쑤욱 열림 줌아웃 퇴장). 2026-12-20부터 홈은 매 방문 재생 · 모션 줄이기 설정이면 첫 페인트 전에 건너뜀(FOUC 0) · 잠금 중에는 뒤의 GATE:HEAD가 skip-intro로 막는다 -->
<script>
(function(){{try{{var d=document.documentElement,r=!!(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches);if(r){{d.classList.add('skip-intro')}}else{{d.classList.add('intro-lock')}}}}catch(e){{document.documentElement.classList.add('skip-intro')}}}})();
</script>
<link rel="stylesheet" href="assets/intro.css?v={V}">

'''

    # ── 오버레이 블록 ───────────────────────────────────────
    overlay = f'''<!-- INTRO:OVERLAY:START — 홈(/) 첫 방문 전용 배사공 해돋이 인트로 (2.3초 · 쑤욱 열림 줌아웃 퇴장) · 2026-12-19 · /walk/1~5/에는 없음 -->
<div class="intro-overlay" id="introOverlay" role="dialog" aria-modal="true" aria-label="나·루터 해돋이 인트로">
  <svg class="intro-scene" id="introScene" viewBox="0 0 600 1000" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient id="introSkyP" gradientUnits="userSpaceOnUse" x1="0" y1="-200" x2="0" y2="582">
        <stop offset="0" stop-color="#FDFAF2"/><stop offset="0.55" stop-color="#FDFAF2"/><stop offset="1" stop-color="#F1EFE7"/>
      </linearGradient>
      <linearGradient id="introWaterP" gradientUnits="userSpaceOnUse" x1="0" y1="582" x2="0" y2="1400">
        <stop offset="0" stop-color="#D6DEE8"/><stop offset="1" stop-color="#BCC9DD"/>
      </linearGradient>
      <linearGradient id="introSkyW" gradientUnits="userSpaceOnUse" x1="0" y1="-500" x2="0" y2="299">
        <stop offset="0" stop-color="#FDFAF2"/><stop offset="0.55" stop-color="#FDFAF2"/><stop offset="1" stop-color="#F1EFE7"/>
      </linearGradient>
      <linearGradient id="introWaterW" gradientUnits="userSpaceOnUse" x1="0" y1="299" x2="0" y2="900">
        <stop offset="0" stop-color="#D6DEE8"/><stop offset="1" stop-color="#BCC9DD"/>
      </linearGradient>
    </defs>

    <!-- 세로 구도(모바일·태블릿 세로) — 600×1000 기준, 화면이 더 길면 viewBox를 위아래로 늘림 -->
    <g id="introScenePortrait" data-logo-x="260" data-logo-from="585" data-logo-to="420" data-boat-from="95" data-boat-to="-160" data-boat-y="12" data-boat-bob="2.5">
      <rect x="-1000" y="-2000" width="2600" height="2582" fill="url(#introSkyP)"/>
      <g class="js-intro-logo" transform="translate(260, 585)" opacity="0">
        <image href="assets/narutr-watermark-navy.png" x="-15" y="-58" width="290" height="128" preserveAspectRatio="xMidYMid meet"/>
      </g>
      {p_mount}
      <rect x="-1000" y="582" width="2600" height="3000" fill="url(#introWaterP)"/>
      <g fill="none" stroke="#1F2A44" stroke-linecap="round" stroke-width="2.4">
        <path class="intro-rip1" d="M60 635 Q165 628 270 635 T480 634" stroke-opacity="0.22"/>
        <path class="intro-rip2" d="M110 688 Q230 681 350 689 T560 687" stroke-opacity="0.18"/>
        <path class="intro-rip3" d="M30 742 Q170 735 310 743 T530 740" stroke-opacity="0.16"/>
        <path class="intro-rip1" d="M150 798 Q290 790 430 798 T590 796" stroke-opacity="0.14"/>
      </g>
      {p_pier}
      <g class="js-intro-boat" transform="translate(95, 12)">{p_boat_inner}</g>
    </g>

    <!-- 가로 구도(PC·가로 화면) — hero.svg 원본 1200×430 비율, viewBox는 JS가 화면 비율에 맞춰 확장 -->
    <g id="introSceneWide" display="none" data-logo-x="730" data-logo-from="390" data-logo-to="150" data-boat-from="230" data-boat-to="-300" data-boat-y="0" data-boat-bob="3">
      <rect x="-500" y="-3000" width="2200" height="3299" fill="url(#introSkyW)"/>
      <g class="js-intro-logo" transform="translate(730, 390)" opacity="0">
        <image href="assets/narutr-watermark-navy.png" x="-190" y="-84" width="380" height="168" preserveAspectRatio="xMidYMid meet"/>
      </g>
      {w_mount}
      <rect x="-500" y="299" width="2200" height="3000" fill="url(#introWaterW)"/>
      <g fill="none" stroke="#1F2A44" stroke-linecap="round" stroke-width="3">
        <path class="intro-rip1" d="M120 356 Q260 349 400 357 T680 355" stroke-opacity="0.20"/>
        <path class="intro-rip2" d="M420 395 Q560 388 700 396 T960 394" stroke-opacity="0.17"/>
        <path class="intro-rip3" d="M760 340 Q850 335 940 341 T1120 339" stroke-opacity="0.16"/>
        <path class="intro-rip1" d="M180 415 Q330 408 480 416 T760 414" stroke-opacity="0.13"/>
      </g>
      {w_pier}
      <g class="js-intro-boat" transform="translate(230, 0)">
        <g fill="none" stroke="#FFFFFF" stroke-linecap="round" stroke-opacity="0.45" stroke-width="2">
          <path d="M702 348 Q742 351 786 347"/>
          <path d="M714 357 Q757 360 800 355"/>
        </g>
        {w_boat_inner}
      </g>
    </g>
  </svg>
  <button class="intro-skip" id="introSkip" type="button" aria-label="인트로 스킵하고 홈으로">스킵</button>
</div>
<script src="assets/intro.js?v={V}"></script>
<!-- INTRO:OVERLAY:END -->

'''

    # ── index.html 주입(멱등) ────────────────────────────────
    # 기존 블록 제거
    html = re.sub(r'<!-- INTRO:HEAD.*?-->\s*<script>.*?</script>\s*<link rel="stylesheet" href="assets/intro\.css[^>]*>\s*',
                  '', html, flags=re.S)
    html = re.sub(r'<!-- INTRO:OVERLAY:START.*?<!-- INTRO:OVERLAY:END -->\s*', '', html, flags=re.S)

    anchor_head = '<link rel="stylesheet" href="assets/walk-reactions.css?v=20261218-2">\n'
    assert anchor_head in html, 'head anchor not found'
    html = html.replace(anchor_head, anchor_head + head_block, 1)

    anchor_body = '<body>\n\n'
    assert anchor_body in html, 'body anchor not found'
    html = html.replace(anchor_body, '<body>\n\n' + overlay, 1)

    INDEX.write_text(html, encoding='utf-8')
    print('index.html written:', len(html), 'bytes; overlay', len(overlay), 'bytes')


if __name__ == '__main__':
    sys.exit(main())
