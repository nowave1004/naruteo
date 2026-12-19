#!/usr/bin/env python3
"""나·루터 홈 OG 이미지(assets/og-home.jpg, 1200×630) 생성.
 · 사이트 톤(딥 네이비 #1F2A44 + 웜 스톤 #F7F5F0 + 테라 코랄 #D94E41)과
   assets/hero.svg(사공·나룻배·부두)를 그대로 써서 홈 대문 포스터와 같은 결로 만든다.
 · Pretendard 로컬 폰트를 base64 로 심어 Playwright 로 1200×630 렌더 → PNG → JPEG(q90).
"""
import base64
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
OUT = os.path.join(ROOT, 'assets', 'og-home.jpg')

FONTS = {
    500: '/workspace/work/fonts/Pretendard-Medium.otf',
    700: '/workspace/work/fonts/Pretendard-Bold.otf',
    800: '/workspace/work/fonts/Pretendard-ExtraBold.otf',
}


def b64(path, mime):
    with open(path, 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode('ascii')


fonts_css = '\n'.join(
    f"@font-face{{font-family:'Pretendard';src:url('{b64(p, 'font/otf')}');font-weight:w;font-style:normal}}"
    for w, p in FONTS.items()
)
hero = b64(os.path.join(ROOT, 'assets', 'hero.svg'), 'image/svg+xml')

HTML = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<style>
{fonts_css}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{font-family:'Pretendard',sans-serif;position:relative;
  background:linear-gradient(#F7F5F0 0,#F7F5F0 120px,#FDFAF2 200px);}}
.art{{position:absolute;left:0;bottom:0;width:1200px;height:430px;display:block}}
.copy{{position:absolute;left:86px;top:58px;right:86px}}
.lockup{{display:flex;align-items:baseline;gap:20px}}
.wordmark{{font-size:96px;font-weight:800;letter-spacing:-3.5px;color:#1F2A44;line-height:1}}
.dot{{color:#D94E41}}
.latin{{font-size:25px;font-weight:800;letter-spacing:6.5px;color:#D94E41}}
.title{{margin-top:24px;font-size:58px;font-weight:800;letter-spacing:-2.2px;color:#1F2A44;line-height:1.18}}
.sub{{margin-top:16px;font-size:25px;font-weight:500;color:#46516A;line-height:1.56;letter-spacing:-0.2px}}
.url{{position:absolute;right:86px;bottom:42px;font-size:25px;font-weight:700;letter-spacing:.6px;color:#1F2A44;opacity:.72}}
</style></head>
<body>
<img class="art" src="{hero}" alt="">
<div class="copy">
  <div class="lockup"><span class="wordmark">나<span class="dot">·</span>루터</span><span class="latin">NA+ROUTER</span></div>
  <div class="title">내 길과 사람을 잇는 고요한 공간</div>
  <div class="sub">나(NA)와 길·안내자(ROUTER)가 만나,<br>동네의 작은 이야기와 사람을 잇는 쉼표까지, 함께 건너갑니다.</div>
</div>
<div class="url">narouter.kr</div>
</body></html>"""

ENV = {'LD_LIBRARY_PATH': '/workspace/.debs/root/usr/lib/x86_64-linux-gnu'}

with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'], env={**os.environ, **ENV})
    page = browser.new_page(viewport={'width': 1200, 'height': 630}, device_scale_factor=1)
    page.set_content(HTML, wait_until='load')
    page.evaluate('document.fonts.ready')
    png = page.screenshot(type='png')
    browser.close()

im = Image.open(io.BytesIO(png)).convert('RGB')
assert im.size == (1200, 630), im.size
im.save(OUT, 'JPEG', quality=90, optimize=True, progressive=True, subsampling=1)
print('saved', OUT, os.path.getsize(OUT), 'bytes', im.size)
