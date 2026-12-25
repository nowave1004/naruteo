/* ===== 나·루터 임시 오픈 준비 PIN 잠금 게이트 — 2026-12-20 =====
   · index.html · walk/1~5/index.html <head>의 GATE:HEAD 블록에서만 로드한다.
   · <head> 인라인 스크립트가 먼저 html.gate-locked(+ skip-intro)를 붙여 첫 페인트 전에
     본문을 숨긴다(0ms FOUC). 이미 통과한 방문(localStorage 'narouter:gate' = 해시)이면
     이 파일은 아무것도 하지 않고 즉시 빠진다 — 기존 페이지·인트로가 그대로 동작.
   · 평문 PIN은 HTML·JS·저장소 어디에도 두지 않는다 — 미리 계산한 SHA-256 해시(16진 64자)만 대조한다.
   · 통과하면 localStorage에 해시 토큰을 저장하고 게이트가 부드럽게 사라진다.
     홈(/)이면 잠금 중 건너뛰었던 배사공 해돋이 인트로(intro.js)를 바로 이어서 재생한다.
   · 오픈 베타 때 각 페이지의 GATE:HEAD 블록 · 이 파일 · gate.css 를 지우면 한 번에 해제(복원점 safe-20261220-gate). */
(function () {
  'use strict';

  var docEl = document.documentElement;
  if (!docEl.classList.contains('gate-locked')) return;   /* 이미 통과한 방문 — 간섭 없음 */

  var STORE_KEY = 'narouter:gate';
  var GATE_HASH = '485915bc4c216075d2a3c77ee94bae240e06a8379d010b039e62bbb5c394c96c';
  var EXIT_MS = 360;

  var gate = document.createElement('div');
  gate.className = 'nr-gate';
  gate.id = 'nrGate';
  gate.setAttribute('role', 'dialog');
  gate.setAttribute('aria-modal', 'true');
  gate.setAttribute('aria-labelledby', 'nrGateTitle');
  gate.setAttribute('aria-describedby', 'nrGateSub');
  gate.innerHTML =
    '<div class="nr-gate-bg" aria-hidden="true"></div>' +
    '<div class="nr-gate-inner">' +
      '<div class="nr-gate-brand" aria-label="나·루터">' +
        '<span class="nr-gate-mark" aria-hidden="true">' +
          '<svg viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg" focusable="false">' +
            '<path d="M12 20a8 8 0 0 1 16 0Z" fill="#FFE042"/>' +
            '<path d="M5 20h30" stroke="#F7F5F0" stroke-width="2" stroke-linecap="round" opacity=".82"/>' +
            '<path d="M10 26c3.3 0 3.3 1.8 6.7 1.8s3.3-1.8 6.6-1.8 3.3 1.8 6.7 1.8" fill="none" stroke="#F7F5F0" stroke-width="1.5" stroke-linecap="round" opacity=".4"/>' +
            '<path d="M13 31.5c2.7 0 2.7 1.4 5.4 1.4s2.6-1.4 5.3-1.4 2.7 1.4 5.3 1.4" fill="none" stroke="#F7F5F0" stroke-width="1.3" stroke-linecap="round" opacity=".22"/>' +
          '</svg>' +
        '</span>' +
        '<span class="nr-gate-brandtext">나<span class="nr-gate-dot">·</span>루터</span>' +
      '</div>' +
      '<div class="nr-gate-card">' +
        '<span class="nr-gate-pill"><i></i>오픈 준비 중</span>' +
        '<h1 class="nr-gate-title" id="nrGateTitle">비공개 테스트 중입니다</h1>' +
        '<p class="nr-gate-sub" id="nrGateSub">입장 번호를 입력해 주세요</p>' +
        '<form class="nr-gate-form" id="nrGateForm" novalidate autocomplete="off">' +
          '<div class="nr-gate-field" id="nrGateField">' +
            '<input class="nr-gate-input" id="nrGateInput" type="password" inputmode="numeric" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="입장 번호" aria-label="입장 번호" enterkeyhint="go">' +
            '<button type="button" class="nr-gate-eye" id="nrGateEye" aria-label="입장 번호 보기" aria-pressed="false">보기</button>' +
          '</div>' +
          '<p class="nr-gate-msg" id="nrGateMsg" role="alert" aria-live="assertive"></p>' +
          '<button type="submit" class="nr-gate-btn" id="nrGateBtn">입장하기</button>' +
        '</form>' +
        '<a class="nr-gate-preview" href="/portfolio/">나루터 미리보기 바로가기 <span class="nr-gate-preview-arrow" aria-hidden="true">→</span></a>' +
      '</div>' +
      '<p class="nr-gate-foot">NA+ROUTER · narouter.kr</p>' +
    '</div>';
  docEl.appendChild(gate);

  var form = gate.querySelector('#nrGateForm');
  var field = gate.querySelector('#nrGateField');
  var input = gate.querySelector('#nrGateInput');
  var eye = gate.querySelector('#nrGateEye');
  var msg = gate.querySelector('#nrGateMsg');
  var btn = gate.querySelector('#nrGateBtn');
  var busy = false;

  function setMsg(text) {
    msg.textContent = text || '';
    msg.classList.toggle('is-on', !!text);
  }

  function shake() {
    field.classList.remove('is-shake');
    void field.offsetWidth;   /* 애니메이션 재시작 */
    field.classList.add('is-shake');
  }

  function subtleAvailable() {
    return !!(window.crypto && window.crypto.subtle && window.crypto.subtle.digest &&
              typeof window.TextEncoder === 'function');
  }

  function toHex(buf) {
    var bytes = new Uint8Array(buf), out = '';
    for (var i = 0; i < bytes.length; i++) out += (bytes[i] < 16 ? '0' : '') + bytes[i].toString(16);
    return out;
  }

  /* 홈(/)이면 잠금 해제 직후 배사공 해돋이 인트로를 바로 재생한다.
     잠금 중에는 html.skip-intro 때문에 intro.js가 즉시 반환했으므로, skip-intro를 떼고 다시 실행한다. */
  function playIntroNow() {
    var ov = document.getElementById('introOverlay');
    if (!ov) return;                                            /* /walk/1~5/에는 인트로 없음 */
    if (ov.classList.contains('is-done')) return;
    var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    if (reduce) return;
    docEl.classList.remove('skip-intro');
    docEl.classList.add('intro-lock');
    var cur = document.querySelector('script[src*="assets/intro.js"]');
    var s = document.createElement('script');
    s.src = cur ? cur.getAttribute('src') : 'assets/intro.js';
    s.setAttribute('data-nr-gate-replay', '1');
    (document.body || docEl).appendChild(s);
  }

  function unlock() {
    try { localStorage.setItem(STORE_KEY, GATE_HASH); } catch (e) { /* 저장이 막힌 브라우저는 이번 방문만 통과 */ }
    gate.classList.add('is-leaving');
    setTimeout(function () {
      if (gate.parentNode) gate.parentNode.removeChild(gate);
      docEl.classList.remove('gate-locked');
      playIntroNow();
      try { window.dispatchEvent(new Event('resize')); } catch (e) { /* 본문 레이아웃 재계산 */ }
    }, EXIT_MS);
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (busy) return;
    var val = (input.value || '').trim();
    if (!val) { input.focus(); return; }
    if (!subtleAvailable()) {
      setMsg('지금 브라우저에서는 입장 확인이 되지 않아요. 브라우저나 앱을 업데이트한 뒤 다시 시도해 주세요.');
      return;
    }
    busy = true;
    btn.disabled = true;
    setMsg('');
    var data;
    try {
      data = new TextEncoder().encode(val);
    } catch (e) {
      busy = false; btn.disabled = false;
      setMsg('입장 확인 중 문제가 생겼어요. 다시 시도해 주세요.');
      return;
    }
    window.crypto.subtle.digest('SHA-256', data).then(function (buf) {
      busy = false;
      btn.disabled = false;
      if (toHex(buf) === GATE_HASH) {
        input.value = '';
        unlock();
      } else {
        shake();
        setMsg('입장 번호가 맞지 않습니다');
        input.value = '';
        input.focus();
      }
    }, function () {
      busy = false;
      btn.disabled = false;
      setMsg('입장 확인 중 문제가 생겼어요. 다시 시도해 주세요.');
    });
  });

  input.addEventListener('input', function () {
    if (msg.textContent) setMsg('');
    field.classList.remove('is-shake');
  });

  eye.addEventListener('click', function () {
    var show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    eye.textContent = show ? '숨기기' : '보기';
    eye.setAttribute('aria-label', show ? '입장 번호 숨기기' : '입장 번호 보기');
    eye.setAttribute('aria-pressed', show ? 'true' : 'false');
    input.focus();
  });
})();
