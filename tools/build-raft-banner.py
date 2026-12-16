#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""assets/board-banner.svg → index.html 인라인 공통 미니 배너(뗏목 그룹 분리) + 탭별 자리(banner-slot) 삽입.

배경(산·강·부두)은 3개 탭에서 같은 1개 요소로 고정하고,
뗏목+사공 그룹만 class="raft-group"으로 떼어 translateX로 움직인다.
"""
import re
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent
svg_src = (root / 'assets' / 'board-banner.svg').read_text(encoding='utf-8')
html_path = root / 'index.html'
html = html_path.read_text(encoding='utf-8')

# 1) SVG 내부만 뽑아 인라인 SVG 만들기
inner = svg_src.split('>', 1)[1].rsplit('</svg>', 1)[0]
inner = inner.strip('\n')
# 뗏목+사공 그룹(투명도 0.46 그대로)에 클래스 부여
assert inner.count('<g opacity="0.46">') == 1, '뗏목 그룹을 찾지 못했습니다'
inner = inner.replace('<g opacity="0.46">', '<g class="raft-group" opacity="0.46">')

# 들여쓰기 정리: 원본 2칸 단계 → 6칸부터 2칸씩
lines = []
for ln in inner.split('\n'):
    if not ln.strip():
        lines.append('')
        continue
    depth = (len(ln) - len(ln.lstrip(' '))) // 2
    lines.append(' ' * (6 + depth * 2) + ln.strip())
inner_indented = '\n'.join(lines)

banner = (
    '  <!-- 탭 공통 상단 미니 배너 — 배경(산·강·부두)은 고정, 뗏목+사공만 부두 쪽으로 점진 이동 -->\n'
    '  <div class="raft-banner" id="raftBanner" role="img" aria-hidden="true"\n'
    '       aria-label="통나무 뗏목을 탄 삿갓 쓴 사공과 강가의 슬림한 부두 — 탭을 옮기면 뗏목이 부두 쪽으로 다가갑니다">\n'
    '    <div class="raft-banner-inner">\n'
    '    <svg class="raft-banner-svg" viewBox="0 0 1200 430" preserveAspectRatio="xMidYMid meet"\n'
    '         xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">\n'
    + inner_indented + '\n'
    '    </svg>\n'
    '    </div>\n'
    '  </div>\n\n'
)

# 2) 공통 배너를 트랙(.views) 앞에 넣는다 (이미 있으면 교체)
if '<!-- 탭 공통 상단 미니 배너' in html:
    html = re.sub(r'  <!-- 탭 공통 상단 미니 배너.*?\n  </div>\n\n', banner, html, flags=re.S)
else:
    html = html.replace(' <div class="views" id="views">', banner + ' <div class="views" id="views">', 1)

# 3) 동네이야기: 기존 board-banner → 자리(banner-slot)
html = html.replace(
    '    <div class="board-banner" role="img" aria-label="통나무 뗏목을 탄 삿갓 쓴 사공과 강가의 슬림한 부두"></div>',
    '    <div class="banner-slot" aria-hidden="true"></div>'
)

# 4) 맛집지도 · 준비가이드: 같은 자리 삽입 (중복 삽입 방지)
slot = '    <div class="banner-slot" aria-hidden="true"></div>\n'
if html.count('class="banner-slot"') < 2:
    html = html.replace('    <div class="chips" id="foodChips"', slot + '    <div class="chips" id="foodChips"', 1)
if html.count('class="banner-slot"') < 3:
    html = html.replace('    <div class="guide-intro">', slot + '    <div class="guide-intro">', 1)

html_path.write_text(html, encoding='utf-8')
print('banner-slot 개수:', html.count('class="banner-slot"'))
print('raft-group 개수:', html.count('class="raft-group"'))
