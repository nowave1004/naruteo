/* ===== 나·루터 독자 반응 버튼 (테스트 버전 · 5호 글 전용) =====
   · 2026-12-18 · 커스텀 입체 SVG 4종 + 누르면 화면 앞으로 쑤욱 튀어나오는 3D 팝업
   · 2026-12-18-2 · 본문 위 `🔗 이 글 공유하기` 옆에 실시간 반응 요약 배지(1개 이상일 때만)
   · 이 파일은 `#walkArticle5`(data-article="walk5") 안에서만 동작한다.
     1~4호 글과 대문 등 다른 화면에는 요소를 만들지도 않고 스타일도 붙이지 않는다.
   · 집계 저장: 지금은 localStorage(이 브라우저 1인 1회 토글)만.
     서버(Supabase) 붙일 때는 load/save + BASE 만 바꾸면 화면 코드는 그대로 쓴다. */
(function () {
  'use strict';

  var POST = 'walk5';
  var KEY = 'naruteo.react.v1';
  var BASE = {}; /* 서버 집계값 자리 — 지금은 비어 있음(0부터 시작). DB 붙이면 여기에 채운다. */
  var reduceMotion = false;
  try { reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  /* ---------- 아이콘: 직접 그린 입체 SVG 4종 (OS 이모지 아님) ---------- */
  var S = '<svg class="nr-svg" viewBox="0 0 48 48" aria-hidden="true" focusable="false">';

  /* 1) 따봉! — 입체 엄지척 (엄지 두 마디·손톱·손가락 마디·빛과 그림자) */
  var ICON_THUMBS = S +
    '<defs>' +
      '<linearGradient id="nrThA" x1=".12" y1="0" x2=".8" y2="1">' +
        '<stop offset="0" stop-color="#FFE4D8"/><stop offset=".3" stop-color="#F58A6D"/>' +
        '<stop offset=".7" stop-color="#DA5645"/><stop offset="1" stop-color="#B93B2E"/>' +
      '</linearGradient>' +
      '<linearGradient id="nrThB" x1="0" y1="0" x2=".18" y2="1">' +
        '<stop offset="0" stop-color="#A8342A"/><stop offset="1" stop-color="#7C231B"/>' +
      '</linearGradient>' +
      '<linearGradient id="nrThF" x1=".2" y1="0" x2=".6" y2="1">' +
        '<stop offset="0" stop-color="#FFD8C8"/><stop offset=".45" stop-color="#EE7C60"/><stop offset="1" stop-color="#C4483A"/>' +
      '</linearGradient>' +
    '</defs>' +
    '<ellipse cx="26" cy="43.6" rx="13" ry="2.9" fill="#1F2A44" opacity=".15"/>' +
    /* 옆면(두께) */
    '<g fill="url(#nrThB)" transform="translate(1.6 2.4)">' +
      '<rect x="14" y="20.4" width="19" height="20.6" rx="8.6"/>' +
      '<rect x="28" y="20.2" width="13.5" height="5.2" rx="2.6"/>' +
      '<rect x="28.4" y="25.9" width="12.8" height="5.2" rx="2.6"/>' +
      '<rect x="28.2" y="31.6" width="12.2" height="5.2" rx="2.6"/>' +
      '<rect x="11.4" y="9.6" width="9.2" height="13" rx="4.6" transform="rotate(-24 16 16.1)"/>' +
      '<rect x="14.4" y="4.6" width="8.6" height="10.6" rx="4.3" transform="rotate(-8 18.7 9.9)"/>' +
    '</g>' +
    /* 손바닥 + 엄지뿌리 볼록 */
    '<rect x="14" y="20.4" width="19" height="20.6" rx="8.6" fill="url(#nrThA)"/>' +
    '<ellipse cx="19.6" cy="25.6" rx="6.4" ry="7.2" fill="url(#nrThA)"/>' +
    /* 손가락 3마디 */
    '<g fill="url(#nrThF)">' +
      '<rect x="28" y="20.2" width="13.5" height="5.2" rx="2.6"/>' +
      '<rect x="28.4" y="25.9" width="12.8" height="5.2" rx="2.6"/>' +
      '<rect x="28.2" y="31.6" width="12.2" height="5.2" rx="2.6"/>' +
    '</g>' +
    /* 엄지 (두 마디로 꺾여 올라간다) */
    '<rect x="11.4" y="9.6" width="9.2" height="13" rx="4.6" transform="rotate(-24 16 16.1)" fill="url(#nrThA)"/>' +
    '<rect x="14.4" y="4.6" width="8.6" height="10.6" rx="4.3" transform="rotate(-8 18.7 9.9)" fill="url(#nrThA)"/>' +
    /* 손톱 */
    '<ellipse cx="17.4" cy="10" rx="2.5" ry="3.4" transform="rotate(-8 17.4 10)" fill="#FFE9DE" opacity=".95"/>' +
    '<ellipse cx="17.4" cy="10" rx="2.5" ry="3.4" transform="rotate(-8 17.4 10)" fill="none" stroke="#C4483A" stroke-opacity=".25" stroke-width=".7"/>' +
    /* 엄지 관절 주름 */
    '<path d="M14.6 15.4q2.7 1.5 5.8.6" stroke="#8E2A20" stroke-opacity=".26" stroke-width="1.2" stroke-linecap="round" fill="none"/>' +
    /* 손가락 사이 홈 */
    '<g stroke="#8E2A20" stroke-opacity=".3" stroke-width="1.2" stroke-linecap="round">' +
      '<path d="M29.6 25.5h11.2"/><path d="M30 31.2h10.6"/>' +
    '</g>' +
    /* 손등 광택 */
    '<path d="M17.2 21.9q2.6-1.3 5.4-1l-.7 2.6q-2.4-.2-4.3.8z" fill="#fff" opacity=".4"/>' +
  '</svg>';

  /* 2) 빵 터졌어요 — 웃음 폭발(파동) + 터진 웃음 */
  var ICON_LAUGH = S +
    '<defs>' +
      '<linearGradient id="nrLaA" x1=".1" y1="0" x2=".9" y2="1">' +
        '<stop offset="0" stop-color="#F79361"/><stop offset=".45" stop-color="#E15A45"/>' +
        '<stop offset="1" stop-color="#B7382C"/>' +
      '</linearGradient>' +
      '<linearGradient id="nrLaF" x1=".2" y1="0" x2=".7" y2="1">' +
        '<stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FBEFE6"/>' +
      '</linearGradient>' +
      '<linearGradient id="nrLaM" x1="0" y1="0" x2="0" y2="1">' +
        '<stop offset="0" stop-color="#3B2033"/><stop offset="1" stop-color="#1F2A44"/>' +
      '</linearGradient>' +
    '</defs>' +
    '<path d="M24 4.2 L28.9 12.6 L38.3 10.1 L35.8 19.5 L44.2 24 L35.8 28.5 L38.3 37.9 L28.9 35.4 L24 43.8 L19.1 35.4 L9.7 37.9 L12.2 28.5 L3.8 24 L12.2 19.5 L9.7 10.1 L19.1 12.6 Z" ' +
      'fill="#8E2A20" opacity=".55" transform="translate(.7 2.1)"/>' +
    '<path d="M24 3.4 L28.9 11.8 L38.3 9.3 L35.8 18.7 L44.2 23.2 L35.8 27.7 L38.3 37.1 L28.9 34.6 L24 43 L19.1 34.6 L9.7 37.1 L12.2 27.7 L3.8 23.2 L12.2 18.7 L9.7 9.3 L19.1 11.8 Z" ' +
      'fill="url(#nrLaA)"/>' +
    '<circle cx="24" cy="23.6" r="12.2" fill="url(#nrLaF)"/>' +
    '<circle cx="24" cy="23.6" r="12.2" fill="none" stroke="#C33F31" stroke-opacity=".22" stroke-width="1.1"/>' +
    /* 눈(웃어 접힌 눈) */
    '<g fill="none" stroke="#1F2A44" stroke-width="2.3" stroke-linecap="round">' +
      '<path d="M17.1 20.9q2.7-3.2 5.4 0"/><path d="M25.4 20.9q2.7-3.2 5.4 0"/>' +
    '</g>' +
    /* 입(빵 터져 벌어진 입) */
    '<path d="M17.9 26.6h12.2c0 5.4-2.9 7.8-6.1 7.8s-6.1-2.4-6.1-7.8z" fill="url(#nrLaM)"/>' +
    '<path d="M20.9 32.6q3.1 1.9 6.2 0-3.1 2.6-6.2 0z" fill="#F28569"/>' +
    /* 반짝이 */
    '<path d="M40.6 8.2l.9 2.3 2.3.9-2.3.9-.9 2.3-.9-2.3-2.3-.9 2.3-.9z" fill="#E8B04B"/>' +
    '<path d="M7.4 13.6l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z" fill="#E8B04B" opacity=".85"/>' +
  '</svg>';

  /* 3) 가볼래요 — 나룻배(돛)와 물결 */
  var ICON_VISIT = S +
    '<defs>' +
      '<linearGradient id="nrViA" x1=".05" y1="0" x2=".9" y2="1">' +
        '<stop offset="0" stop-color="#F4906F"/><stop offset=".5" stop-color="#D94E41"/><stop offset="1" stop-color="#B33B2D"/>' +
      '</linearGradient>' +
      '<linearGradient id="nrViS" x1="0" y1="0" x2=".6" y2="1">' +
        '<stop offset="0" stop-color="#3D4C6B"/><stop offset="1" stop-color="#1F2A44"/>' +
      '</linearGradient>' +
    '</defs>' +
    /* 물결 */
    '<g fill="none" stroke="#9DB2C6" stroke-width="2.3" stroke-linecap="round" opacity=".95">' +
      '<path d="M5.4 40.6q4-2.9 8 0t8 0t8 0"/>' +
      '<path d="M12.6 44.6q3.2-2.2 6.4 0t6.4 0t6.4 0" opacity=".6"/>' +
    '</g>' +
    /* 돛(메인) */
    '<path d="M26.1 9.6l10.3 15.1H26.1z" fill="url(#nrViS)"/>' +
    '<path d="M26.1 9.6l4.1 15.1h-4.1z" fill="#1F2A44" opacity=".55"/>' +
    /* 돛(앞) */
    '<path d="M23.2 13.9v10.8h-8.4z" fill="#FDF3EC" stroke="#D94E41" stroke-opacity=".55" stroke-width="1.3"/>' +
    /* 돛대·깃발 */
    '<path d="M24.6 8.2v18.9" stroke="#1F2A44" stroke-width="2" stroke-linecap="round"/>' +
    '<path d="M24.6 6.2l4.6 1.7-4.6 1.8z" fill="#D94E41"/>' +
    /* 배(옆면 + 몸통) */
    '<path d="M10.6 30.4h26.8l-4.6 8.5a3.4 3.4 0 0 1-3 1.7H18.2a3.4 3.4 0 0 1-3-1.7z" fill="#8E2A20" opacity=".55" transform="translate(0 1.9)"/>' +
    '<path d="M10.6 28.6h26.8l-4.6 8.5a3.4 3.4 0 0 1-3 1.7H18.2a3.4 3.4 0 0 1-3-1.7z" fill="url(#nrViA)"/>' +
    '<path d="M12.4 30.3h23.2" stroke="#fff" stroke-opacity=".45" stroke-width="1.6" stroke-linecap="round"/>' +
  '</svg>';

  /* 4) 다음 편 기대 — 팝콘 통(다음 편을 기다리는 마음) */
  var ICON_NEXT = S +
    '<defs>' +
      '<linearGradient id="nrNxB" x1=".1" y1="0" x2=".9" y2="1">' +
        '<stop offset="0" stop-color="#F4906F"/><stop offset=".5" stop-color="#D94E41"/><stop offset="1" stop-color="#AE3729"/>' +
      '</linearGradient>' +
      '<radialGradient id="nrNxK" cx=".35" cy=".3" r=".85">' +
        '<stop offset="0" stop-color="#FFFFFF"/><stop offset=".7" stop-color="#FDF4EA"/><stop offset="1" stop-color="#EEDBCC"/>' +
      '</radialGradient>' +
      '<clipPath id="nrNxClip"><path d="M14.6 24.6h18.8l-2.7 14.6a3.2 3.2 0 0 1-3.1 2.6h-7.2a3.2 3.2 0 0 1-3.1-2.6z"/></clipPath>' +
    '</defs>' +
    /* 그림자 */
    '<ellipse cx="24" cy="43.4" rx="10.4" ry="2.4" fill="#1F2A44" opacity=".14"/>' +
    /* 옆면 */
    '<path d="M14.6 26.4h18.8l-2.7 14.6a3.2 3.2 0 0 1-3.1 2.6h-7.2a3.2 3.2 0 0 1-3.1-2.6z" fill="#8E2A20" opacity=".5"/>' +
    /* 통 */
    '<path d="M14.6 24.6h18.8l-2.7 14.6a3.2 3.2 0 0 1-3.1 2.6h-7.2a3.2 3.2 0 0 1-3.1-2.6z" fill="url(#nrNxB)"/>' +
    '<g clip-path="url(#nrNxClip)" fill="#fff" opacity=".72">' +
      '<rect x="18.2" y="24" width="3.1" height="18"/><rect x="24.1" y="24" width="3.1" height="18"/>' +
      '<rect x="30" y="24" width="3.1" height="18"/>' +
    '</g>' +
    /* 테두리 */
    '<rect x="12.8" y="21.6" width="22.4" height="4.8" rx="2.4" fill="#1F2A44"/>' +
    /* 팝콘 알갱이 */
    '<g fill="url(#nrNxK)" stroke="#E2CBB8" stroke-width=".7">' +
      '<circle cx="18.2" cy="18.4" r="4.3"/><circle cx="24" cy="16.6" r="4.9"/>' +
      '<circle cx="29.8" cy="18.4" r="4.3"/><circle cx="21" cy="12.4" r="3.6"/><circle cx="27.2" cy="12.8" r="3.4"/>' +
    '</g>' +
    /* 튀는 알갱이 + 반짝이 */
    '<circle cx="33.6" cy="8.6" r="2.7" fill="url(#nrNxK)" stroke="#E2CBB8" stroke-width=".7"/>' +
    '<path d="M38.4 15.4l.8 2.1 2.1.8-2.1.8-.8 2.1-.8-2.1-2.1-.8 2.1-.8z" fill="#E8B04B"/>' +
    '<path d="M9.8 8.8l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z" fill="#E8B04B" opacity=".9"/>' +
  '</svg>';

  var ITEMS = [
    { id: 'thumbs', label: '따봉!', icon: ICON_THUMBS },
    { id: 'laugh', label: '빵 터졌어요', icon: ICON_LAUGH },
    { id: 'visit', label: '가볼래요', icon: ICON_VISIT },
    { id: 'next', label: '다음 편 기대', icon: ICON_NEXT }
  ];

  /* ---------- 상단 요약 배지용 미니 아이콘 (24 격자 · 직접 그린 단색 실루엣) ----------
     큰 버튼의 입체 아이콘을 15px로 줄이면 뭉개져서, 같은 뜻을 지닌 납작한 미니 세트를 따로 그린다.
     그라데이션·defs id 가 없어 아래 버튼 아이콘과 id 가 부딪히지 않는다. */
  var MS = '<svg class="nr-msvg" viewBox="0 0 24 24" aria-hidden="true" focusable="false">';
  var CORAL = '#D94E41';
  var NAVY = '#1F2A44';

  /* 따봉 — 손목 + 손바닥 + 치켜 올린 엄지 */
  var MINI_THUMBS = MS +
    '<rect x="2.9" y="10.6" width="3.7" height="9.3" rx="1.3" fill="' + CORAL + '" opacity=".42"/>' +
    '<rect x="8.1" y="9.9" width="10.2" height="10" rx="2.7" fill="' + CORAL + '"/>' +
    '<rect x="8.9" y="3.2" width="4.7" height="9" rx="2.35" transform="rotate(-10 11.2 7.7)" fill="' + CORAL + '"/>' +
    '<g stroke="#fff" stroke-opacity=".5" stroke-width="1.05" stroke-linecap="round">' +
      '<path d="M12.4 11.4v7"/><path d="M15.6 11.4v7"/>' +
    '</g>' +
  '</svg>';

  /* 빵 터졌어요 — 웃음이 터진 별 모양 + 접힌 눈·벌어진 입 */
  var MINI_LAUGH = MS +
    '<path d="M12 1.8l2.3 4.66 4.92-1.67-1.67 4.92L22.2 12l-4.65 2.3 1.67 4.91-4.92-1.67L12 22.2l-2.3-4.66-4.91 1.67 1.67-4.91L1.8 12l4.66-2.3L4.79 4.79l4.91 1.67z" fill="' + CORAL + '"/>' +
    '<g fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round">' +
      '<path d="M8.7 10.1q1.5-1.8 3 0"/><path d="M12.3 10.1q1.5-1.8 3 0"/>' +
    '</g>' +
    '<path d="M8.9 13.1h6.2c0 2.7-1.4 3.9-3.1 3.9s-3.1-1.2-3.1-3.9z" fill="#fff"/>' +
  '</svg>';

  /* 가볼래요 — 나룻배(돛 둘 + 돛대 + 물결 위 배) */
  var MINI_VISIT = MS +
    '<path d="M12.9 3.1l5.4 8.3h-5.4z" fill="' + NAVY + '"/>' +
    '<path d="M11.5 5.6v5.8H7.6z" fill="' + CORAL + '"/>' +
    '<rect x="11.5" y="2.9" width="1.4" height="10.6" rx=".7" fill="' + NAVY + '"/>' +
    '<path d="M3.3 14.6h17.4l-2.2 4.4c-.4.9-1.3 1.5-2.3 1.5H7.8c-1 0-1.9-.6-2.3-1.5z" fill="' + CORAL + '"/>' +
    '<path d="M5.4 16.5h13.2" stroke="#fff" stroke-opacity=".45" stroke-width="1.2" stroke-linecap="round"/>' +
  '</svg>';

  /* 다음 편 기대 — 팝콘 통 + 튀어 오른 알갱이 */
  var MINI_NEXT = MS +
    '<path d="M7.4 9.6h9.2l-1.4 9.5c-.15 1-1 1.7-2 1.7h-2.4c-1 0-1.85-.7-2-1.7z" fill="' + CORAL + '"/>' +
    '<g fill="#fff" opacity=".6">' +
      '<rect x="9.6" y="10.6" width="1.5" height="9"/><rect x="13.1" y="10.6" width="1.5" height="9"/>' +
    '</g>' +
    '<g fill="#FBE2D3" stroke="' + CORAL + '" stroke-width=".9">' +
      '<circle cx="9.3" cy="6.8" r="2.5"/><circle cx="12.3" cy="5.3" r="2.7"/><circle cx="15.3" cy="6.9" r="2.4"/>' +
    '</g>' +
  '</svg>';

  var MINI = { thumbs: MINI_THUMBS, laugh: MINI_LAUGH, visit: MINI_VISIT, next: MINI_NEXT };

  /* ---------- 저장 (localStorage) ---------- */
  function readState() {
    try {
      var raw = window.localStorage.getItem(KEY);
      if (!raw) return { v: 1, mine: {} };
      var d = JSON.parse(raw);
      if (d && d.v === 1 && d.mine && typeof d.mine === 'object') return d;
    } catch (e) {}
    return { v: 1, mine: {} };
  }
  function writeState(d) {
    try { window.localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {}
  }
  var state = readState();
  function mineKey(id) { return POST + ':' + id; }
  function isOn(id) { return !!state.mine[mineKey(id)]; }
  function countOf(id) { return (BASE[id] || 0) + (isOn(id) ? 1 : 0); }

  /* ---------- 3D 팝업 ---------- */
  var layer = null;
  function ensureLayer() {
    if (layer && layer.parentNode) return layer;
    layer = document.createElement('div');
    layer.className = 'nr-pop-layer';
    layer.setAttribute('aria-hidden', 'true');
    document.body.appendChild(layer);
    return layer;
  }

  function pop(btn, id, dir) {
    if (reduceMotion) return;
    var ico = btn.querySelector('.nr-react-ico');
    if (!ico) return;
    var box = ico.getBoundingClientRect();
    if (!box.width || !box.height) return;
    var cx = box.left + box.width / 2;
    var cy = box.top + box.height / 2;
    var host = ensureLayer();

    if (dir === 'on') {
      var node = document.createElement('div');
      node.className = 'nr-pop';
      node.style.left = cx + 'px';
      node.style.top = cy + 'px';
      node.style.setProperty('--nr-size', Math.max(46, Math.min(66, box.width * 1.62)) + 'px');
      node.innerHTML = iconOf(id);
      host.appendChild(node);

      var ring = document.createElement('div');
      ring.className = 'nr-pop-ring';
      ring.style.left = cx + 'px';
      ring.style.top = cy + 'px';
      ring.style.setProperty('--nr-ring', Math.round(box.width * 1.5) + 'px');
      host.appendChild(ring);

      var all = [node, ring];
      var sparks = 8;
      for (var i = 0; i < sparks; i++) {
        var sp = document.createElement('i');
        sp.className = 'nr-spark';
        sp.style.left = cx + 'px';
        sp.style.top = cy + 'px';
        sp.style.setProperty('--nr-a', Math.round(i * (360 / sparks) + (Math.random() * 22 - 11)) + 'deg');
        sp.style.setProperty('--nr-d', Math.round(34 + Math.random() * 16) + 'px');
        sp.innerHTML = '<i></i>';
        host.appendChild(sp);
        all.push(sp);
      }
      setTimeout(function () {
        for (var k = 0; k < all.length; k++) {
          if (all[k].parentNode) all[k].parentNode.removeChild(all[k]);
        }
      }, 720);
    } else {
      var out = document.createElement('div');
      out.className = 'nr-pop nr-pop--small';
      out.style.left = cx + 'px';
      out.style.top = cy + 'px';
      out.style.setProperty('--nr-size', Math.max(38, Math.min(52, box.width * 1.3)) + 'px');
      out.innerHTML = iconOf(id);
      host.appendChild(out);
      setTimeout(function () { if (out.parentNode) out.parentNode.removeChild(out); }, 460);
    }

    /* 착 안착 — 버튼이 살짝 눌렸다 풀린다 */
    btn.classList.remove('is-land');
    void btn.offsetWidth;
    btn.classList.add('is-land');
    setTimeout(function () { btn.classList.remove('is-land'); }, 470);
  }
  function iconOf(id) {
    for (var i = 0; i < ITEMS.length; i++) if (ITEMS[i].id === id) return ITEMS[i].icon;
    return '';
  }

  /* ---------- 화면 ---------- */
  function blockHtml() {
    var btns = ITEMS.map(function (it) {
      var n = countOf(it.id);
      var on = isOn(it.id);
      return '<button class="nr-react-btn' + (on ? ' is-on' : '') + '" type="button" data-react="' + it.id + '"' +
        ' aria-pressed="' + (on ? 'true' : 'false') + '" aria-label="' + it.label + (on ? ' — 눌렀어요' : ' 반응 남기기') + '">' +
        '<span class="nr-react-ico" aria-hidden="true">' + it.icon + '</span>' +
        '<span class="nr-react-label">' + it.label + '</span>' +
        '<span class="nr-react-count' + (n ? '' : ' is-zero') + '">' + n + '</span>' +
        '</button>';
    }).join('');

    return '<p class="nr-react-title">이 글, 어떠셨나요?<span class="nr-react-title-sub">편하게 하나만 눌러 주셔도 큰 힘이 돼요</span></p>' +
      '<div class="nr-react-row" role="group" aria-label="독자 반응 4가지">' + btns + '</div>' +
      '<p class="nr-react-note">테스트 버전 · 지금은 이 기기에만 기록돼요</p>';
  }

  function render(host) {
    host.innerHTML = blockHtml();
  }

  function toggle(id) {
    var k = mineKey(id);
    if (state.mine[k]) delete state.mine[k]; else state.mine[k] = 1;
    writeState(state);
  }

  /* ---------- 상단 요약 배지 (본문 위 · 공유 버튼 같은 줄) ---------- */
  var sumBtn = null;
  var sumTimer = null;

  function summaryNames() {
    var parts = [];
    for (var i = 0; i < ITEMS.length; i++) {
      var n = countOf(ITEMS[i].id);
      if (n) parts.push(ITEMS[i].label + ' ' + n + '개');
    }
    return parts.join(', ');
  }

  /* 0개면 통째로 숨긴다 — 빈 자리가 삭막해 보이지 않게. 1개 이상만 미니 아이콘 + 숫자 알약으로 나란히. */
  function renderSummary(bumpId) {
    if (!sumBtn) return;
    var html = '';
    for (var i = 0; i < ITEMS.length; i++) {
      var it = ITEMS[i], n = countOf(it.id);
      if (!n) continue;
      html += '<span class="nr-react-sum-chip" data-chip="' + it.id + '">' +
        '<span class="nr-react-sum-ico" aria-hidden="true">' + MINI[it.id] + '</span>' +
        '<span class="nr-react-sum-num">' + n + '</span></span>';
    }
    sumBtn.innerHTML = html;
    sumBtn.hidden = !html;
    if (html) sumBtn.setAttribute('aria-label', '이 글 반응 요약 — ' + summaryNames() + '. 누르면 반응 버튼으로 이동');
    if (bumpId && html) {
      var chip = sumBtn.querySelector('[data-chip="' + bumpId + '"]');
      if (chip) {
        chip.classList.add('is-bump');
        clearTimeout(sumTimer);
        sumTimer = setTimeout(function () { chip.classList.remove('is-bump'); }, 380);
      }
    }
  }

  /* 배지를 탭하면 하단 반응 버튼 영역으로 부드럽게 이동 */
  function jumpToBlock(art) {
    var host = art.querySelector('.nr-react');
    if (!host) return;
    var sc = document.getElementById('readerScroll');
    if (sc && sc.contains(host)) {
      var top = host.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop - 16;
      sc.scrollTo({ top: Math.max(0, top), behavior: reduceMotion ? 'auto' : 'smooth' });
      return;
    }
    try { host.scrollIntoView({ block: 'center', behavior: reduceMotion ? 'auto' : 'smooth' }); }
    catch (e) { host.scrollIntoView(); }
  }

  function makeSummary(art) {
    var row = art.querySelector('.walk-head .walk-share-row--top') || art.querySelector('.walk-share-row--top');
    if (!row || row.querySelector('.nr-react-summary')) return;
    row.classList.add('nr-react-sum-row');
    sumBtn = document.createElement('button');
    sumBtn.type = 'button';
    sumBtn.className = 'nr-react-summary';
    sumBtn.hidden = true;
    row.appendChild(sumBtn);
    sumBtn.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      jumpToBlock(art);
    });
    renderSummary();
  }

  function insert(art) {
    if (!art || art.querySelector('.nr-react')) return;
    var host = document.createElement('section');
    host.className = 'nr-react';
    host.setAttribute('aria-label', '이 글에 반응 남기기');
    render(host);

    var anchor = art.querySelector('.walk-share-row--bottom');
    if (anchor && anchor.parentNode === art) art.insertBefore(host, anchor);
    else art.appendChild(host);

    makeSummary(art);

    host.addEventListener('click', function (e) {
      var btn = e.target.closest ? e.target.closest('.nr-react-btn') : null;
      if (!btn || !host.contains(btn)) return;
      var id = btn.getAttribute('data-react');
      if (!id) return;
      e.preventDefault();
      var wasOn = isOn(id);
      toggle(id);
      var on = isOn(id);
      pop(btn, id, on ? 'on' : 'off');
      btn.classList.toggle('is-on', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      var label = '';
      for (var i = 0; i < ITEMS.length; i++) if (ITEMS[i].id === id) label = ITEMS[i].label;
      btn.setAttribute('aria-label', label + (on ? ' — 눌렀어요' : ' 반응 남기기'));
      var num = btn.querySelector('.nr-react-count');
      if (num) {
        var n = countOf(id);
        num.textContent = String(n);
        num.classList.toggle('is-zero', !n);
      }
      /* 상단 요약 배지를 새로고침 없이 즉시 맞춘다 */
      renderSummary(id);
      /* 안 눌렀을 때만 짧은 진동(지원 기기) */
      if (on && !wasOn && navigator.vibrate) { try { navigator.vibrate(12); } catch (err) {} }
    });
  }

  function mount() {
    /* 5호 글 전용 — #walkArticle5 안에서만 만든다.
       대문처럼 5호가 숨어 있어 아직 열리지 않았으면, 그 글을 펼 때까지 아무것도 만들지 않는다. */
    var art = document.getElementById('walkArticle5');
    if (!art || art.getAttribute('data-article') !== 'walk5') return;

    if (!art.hidden) { insert(art); return; }
    if (typeof MutationObserver === 'undefined') return;
    var mo = new MutationObserver(function () {
      if (!art.hidden) { insert(art); mo.disconnect(); }
    });
    mo.observe(art, { attributes: true, attributeFilter: ['hidden'] });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mount);
  } else {
    mount();
  }
})();
