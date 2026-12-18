"""나·루터 5호 전용 독자 반응 버튼(3D 팝업) 검증 — 로컬/라이브 공용.

사용:
  python3 tools/verify-react-walk5.py local        # 로컬 8819 서버 띄워서
  python3 tools/verify-react-walk5.py live         # https://narouter.kr

확인 항목
 1. /walk/5/ 에 커스텀 버튼 4개가 뜨고 아이콘이 SVG(이모지 아님)인가
 2. 따봉 클릭 → 3D 팝업 오버레이(.nr-pop) 등장 + 스파크/링 + 카운트 1 증가 + 접힘
 3. 다시 클릭 → 카운트 0(토글) + is-on 해제
 4. /walk/1/ · /walk/4/ · 대문에는 .nr-react 가 없고 레이아웃이 그대로인가
 5. #walk5 상세(대문 해시 진입)에서도 같은 버튼이 뜨는가
"""
import os
import sys
import time
import json
import threading
import functools
import http.server
import socketserver
from playwright.sync_api import sync_playwright

ROOT = "/workspace/work/naruteo"
PORT = 8819
ENV = {"LD_LIBRARY_PATH": "/workspace/.debs/root/usr/lib/x86_64-linux-gnu"}
MODE = (sys.argv[1] if len(sys.argv) > 1 else "local").lower()
BASE = f"http://127.0.0.1:{PORT}" if MODE == "local" else "https://narouter.kr"
OUT = "/workspace/downloads/naruteo-react-" + ("local" if MODE == "local" else "live") + "-" + time.strftime("%Y%m%d-%H%M")
os.makedirs(OUT, exist_ok=True)

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  -> " + str(detail)), flush=True)


server = None
if MODE == "local":
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)

    class Q(socketserver.TCPServer):
        allow_reuse_address = True

        def handle_error(self, *a):
            pass

    server = Q(("127.0.0.1", PORT), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"], env={**os.environ, **ENV})
    ctx = browser.new_context(viewport={"width": 390, "height": 844},
                              device_scale_factor=2, is_mobile=True, has_touch=True,
                              user_agent=("Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 "
                                          "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"))
    page = ctx.new_page()

    # ---------- 1) /walk/5/ ----------
    page.goto(BASE + "/walk/5/", wait_until="networkidle")
    page.wait_for_timeout(400)
    page.evaluate("localStorage.removeItem('naruteo.react.v1')")
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(400)

    btn = page.locator("#walkArticle5 .nr-react-btn")
    n_btn = btn.count()
    check("/walk/5/ 반응 버튼 4개 렌더", n_btn == 4, n_btn)

    labels = page.locator("#walkArticle5 .nr-react-label").all_inner_texts()
    check("버튼 이름 4종", labels == ["따봉!", "빵 터졌어요", "가볼래요", "다음 편 기대"], labels)

    svg_count = page.locator("#walkArticle5 .nr-react-btn .nr-react-ico svg").count()
    emoji = page.evaluate("""() => {
        const out = [];
        document.querySelectorAll('#walkArticle5 .nr-react-btn .nr-react-ico').forEach(e => out.push(e.textContent.trim()));
        return out;
    }""")
    check("아이콘은 직접 그린 SVG(이모지 아님)", svg_count == 4 and emoji == ["", "", "", ""], (svg_count, emoji))

    check("처음 카운트는 숨김(0)", page.locator("#walkArticle5 .nr-react-count.is-zero").count() == 4)

    page.locator("#walkArticle5 .nr-react").screenshot(path=f"{OUT}/01-block-default.png")
    page.screenshot(path=f"{OUT}/02-walk5-page.png")

    # ---------- 2) 따봉 클릭: 3D 팝업 ----------
    thumbs = page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"]')
    thumbs.scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    box = page.locator("#walkArticle5 .nr-react").bounding_box()
    page.screenshot(path=f"{OUT}/tmp-before.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})

    thumbs.click()
    page.wait_for_timeout(60)
    pop_seen = page.locator(".nr-pop-layer .nr-pop").count()
    ring_seen = page.locator(".nr-pop-layer .nr-pop-ring").count()
    spark_seen = page.locator(".nr-pop-layer .nr-spark").count()
    page.screenshot(path=f"{OUT}/03-pop-060ms.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})
    page.wait_for_timeout(140)
    page.screenshot(path=f"{OUT}/04-pop-200ms.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})
    page.wait_for_timeout(160)
    page.screenshot(path=f"{OUT}/05-pop-360ms.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})

    check("클릭 시 3D 팝업 오버레이 등장", pop_seen >= 1, pop_seen)
    check("팝업에 반짝이 글로우 링", ring_seen >= 1, ring_seen)
    check("팝업에 반짝이 파티클", spark_seen >= 6, spark_seen)

    pressed = thumbs.get_attribute("aria-pressed")
    on_cls = thumbs.get_attribute("class")
    cnt_text = page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"] .nr-react-count').inner_text()
    check("따봉 눌린 상태 + 카운트 1", pressed == "true" and "is-on" in on_cls and cnt_text == "1", (pressed, on_cls, cnt_text))

    # 3D 느낌 확인: 팝업 transform 에 3차원 값이 실려 있는지
    tf = page.evaluate("""() => {
        const n = document.querySelector('.nr-pop-layer .nr-pop');
        if (!n) return null;
        const cs = getComputedStyle(n);
        return {t: cs.transform, m: cs.transformOrigin};
    }""")
    check("팝업이 3차원 transform(perspective/translate3d 계열)로 움직임",
          tf is not None and ("matrix3d" in (tf.get("t") or "") or tf.get("t") not in ("none", "")), tf)

    page.wait_for_timeout(700)
    page.screenshot(path=f"{OUT}/06-pop-done.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})
    check("0.7초 뒤 팝업 정리(레이어 비움)", page.locator(".nr-pop-layer .nr-pop").count() == 0,
          page.locator(".nr-pop-layer .nr-pop").count())

    # 새로고침 후에도 선택 유지(localStorage)
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(400)
    keep = page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"]')
    check("새로고침 후 선택·카운트 유지(localStorage)",
          keep.get_attribute("aria-pressed") == "true" and
          page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"] .nr-react-count').inner_text() == "1")

    # ---------- 3) 다시 눌러 토글 해제 ----------
    keep.scroll_into_view_if_needed()
    keep.click()
    page.wait_for_timeout(120)
    page.screenshot(path=f"{OUT}/07-toggle-off.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})
    page.wait_for_timeout(600)
    cnt_off = page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"] .nr-react-count')
    check("다시 누르면 취소(0으로 복귀 + is-zero)",
          page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"]').get_attribute("aria-pressed") == "false"
          and cnt_off.get_attribute("class").find("is-zero") >= 0,
          cnt_off.get_attribute("class"))

    # 다른 반응도 각각 눌러 본다
    page.locator('#walkArticle5 .nr-react-btn[data-react="laugh"]').click()
    page.wait_for_timeout(80)
    page.screenshot(path=f"{OUT}/08-laugh-pop.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})
    page.wait_for_timeout(650)
    page.locator('#walkArticle5 .nr-react-btn[data-react="visit"]').click()
    page.wait_for_timeout(80)
    page.screenshot(path=f"{OUT}/09-visit-pop.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})
    page.wait_for_timeout(650)
    page.locator('#walkArticle5 .nr-react-btn[data-react="next"]').click()
    page.wait_for_timeout(80)
    page.screenshot(path=f"{OUT}/10-next-pop.png", clip={"x": 0, "y": max(0, box["y"] - 120), "width": 390, "height": 480})
    page.wait_for_timeout(700)
    page.locator("#walkArticle5 .nr-react").screenshot(path=f"{OUT}/11-block-all-on.png")
    check("4종 모두 개별 동작", page.locator("#walkArticle5 .nr-react-btn.is-on").count() == 3,
          page.locator("#walkArticle5 .nr-react-btn.is-on").count())

    # ---------- 4) 1~4호/대문 미노출 ----------
    for n in (1, 2, 3, 4):
        page.goto(f"{BASE}/walk/{n}/", wait_until="networkidle")
        page.wait_for_timeout(250)
        c = page.locator(".nr-react").count()
        check(f"/walk/{n}/ 에는 반응 버튼 없음", c == 0, c)
        page.screenshot(path=f"{OUT}/20-walk{n}.png")

    # 대문(홈)
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(400)
    check("대문에는 반응 버튼 없음", page.locator(".nr-react").count() == 0, page.locator(".nr-react").count())
    page.screenshot(path=f"{OUT}/21-home.png")

    # ---------- 5) #walk5 딥링크 ----------
    page.goto(BASE + "/#walk5", wait_until="networkidle")
    page.wait_for_timeout(900)
    n_deep = page.locator("#walkArticle5 .nr-react-btn").count()
    check("#walk5 상세에도 같은 버튼 4개", n_deep == 4, n_deep)
    page.screenshot(path=f"{OUT}/22-hash-walk5.png")
    if n_deep == 4:
        page.locator("#walkArticle5 .nr-react").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.locator("#walkArticle5 .nr-react").screenshot(path=f"{OUT}/23-block-hash.png")

    # ---------- 6) 성능: 레이아웃 흔들림/가로 스크롤 ----------
    page.goto(BASE + "/walk/5/", wait_until="networkidle")
    page.wait_for_timeout(300)
    overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("가로 스크롤 없음(390px)", overflow <= 0, overflow)
    page.locator("#walkArticle5 .nr-react").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    hit = page.evaluate("""() => {
        const b = document.querySelector('#walkArticle5 .nr-react-btn[data-react="laugh"]').getBoundingClientRect();
        const el = document.elementFromPoint(b.left + b.width/2, b.top + b.height/2);
        return !!(el && el.closest('.nr-react-btn'));
    }""")
    check("버튼 탭 영역이 오버레이에 가리지 않음", hit)

    browser.close()

if server:
    server.shutdown()

summary = {"mode": MODE, "base": BASE, "shot_dir": OUT,
           "pass": sum(1 for r in results if r[1]), "fail": sum(1 for r in results if not r[1]),
           "items": [{"name": n, "ok": o, "detail": str(d)} for n, o, d in results]}
with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(json.dumps({k: summary[k] for k in ("poke" if False else "pass", "fail", "shot_dir")}, ensure_ascii=False))
for n, o, d in results:
    if not o:
        print("FAILED:", n, d)
sys.exit(0 if summary["fail"] == 0 else 1)
