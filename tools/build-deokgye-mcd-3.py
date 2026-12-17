#!/usr/bin/env python3
"""3호 동네 쉼표 · 양산 덕계 맥날 2층 — 게시용 사진 정리

원본(attachments/2026-12-17/) → assets/posts/deokgye-mcd-3/
 · 사진 5장 1080×1440(4:5) JPEG q84
 · 창밖 맞은편 간판 전화번호·차량 번호판은 가우시안 블러(깃털 마스크)로 가림
"""
import os
from PIL import Image, ImageDraw, ImageFilter

SRC = 'attachments/2026-12-17'
OUT = 'work/naruteo/assets/posts/deokgye-mcd-3'
os.makedirs(OUT, exist_ok=True)

TARGET = (1080, 1440)


def feather_blur(img, box, feather=10, strength=26, ellipse=False):
    """box 영역을 strength 반경의 가우시안으로 지우고, 가장자리는 깃털처럼 녹인다."""
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(img.width, x1), min(img.height, y1)
    if x1 <= x0 or y1 <= y0:
        return img
    region = img.crop((x0 - feather, y0 - feather, x1 + feather, y1 + feather))
    blurred = region.filter(ImageFilter.GaussianBlur(radius=strength))
    mask = Image.new('L', region.size, 0)
    d = ImageDraw.Draw(mask)
    inner = (feather, feather, region.width - feather, region.height - feather)
    if ellipse:
        d.ellipse(inner, fill=255)
    else:
        d.rectangle(inner, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=feather))
    img.paste(blurred, (x0 - feather, y0 - feather), mask)
    return img


def save(img, name, q=84):
    im = img.convert('RGB')
    w, h = im.size
    ratio = TARGET[0] / TARGET[1]
    if w / h > ratio:                      # 너무 넓으면 좌우 크롭
        nw = int(h * ratio)
        off = (w - nw) // 2
        im = im.crop((off, 0, off + nw, h))
    else:                                  # 너무 길면 위아래 크롭
        nh = int(w / ratio)
        off = (h - nh) // 2
        im = im.crop((0, off, w, off + nh))
    im = im.resize(TARGET, Image.LANCZOS)
    im.save(os.path.join(OUT, name), 'JPEG', quality=q, optimize=True, progressive=True)
    print(name, im.size, round(os.path.getsize(os.path.join(OUT, name)) / 1024), 'KB')


# 1) 빈 2층
save(Image.open(f'{SRC}/1000026013-29f6cfc07d2f41a1b3e96b326d0497eb.jpg'), 'floor-empty.jpg')

# 2) 창가 자리 풀샷 — 맞은편 '보일러·온수' 간판 전화번호(384-1166)
p2 = Image.open(f'{SRC}/1000025992-266c41c6cb1149e2bf4fc56d95c57685.jpg').convert('RGB')
feather_blur(p2, (598, 288, 692, 318), feather=7, strength=22)
save(p2, 'window-seat.jpg')

# 3) 버거 클로즈업
save(Image.open(f'{SRC}/1000026009-3460a508d5f449d683a0e8a10b823402.jpg'), 'burger-close.jpg')

# 4) 감튀 × 딸기쉐이크 찍먹
save(Image.open(f'{SRC}/1000025997-dfa887009de342ed86406ebddc4119d2.jpg'), 'dip-fries.jpg')

# 5) 창밖 보며 여유 — 차량 번호판 + 상가 배너 전화번호
p5 = Image.open(f'{SRC}/1000026014-eb70ddf8a8f54d718a6430e72195c2c9.jpg').convert('RGB')
PLATE = [
    (1148, 726, 1184, 750),    # 회색 승용차 뒷번호판
    (1214, 742, 1248, 762),    # 짙은 지프 번호판
    (1282, 752, 1322, 772),    # 흰색 밴 번호판
    (1372, 766, 1400, 784),    # 오토바이 번호판
]

# 사진 5: 번호판·간판 번호가 흐려져 있는 창밖 전체를 사진기의 심도처럼 부드럽게
# 물려 버린다(중심에서 멀어질수록 세지는 그라데이션 — 경계선이 보이지 않는다).
def gradient_blur(img, center, inner, outer, strength):
    """중심 반경 inner까지는 그대로, outer부터 strength만큼 흐려지는 타원 그라데이션."""
    cx, cy = center
    w, h = img.size
    soft = img.filter(ImageFilter.GaussianBlur(radius=strength))
    mask = Image.new('L', (w, h), 0)
    px = mask.load()
    for y in range(h):
        ny = (y - cy) / h
        for x in range(0, w, 1):
            nx = (x - cx) / w
            d = (nx * nx + ny * ny) ** 0.5
            t = (d - inner) / (outer - inner)
            px[x, y] = 0 if t <= 0 else (255 if t >= 1 else int(255 * t))
    return Image.composite(soft, img, mask)

p5 = gradient_blur(p5, (330, 1760), 0.46, 0.92, 3.4)
for box in PLATE:
    feather_blur(p5, box, feather=4, strength=9)
save(p5, 'window-calm.jpg')
