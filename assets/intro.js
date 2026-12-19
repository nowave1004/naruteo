/* ===== 나·루터 홈 첫 방문 배사공 해돋이 인트로 (2.8초) — 2026-12-19 =====
   · 홈(index.html)에서만 로드. /walk/1~5/ 정적 페이지에는 들어가지 않는다.
   · 첫 방문 1회만 재생(localStorage 키 narouter_intro_seen_v1 = '1').
   · URL에 ?intro=1이 있으면 저장값과 무관하게 강제 재생.
   · 재방문·모션 줄이기 설정은 <head> 인라인 스크립트가 html.skip-intro를 먼저 붙여
     오버레이가 한 프레임도 보이지 않는다(FOUC 0).
   · 2800ms 재생 → 완료 시 0.45s 페이드아웃. 건너뛰기 버튼·ESC·오버레이 클릭은 즉시 종료.
   · 세로(600×1000 기준) / 가로(hero.svg 1200×430 기준) 구도를 화면 비율에 맞춰
     viewBox를 늘려 잘림 0%로 그린다. */
(function () {
  'use strict';

  var docEl = document.documentElement;
  var overlay = document.getElementById('introOverlay');
  if (!overlay) return;
  if (docEl.classList.contains('skip-intro')) return;

  var svg = document.getElementById('introScene');
  var portrait = document.getElementById('introScenePortrait');
  var wide = document.getElementById('introSceneWide');
  var skipBtn = document.getElementById('introSkip');
  if (!svg || !portrait || !wide) return;

  var KEY = 'narouter_intro_seen_v1';
  var DURATION = 2800;
  var FADE_MS = 450;
  var BOAT_END = 0.62;
  var LOGO_START = 0.22;
  var LOGO_END = 0.72;

  var finished = false;
  var rafId = 0;
  var startTime = 0;
  var lastP = 0;
  var scene = null;

  function readCfg(g) {
    return {
      logoX: parseFloat(g.getAttribute('data-logo-x')) || 0,
      logoFrom: parseFloat(g.getAttribute('data-logo-from')) || 0,
      logoTo: parseFloat(g.getAttribute('data-logo-to')) || 0,
      boatFrom: parseFloat(g.getAttribute('data-boat-from')) || 0,
      boatTo: parseFloat(g.getAttribute('data-boat-to')) || 0,
      boatY: parseFloat(g.getAttribute('data-boat-y')) || 0,
      boatBob: parseFloat(g.getAttribute('data-boat-bob')) || 0,
      logo: g.querySelector('.js-intro-logo'),
      boat: g.querySelector('.js-intro-boat')
    };
  }

  /* 화면 비율에 따라 viewBox를 늘려 장면 전체가 잘리지 않게 한다.
     세로: 600×1000 기준 · 가로(aspect>=1): 1200×430(hero.svg) 기준 */
  function setViewBox() {
    var w = window.innerWidth || docEl.clientWidth || 390;
    var h = window.innerHeight || docEl.clientHeight || 844;
    var a = w / h;
    if (a >= 1) {
      var vbH = 1200 / a;
      var y0 = 299 - 0.6 * vbH;
      svg.setAttribute('viewBox', '0 ' + y0.toFixed(2) + ' 1200 ' + vbH.toFixed(2));
      portrait.style.display = 'none';
      wide.style.display = 'inline';
      scene = wide;
    } else {
      wide.style.display = 'none';
      portrait.style.display = 'inline';
      if (a <= 0.6) {
        var ph = 600 / a;
        var py0 = 582 - 0.582 * ph;
        svg.setAttribute('viewBox', '0 ' + py0.toFixed(2) + ' 600 ' + ph.toFixed(2));
      } else {
        var pw = 1000 * a;
        var px0 = (600 - pw) / 2;
        svg.setAttribute('viewBox', px0.toFixed(2) + ' 0 ' + pw.toFixed(2) + ' 1000');
      }
      scene = portrait;
    }
    if (!scene._cfg) scene._cfg = readCfg(scene);
    return scene._cfg;
  }

  function easeInOutSine(t) { return -(Math.cos(Math.PI * t) - 1) / 2; }
  function easeOutCubic(t) { return 1 - Math.pow(1 - t, 3); }

  function render(p) {
    var c = scene._cfg;
    if (!c) return;

    /* 배사공·나룻배: 부두(오른쪽)에서 왼쪽으로 미끄러지듯 이동 */
    if (c.boat) {
      var bp = Math.min(1, p / BOAT_END);
      var bx = c.boatFrom + (c.boatTo - c.boatFrom) * easeInOutSine(bp);
      var by = c.boatY + Math.sin(p * Math.PI * 5) * c.boatBob;
      c.boat.setAttribute('transform', 'translate(' + bx.toFixed(2) + ', ' + by.toFixed(2) + ')');
    }

    /* 나루TR 로고: 산 능선 뒤에서 해처럼 솟아오른다 */
    if (c.logo) {
      if (p < LOGO_START) {
        c.logo.setAttribute('opacity', '0');
        c.logo.setAttribute('transform', 'translate(' + c.logoX + ', ' + c.logoFrom + ')');
      } else {
        var lp = Math.min(1, (p - LOGO_START) / (LOGO_END - LOGO_START));
        var le = easeOutCubic(lp);
        var ly = c.logoFrom + (c.logoTo - c.logoFrom) * le;
        c.logo.setAttribute('opacity', Math.min(1, lp * 1.45).toFixed(3));
        c.logo.setAttribute('transform', 'translate(' + c.logoX + ', ' + ly.toFixed(2) + ')');
      }
    }
  }

  function saveSeen() {
    try { localStorage.setItem(KEY, '1'); } catch (e) { /* 시크릿창·차단 환경은 무시 */ }
  }

  function cleanup() {
    document.removeEventListener('keydown', onKey);
    window.removeEventListener('resize', onResize);
    window.removeEventListener('orientationchange', onResize);
  }

  function hideOverlay() {
    overlay.classList.add('is-done');
    docEl.classList.remove('intro-lock');
  }

  /* 건너뛰기 · ESC · 오버레이 클릭: 즉시 종료 */
  function skipNow() {
    if (finished) return;
    finished = true;
    if (rafId) cancelAnimationFrame(rafId);
    saveSeen();
    cleanup();
    hideOverlay();
  }

  /* 2.8초 재생 완료: 0.45초 부드러운 페이드아웃 뒤 숨김 */
  function complete() {
    if (finished) return;
    finished = true;
    if (rafId) cancelAnimationFrame(rafId);
    saveSeen();
    cleanup();
    overlay.classList.add('is-leaving');
    setTimeout(hideOverlay, FADE_MS + 10);
  }

  function onKey(e) {
    if (e.key === 'Escape' || e.key === 'Esc' || e.keyCode === 27) skipNow();
  }

  function onResize() {
    setViewBox();
    if (!finished) render(lastP);
  }

  function tick(now) {
    if (finished) return;
    if (!startTime) startTime = now;
    var p = Math.min(1, (now - startTime) / DURATION);
    lastP = p;
    render(p);
    if (p < 1) {
      rafId = requestAnimationFrame(tick);
    } else {
      complete();
    }
  }

  setViewBox();
  render(0);

  overlay.addEventListener('click', skipNow);
  if (skipBtn) {
    skipBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      skipNow();
    });
  }
  document.addEventListener('keydown', onKey);
  window.addEventListener('resize', onResize);
  window.addEventListener('orientationchange', onResize);

  rafId = requestAnimationFrame(tick);
})();
