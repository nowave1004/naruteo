#!/usr/bin/env python3
"""나·루터 2호(서창 토끼) 사진 — 상가 전화번호·간판·인물 블러 처리

1) 상가가 있는 위쪽 띠 전체에 위→아래로 풀리는(페더) 아웃포커스 블러
   — 유리창 전화번호(010.7605-0551)·YouTube 표기·상호 간판이 한 번에 읽히지 않게.
2) 그 아래로 내려오는 인물 등은 부분 페더 블러로 따로 처리.
결과는 사진의 심도(배경 아웃포커스)처럼 자연스럽게 이어지도록 한다.
"""
from PIL import Image, ImageDraw, ImageFilter
import os

SRC1 = 'attachments/2026-12-17/1000026706-8836d22d943f4e989bfe82e431d81429.jpg'
SRC2 = 'attachments/2026-12-17/1000026705-88176a77f7374fc5bd55c5f2ae84dcc2.jpg'
OUT_DIR = 'work/naruteo/assets/posts/seochang-rabbit-2'


def strong_blur(crop, block=10, radius=5):
    w, h = crop.size
    small = crop.resize((max(2, w // block), max(2, h // block)), Image.BOX)
    back = small.resize((w, h), Image.BICUBIC)
    return back.filter(ImageFilter.GaussianBlur(radius))


def feather_blur(img, box, block=10, radius=5, feather=22):
    W, H = img.size
    x0, y0, x1, y1 = [int(v) for v in box]
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(W, x1); y1 = min(H, y1)
    crop = img.crop((x0, y0, x1, y1))
    softened = strong_blur(crop, block, radius)
    w, h = crop.size
    mask = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(mask)
    left = 0 if x0 <= 0 else feather
    top = 0 if y0 <= 0 else feather
    right = w if x1 >= W else w - feather
    bottom = h if y1 >= H else h - feather
    d.rounded_rectangle([left, top, right, bottom], radius=max(6, feather // 2), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(2, feather / 2)))
    img.paste(softened, (x0, y0), mask)


def band_blur(img, y_full, y_zero, block=10, radius=5):
    """위쪽 띠: y_full까지 100%, y_zero까지 부드럽게 0%로 풀리는 블러."""
    W, H = img.size
    softened = strong_blur(img, block, radius)
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    for y in range(0, min(H, int(y_zero)) + 1):
        if y <= y_full:
            a = 255
        else:
            t = (y - y_full) / float(max(1, y_zero - y_full))
            a = int(255 * (1 - t) ** 1.5)
        d.line([(0, y), (W, y)], fill=a)
    mask = mask.filter(ImageFilter.GaussianBlur(6))
    img.paste(softened, (0, 0), mask)


def process(src, out, band, patches, max_w=900, block=7, radius=6):
    im = Image.open(src).convert('RGB')
    band_blur(im, band[0], band[1], block, radius)
    for box, block, radius, feather in patches:
        feather_blur(im, box, block, radius, feather)
    w, h = im.size
    if w > max_w:
        im = im.resize((max_w, round(h * max_w / w)), Image.LANCZOS)
    os.makedirs(OUT_DIR, exist_ok=True)
    im.save(out, quality=90, optimize=True, progressive=True)
    print(out, im.size)


# 사진 1 — 원경: 상가 띠(y≈215까지) + 아래로 내려오는 좌측 인물
process(
    SRC1, f'{OUT_DIR}/rabbit-far.jpg',
    band=(205, 335),
    patches=[
        ((0, 0, 112, 322), 5, 6, 30),      # 좌측 가장자리 인물(상체·다리) — 띠 아래까지
        ((805, 50, 1010, 126), 4, 5, 16),  # 유리창 전화번호 010.7605-0551
        ((486, 42, 668, 118), 4, 5, 14),   # YouTube 표기
        ((1262, 58, 1356, 226), 4, 5, 16), # 기둥 세로 메뉴판
        ((1450, 46, 1536, 212), 4, 5, 16), # 우측 세로 간판
    ],
)

# 사진 2 — 중경: 상가 띠(y≈250까지) + 가게 안 인물·우측 인물
process(
    SRC2, f'{OUT_DIR}/rabbit-mid.jpg',
    band=(240, 380),
    patches=[
        ((0, 0, 112, 302), 4, 5, 26),      # 좌측 '양품 옷수선' 세로 간판 — 띠 아래까지
        ((410, 12, 562, 126), 4, 5, 16),   # '복대깨화점 경력 20년' 입간판
        ((404, 112, 572, 258), 4, 5, 16),  # OPEN/CLOSE 안내판 + DPKO 네온
        ((710, 228, 872, 292), 4, 5, 14),  # YouTube 표기
        ((1030, 220, 1224, 288), 4, 5, 16),  # 유리창 전화번호 010.7605-0551
        ((1195, 222, 1312, 296), 4, 5, 14),  # 옆 간판 '화분…'
        ((150, 90, 310, 500), 5, 6, 30),   # 옷수선 가게 안쪽 인물(머리·상체·다리)
        ((1400, 140, 1536, 470), 5, 6, 26),  # 우측 차양 상호 + 기둥 간판 + 검은 옷 인물
    ],
)
print('done')
