#!/usr/bin/env python3
"""4호 다른 동네 나들이(경북 포항) — 사진 4장 정리.

- attachments/2026-12-17/ 원본 1536×2048 → 폭 1080 JPEG(q86)로 줄여 assets/posts/pohang-fireworks-4/ 에 넣는다.
- 야간 관중 사진은 뒷모습·실루엣이 대부분이라 그대로 쓴다.
  다만 아래 두 곳은 얼굴(마스크 낀 옆모습 / 귀·볼)이 읽히므로 그 자리만 깃털 블러로 지운다.
    · heart-emerald(2번째 사진): 마스크 쓴 사람의 옆얼굴 — 원본 좌표 (590,1845)-(655,1920)
    · crowd-ending(4번째 사진): 모피 후드 쓴 사람의 귀·볼 — 원본 좌표 (315,1660)-(352,1720)
  블러는 원본에서 아주 좁게 넣고, 보이는 크기(폭 1080)에서는 티가 나지 않게 한다.

사용: python3 tools/build-pohang-4.py
"""
import os
from PIL import Image, ImageFilter, ImageDraw, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '..', '..', 'attachments', '2026-12-17')
OUT = os.path.join(ROOT, 'assets', 'posts', 'pohang-fireworks-4')

JOBS = [
    ('1000026764-642a6e850fb741b68127073c44ef9ad3.jpg', 'bridge-crowd.jpg', []),
    ('1000026778-fcb38a38612746b49e69c373597ad08f.jpg', 'heart-emerald.jpg',
     [((588, 1843), (657, 1922), 7, 14)]),
    ('1000026782-1f2f5d31ca8b46b0a6ca89b7829ef4e9.jpg', 'finale-gold.jpg', []),
    ('1000026762-496680343f8648de87cf762422143bdc.jpg', 'crowd-ending.jpg',
     [((313, 1658), (354, 1722), 6, 10)]),
]

WIDTH = 1080


def soft_blur(im, box, radius, feather):
    """box 안쪽만 깃털 경계로 부드럽게 블러 — 경계가 드러나지 않게."""
    x0, y0, x1, y1 = box
    region = im.crop(box)
    blurred = region.filter(ImageFilter.GaussianBlur(radius))
    mask = Image.new('L', region.size, 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((feather, feather, region.width - feather, region.height - feather), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(feather * 0.6))
    im.paste(blurred, box, mask)


def main():
    os.makedirs(OUT, exist_ok=True)
    for src, dst, blurs in JOBS:
        im = Image.open(os.path.join(SRC, src))
        im = ImageOps.exif_transpose(im).convert('RGB')
        for (a, b, radius, feather) in blurs:
            soft_blur(im, (a[0], a[1], b[0], b[1]), radius, feather)
        h = round(im.height * WIDTH / im.width)
        im = im.resize((WIDTH, h), Image.LANCZOS)
        path = os.path.join(OUT, dst)
        im.save(path, 'JPEG', quality=86, optimize=True, progressive=True)
        print('%-18s %s  %dx%d  %.0f KB' % (dst, src[:12], im.width, im.height,
                                            os.path.getsize(path) / 1024))


if __name__ == '__main__':
    main()
