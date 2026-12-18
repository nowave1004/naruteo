"""나·루터 5호 상단 반응 요약 배지 검증 — 로컬/라이브 공용 (390px · 360px).

사용:
  python3 tools/verify-summary-walk5.py local
  python3 tools/verify-summary-walk5.py live

확인 항목
 1. 초기(0개): 상단 공유 줄에 요약 배지가 없고(hidden) 줄이 한 줄로 깔끔한가
 2. 하단에서 따봉 + 빵 터졌어요 클릭 → 새로고침 없이 상단에 칩 2개(각 1)가 즉시 나타나는가
 3. 새로고침 후에도 상단 요약이 유지되는가(localStorage)
 4. 배지를 탭하면 하단 반응 영역으로 스크롤되는가 (공유 버튼 클릭과 겹치지 않는가)
 5. 모두 취소하면 다시 숨는가
 6. /walk/1~4/ · 대문에는 배지도 반응 버튼도 없는가
 7. 390px · 360px 가로 넘침 0 / 칩 4개가 다 켜져도 안 깨지는가
 8. 상단 영역 스크린샷 저장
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
PORT = 8821
ENV = {"LD_LIBRARY_PATH": "/workspace/.debs/root/usr/lib/x86_64-linux-gnu"}
MODE = (sys.argv[1] if len(sys.argv) > 1 else "local").lower()
BASE = f"http://127.0.0.1:{PORT}" if MODE == "local" else "https://narouter.kr"
OUT = "/workspace/downloads/naruteo-summary-" + MODE + "-" + time.strftime("%Y%m%d-%H%M")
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

UA = ("Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"], env={**os.environ, **ENV})

    def ctx_for(w):
        return browser.new_context(viewport={"width": w, "height": 844}, device_scale_factor=2,
                                   is_mobile=True, has_touch=True, user_agent=UA)

    def top_shot(page, name):
        """본문 위(제목·메타·공유 줄) 영역 스크린샷"""
        page.evaluate("() => { const s=document.getElementById('readerScroll'); if (s) s.scrollTop = 0; }")
        page.wait_for_timeout(240)
        box = page.evaluate("""() => {
            const h = document.querySelector('#walkArticle5 .walk-head');
            const r = h.getBoundingClientRect();
            return {x: Math.max(0, r.left - 4), y: Math.max(0, r.top - 4), w: r.width + 8, h: r.height + 8};
        }""")
        page.screenshot(path=f"{OUT}/{name}", clip={"x": box["x"], "y": box["y"],
                                                    "width": box["w"], "height": box["h"]})

    # ================= 390px =================
    ctx = ctx_for(390)
    page = ctx.new_page()
    page.goto(BASE + "/walk/5/", wait_until="networkidle")
    page.evaluate("localStorage.removeItem('naruteo.react.v1')")
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(400)

    # 1) 초기 0개
    check("390 · 요약 배지 요소 생성", page.locator("#walkArticle5 .walk-share-row--top .nr-react-summary").count() == 1)
    vis0 = page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        if (!s) return null;
        const cs = getComputedStyle(s);
        return {hidden: s.hidden, display: cs.display, chips: s.querySelectorAll('.nr-react-sum-chip').length,
                h: s.getBoundingClientRect().height};
    }""")
    check("390 · 0개일 때 배지 숨김(칩 0)", vis0 and vis0["hidden"] and vis0["chips"] == 0, vis0)
    top_shot(page, "390-01-empty.png")

    row0 = page.evaluate("""() => {
        const r = document.querySelector('#walkArticle5 .walk-share-row--top');
        const rc = r.getBoundingClientRect();
        return {h: rc.height, right: rc.right, viewW: innerWidth,
                shareRight: r.querySelector('.walk-share').getBoundingClientRect().right};
    }""")
    check("390 · 공유 줄 한 줄(높이 40px 이하)이고 화면 밖으로 안 넘침",
          row0["h"] <= 40 and row0["right"] <= row0["viewW"], row0)

    # 2) 하단에서 따봉 + 빵 터졌어요
    page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"]').scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"]').click()
    page.wait_for_timeout(120)
    page.locator('#walkArticle5 .nr-react-btn[data-react="laugh"]').click()
    page.wait_for_timeout(200)

    live = page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        return {hidden: s.hidden, chips: [...s.querySelectorAll('.nr-react-sum-chip')].map(c => ({
            id: c.dataset.chip,
            num: c.querySelector('.nr-react-sum-num').textContent,
            svg: !!c.querySelector('.nr-react-sum-ico svg')
        }))};
    }""")
    check("390 · 반응 2개를 누르면 새로고침 없이 상단 칩 2개(각 1)",
          (not live["hidden"]) and [c["id"] for c in live["chips"]] == ["thumbs", "laugh"]
          and [c["num"] for c in live["chips"]] == ["1", "1"], live)
    check("390 · 칩 아이콘은 SVG", all(c["svg"] for c in live["chips"]), live)
    top_shot(page, "390-02-two.png")

    # 3) 새로고침 후 유지
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(450)
    keep = page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        return {hidden: s.hidden, n: s.querySelectorAll('.nr-react-sum-chip').length,
                nums: [...s.querySelectorAll('.nr-react-sum-num')].map(e => e.textContent)};
    }""")
    check("390 · 새로고침 후 상단 요약 유지", (not keep["hidden"]) and keep["n"] == 2
          and keep["nums"] == ["1", "1"], keep)
    top_shot(page, "390-03-after-reload.png")

    # 4) 배지 탭 → 하단 반응 영역으로 이동 (공유 클릭과 겹치지 않음)
    page.evaluate("() => { const s=document.getElementById('readerScroll'); if (s) s.scrollTop = 0; }")
    page.wait_for_timeout(250)
    clipped = page.evaluate("() => { try { return document.getElementById('toast').hidden; } catch (e) { return true; } }")
    page.locator("#walkArticle5 .nr-react-summary").click()
    page.wait_for_timeout(900)
    after = page.evaluate("""() => {
        const s = document.getElementById('readerScroll');
        const b = document.querySelector('#walkArticle5 .nr-react').getBoundingClientRect();
        const sr = s.getBoundingClientRect();
        return {scrollTop: Math.round(s.scrollTop), blockTop: Math.round(b.top - sr.top),
                blockVisible: b.top >= sr.top - 1 && b.bottom <= sr.bottom + 1};
    }""")
    check("390 · 배지 탭 → 하단 반응 영역으로 스크롤", after["scrollTop"] > 100 and after["blockVisible"], after)
    check("390 · 배지 탭은 공유 복사로 새지 않음(토스트 없음)",
          page.evaluate("() => { const t = document.getElementById('toast'); return t.hidden === true; }"))
    page.screenshot(path=f"{OUT}/390-04-badge-tap-scrolled.png")

    # 5) 4개 모두 켜고 레이아웃
    for rid in ("visit", "next"):
        page.locator(f'#walkArticle5 .nr-react-btn[data-react="{rid}"]').click()
        page.wait_for_timeout(160)
    page.wait_for_timeout(500)
    four = page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        const r = document.querySelector('#walkArticle5 .walk-share-row--top');
        const rb = r.getBoundingClientRect(), sb = s.getBoundingClientRect();
        return {n: s.querySelectorAll('.nr-react-sum-chip').length,
                rowH: Math.round(rb.height), rowRight: Math.round(rb.right),
                sumLeft: Math.round(sb.left), sumRight: Math.round(sb.right),
                viewW: innerWidth,
                overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                rowOverflow: r.scrollWidth - r.clientWidth};
    }""")
    check("390 · 4개 다 켜도 칩 4개 · 가로 넘침 0", four["n"] == 4 and four["overflow"] <= 0
          and four["rowOverflow"] <= 0 and four["sumRight"] <= four["viewW"], four)
    page.evaluate("() => { const s=document.getElementById('readerScroll'); if (s) s.scrollTop = 0; }")
    page.wait_for_timeout(250)
    top_shot(page, "390-05-four-chips.png")

    # 6) 모두 취소 → 다시 숨김
    page.locator('#walkArticle5 .nr-react-btn[data-react="thumbs"]').scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    for rid in ("thumbs", "laugh", "visit", "next"):
        page.locator(f'#walkArticle5 .nr-react-btn[data-react="{rid}"]').click()
        page.wait_for_timeout(180)
    page.wait_for_timeout(450)
    gone = page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        return {hidden: s.hidden, n: s.querySelectorAll('.nr-react-sum-chip').length};
    }""")
    check("390 · 모두 취소하면 배지 다시 숨김", gone["hidden"] and gone["n"] == 0, gone)
    ctx.close()

    # ================= 360px =================
    ctx = ctx_for(360)
    page = ctx.new_page()
    page.goto(BASE + "/walk/5/", wait_until="networkidle")
    page.evaluate("localStorage.setItem('naruteo.react.v1', JSON.stringify({v:1, mine:{'walk5:thumbs':1,'walk5:laugh':1,'walk5:visit':1,'walk5:next':1}}))")
    page.reload(wait_until="networkidle")
    page.wait_for_timeout(450)
    n360 = page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        const r = document.querySelector('#walkArticle5 .walk-share-row--top');
        const sb = s.getBoundingClientRect();
        return {hidden: s.hidden, n: s.querySelectorAll('.nr-react-sum-chip').length,
                rowH: Math.round(r.getBoundingClientRect().height),
                wrap: getComputedStyle(r).flexWrap,
                sumRight: Math.round(sb.right), viewW: innerWidth,
                overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
                rowOverflow: r.scrollWidth - r.clientWidth,
                chips: [...s.querySelectorAll('.nr-react-sum-chip')].map(c => {
                    const b = c.getBoundingClientRect();
                    return {id: c.dataset.chip, w: Math.round(b.width), right: Math.round(b.right), top: Math.round(b.top)};
                })};
    }""")
    check("360 · 칩 4개 모두 표시", (not n360["hidden"]) and n360["n"] == 4, n360)
    check("360 · 가로 넘침 0 (문서·공유 줄)", n360["overflow"] <= 0 and n360["rowOverflow"] <= 0, n360)
    check("360 · 칩이 화면 안에 들어옴", all(c["right"] <= n360["viewW"] for c in n360["chips"]), n360["chips"])
    page.evaluate("() => { const s=document.getElementById('readerScroll'); if (s) s.scrollTop = 0; }")
    page.wait_for_timeout(250)
    top_shot(page, "360-01-four-chips.png")
    page.screenshot(path=f"{OUT}/360-02-page-top.png")
    ctx.close()

    # ================= 1~4호 · 대문 미노출 =================
    ctx = ctx_for(390)
    page = ctx.new_page()
    for n in (1, 2, 3, 4):
        page.goto(f"{BASE}/walk/{n}/", wait_until="networkidle")
        page.wait_for_timeout(220)
        c = page.evaluate("""() => ({
            sum: document.querySelectorAll('.nr-react-summary').length,
            sumRow: document.querySelectorAll('.nr-react-sum-row').length,
            react: document.querySelectorAll('.nr-react').length})""")
        check(f"/walk/{n}/ 에는 요약 배지·반응 블록 없음", c["sum"] == 0 and c["sumRow"] == 0 and c["react"] == 0, c)
    page.goto(BASE + "/", wait_until="networkidle")
    page.wait_for_timeout(500)
    home = page.evaluate("""() => ({
        sum: document.querySelectorAll('.nr-react-summary').length,
        sumRow: document.querySelectorAll('.nr-react-sum-row').length,
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth})""")
    check("대문: 요약 배지 없음 · 가로 넘침 0", home["sum"] == 0 and home["sumRow"] == 0 and home["overflow"] <= 0, home)

    # 대문 #walk5 해시 진입에서도 동작
    page.goto(BASE + "/", wait_until="networkidle")
    page.evaluate("localStorage.setItem('naruteo.react.v1', JSON.stringify({v:1, mine:{'walk5:thumbs':1,'walk5:laugh':1,'walk5:visit':1,'walk5:next':1}}))")
    page.goto(BASE + "/#walk5", wait_until="networkidle")
    page.wait_for_timeout(1100)
    hash_view = page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        return {n: s ? s.querySelectorAll('.nr-react-sum-chip').length : -1,
                hidden: s ? s.hidden : null,
                react: document.querySelectorAll('#walkArticle5 .nr-react-btn').length};
    }""")
    check("#walk5 상세에서도 상단 요약(저장된 4개) 동작", hash_view["n"] == 4 and hash_view["react"] == 4, hash_view)
    # 상세에서도 배지 탭 → 하단 반응 영역으로 이동
    page.locator("#walkArticle5 .nr-react-summary").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.locator("#walkArticle5 .nr-react-summary").click()
    page.wait_for_timeout(900)
    hash_jump = page.evaluate("""() => {
        const s = document.getElementById('readerScroll');
        const b = document.querySelector('#walkArticle5 .nr-react').getBoundingClientRect();
        const sr = s.getBoundingClientRect();
        return {scrollTop: Math.round(s.scrollTop),
                blockVisible: b.top >= sr.top - 1 && b.bottom <= sr.bottom + 1};
    }""")
    check("#walk5 상세 · 배지 탭 → 하단 반응 영역으로 스크롤",
          hash_jump["scrollTop"] > 100 and hash_jump["blockVisible"], hash_jump)
    page.evaluate("""() => {
        const s = document.querySelector('#walkArticle5 .nr-react-summary');
        if (s) s.scrollIntoView({block: 'center'});
    }""")
    page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/390-06-hash-walk5.png")
    ctx.close()
    browser.close()

if server:
    server.shutdown()

summary = {"mode": MODE, "base": BASE, "shot_dir": OUT,
           "pass": sum(1 for r in results if r[1]), "fail": sum(1 for r in results if not r[1]),
           "items": [{"name": n, "ok": o, "detail": str(d)} for n, o, d in results]}
with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(json.dumps({"pass": summary["pass"], "fail": summary["fail"], "shot_dir": OUT}, ensure_ascii=False))
for n, o, d in results:
    if not o:
        print("FAILED:", n, d)
sys.exit(0 if summary["fail"] == 0 else 1)
