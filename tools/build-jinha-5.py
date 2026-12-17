#!/usr/bin/env python3
"""나·루터 5호(진하 가출기) — 본문 사진 9장 + 대문 썸네일(자동텐트) 정리.

- attachments/2026-12-17/ 원본에서 세로 사진은 폭 900(3:4), 가로 사진은 폭 1200 으로 줄여
  assets/posts/jinha-walk-5/ 에 JPEG(q80, progressive) 로 넣는다.
- 썸네일은 사용자가 고른 자동텐트 사진(1000027263) — 대문 카드와
  '다른 이야기 이어 보기' 카드에 같이 쓴다.
- 개인정보 점검: 얼굴·번호판 없음. 자동텐트 야간 사진에는 먼 곳에
  지나가는 사람 뒷모습이 아주 작게 찍혀 있으나 식별 불가 수준(그대로 사용).
  《사피엔스》 사진 하단의 도서관 바코드 스티커는 책 라벨일 뿐 개인정보 아님.

사용: python3 tools/build-jinha-5.py
"""
import os
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '..', '..', 'attachments', '2026-12-17')
OUT = os.path.join(ROOT, 'assets', 'posts', 'jinha-walk-5')

# (원본, 저장명, 폭) — 본문 [사진1]~[사진9] 순서 그대로
JOBS = [
    ('1000019492-f6e358d3454149198330d8c7211fc72c.jpg', '1-sand-backsu.jpg', 900),       # 모래 '난 백수 ㅜ'
    ('1000019513-2af222a2f7e04dcbab6188ceff842b1e.jpg', '2-seaside-deck.jpg', 1200),      # 바닷가 1열 데크
    ('1000019479-45690fd582914bec883f7d58b3c67cde.jpg', '3-sapiens.jpg', 900),            # 바다 앞 《사피엔스》
    ('1000019483-21a63ef299c04f21b97034652f363541.jpg', '4-convenience-yasik.jpg', 900),  # 편의점 야식
    ('1000019539-318b96893d7b4c79bd23b4b43f5d69a2.jpg', '5-toilet-deck.jpg', 900),        # 화장실 옆 나무 데크
    ('1000019497-618e8cf90cf3485296e65857b15701a9.jpg', '6-suspension-bridge.jpg', 900),  # 진하 출렁다리
    ('1000019506-600d14e73ca4459391c5ddd0908539ea.jpg', '7-daebawi-lawn.jpg', 900),       # 대바위공원 잔디·벤치
    ('1000019504-3d8106f72d2547fa9d634c71f16591ee.jpg', '8-stone-steps.jpg', 900),        # 해안 돌계단 & 맨발
    ('1000019509-843b6af739984ba99fe6821fac75eb1a.jpg', '9-east-sea-rocks.jpg', 900),      # 맑은 동해 바다와 바위
    ('1000027263-e4cda17f895b4e7d832235963df3be6b.jpg', 'thumb-auto-tent.jpg', 900),      # 대문·이어보기 썸네일
]

QUALITY = 80


def main():
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for src, dst, width in JOBS:
        im = Image.open(os.path.join(SRC, src))
        im = ImageOps.exif_transpose(im).convert('RGB')
        h = round(im.height * width / im.width)
        im = im.resize((width, h), Image.LANCZOS)
        path = os.path.join(OUT, dst)
        im.save(path, 'JPEG', quality=QUALITY, optimize=True, progressive=True)
        kb = os.path.getsize(path) / 1024
        total += kb
        print('%-26s %s  %dx%d  %.0f KB' % (dst, src[:12], im.width, im.height, kb))
    print('합계 %.0f KB' % total)


if __name__ == '__main__':
    main()
