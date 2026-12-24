#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""대문 추천 피드 v3 프레임 바탕(수평선) 파생 SVG 생성 — 2026-12-24.

원본(assets/hero.svg · assets/board-banner.svg)은 손대지 않고 그대로 두고,
대문 6호(핫이슈)·7호(히트) 카드 배경용 파생본 2개만 만든다.

  assets/hero.svg         → assets/card-horizon-boat.svg  (사공·나룻배 그룹 translate(-210 0))
  assets/board-banner.svg → assets/card-horizon-raft.svg  (사공·뗏목 그룹 translate(-220 0))

바뀌는 것은 딱 세 가지뿐이다.
  ① 사공·배(뗏목) 그룹: opacity 0.46 → 0.58 + 좌측 이동(-210 / -220)
  ② 부두 그룹: translate(+20 0)
  ③ 그 외 모든 path·색·viewBox·defs 는 원본과 글자 하나까지 동일
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

BOAT_GROUP = '<g opacity="0.46">'
PIER_GROUP = '  <g>\n    <g fill="#3A455D">'


def derive(src: str, dx: int) -> str:
    assert src.count(BOAT_GROUP) == 1, '사공·배(뗏목) 그룹을 찾지 못했습니다'
    out = src.replace(BOAT_GROUP, f'<g opacity="0.58" transform="translate({dx} 0)">')
    assert out.count(PIER_GROUP) == 1, '부두 그룹을 찾지 못했습니다'
    out = out.replace(PIER_GROUP, '  <g transform="translate(20 0)">\n    <g fill="#3A455D">')
    return out


def main() -> None:
    pairs = [
        ('hero.svg', 'card-horizon-boat.svg', -210),
        ('board-banner.svg', 'card-horizon-raft.svg', -220),
    ]
    for src_name, dst_name, dx in pairs:
        src = (ASSETS / src_name).read_text(encoding='utf-8')
        dst = derive(src, dx)
        (ASSETS / dst_name).write_text(dst, encoding='utf-8')
        print(f'{src_name} → {dst_name} (dx={dx}, {len(dst)}자)')


if __name__ == '__main__':
    main()
