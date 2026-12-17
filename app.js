/* 나·루터 (NA+ROUTER) — app.js
 * 데이터: window.NARUTEO (data.js)
 * 저장: localStorage (글쓰기·댓글·공감) — Supabase 연동 시 store 부분만 교체
 *
 * 화면 이동 규칙 (2026-12-17 갱신)
 *  1) 4개 탭은 하나의 가로 트랙(.views) — 손가락을 1:1로 따라 밀린다.
 *  2) 탭 전환·모달 열기·상세 읽기 뷰(#reader) 열기는 모두 history.pushState로 쌓는다.
 *  3) 폰 뒤로가기(popstate)는 **바로 직전 단계**로 되돌린다.
 *     (홈에서 1호 글을 열었으면 홈으로, 동네이야기에서 글을 열었으면 동네이야기로,
 *      탭을 넘겼으면 직전 탭으로 — state 그대로 다시 그리는 방식)
 *  4) 상단 `나·루터` 로고는 어느 상세·모달·탭에 있든 **홈 대문 1페이지 맨 위**로 보낸다.
 *     (data-act="home-top")
 *  5) 우리 콘텐츠는 data.js 의 숨은 표식 origin:'nr_core' 로만 구분한다 — 화면에 출력 금지.
 */
(function () {
  'use strict';

  var D = window.NARUTEO;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var KEYS = {
    posts: 'naruteo.posts.v1',
    likes: 'naruteo.likes.v1',
    comments: 'naruteo.comments.v1'
  };

  var store = {
    get: function (k, fb) {
      try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : fb; } catch (e) { return fb; }
    },
    set: function (k, v) {
      try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* 사생활 보호 모드 등 */ }
    }
  };

  var TABS = ['home', 'board', 'food', 'guide'];
  var state = { tab: 'home', cat: '전체', region: '전체' };
  var reader = null;          /* 상세 읽기 뷰(#reader) — 1호 동네 산책 전문 */
  var readerScroll = null;    /* 그 안의 스크롤 상자 */

  var restoring = false;      /* popstate 복원 중 — 중복 push 금지 */
  var suppressClick = false;  /* 스와이프 직후 따라오는 클릭 차단 */
  var drag = null;            /* 진행 중인 스와이프 제스처 */
  var track = null;           /* .views */
  var stage = null;           /* main.stage */
  var animTimer = null;       /* 스와이프 스냅 후 is-anim 해제 타이머 */

  /* 탭 공통 상단 미니 배너 — 배경(산·강·부두)은 고정, 뗏목+사공만 부두 쪽으로 점진 이동 */
  var raftBanner = null;      /* .raft-banner (트랙 밖 stage에 얹힌 배너) */
  var raftGroup = null;       /* .raft-group (뗏목+사공 그룹) */
  var bannerBusy = false;     /* syncBanner 재진입 방지 */
  var bannerWidth = -1;       /* 마지막으로 page-head 높이를 맞춘 stage 폭 */
  /* TABS 순서(home·board·food·guide)별 뗏목 translateX — SVG 사용자 단위(px)
     · 배너 창에 보이는 구간은 x 450~1200(부두 902~1055) — 부두와 겹치지 않고 바로 앞에 서는 값으로 맞춤 */
  var RAFT_STOPS = [0, 0, 140, 250];

  function userPosts() { return store.get(KEYS.posts, []); }
  function likedMap() { return store.get(KEYS.likes, {}); }
  function commentMap() { return store.get(KEYS.comments, {}); }

  function allPosts() {
    var mine = userPosts();
    var seeds = D.posts.slice();
    return mine.concat(seeds);
  }

  function findPost(id) {
    return allPosts().filter(function (p) { return p.id === id; })[0] || null;
  }

  function likeCount(p) {
    return (p.likes || 0) + (likedMap()[p.id] ? 1 : 0);
  }

  function commentsOf(p) {
    var extra = commentMap()[p.id] || [];
    return (p.comments || []).concat(extra);
  }

  /* ---------- 홈 ---------- */
  function renderFeed() {
    $('#feedGrid').innerHTML = D.cards.map(function (c) {
      return '' +
        '<button class="card" type="button" data-act="card" data-id="' + esc(c.id) + '">' +
          '<span class="card-img">' +
            '<img src="' + esc(c.img) + '" alt="" loading="lazy">' +
            '<span class="card-tag">' + esc(c.tag) + '</span>' +
          '</span>' +
          '<span class="card-body">' +
            '<span class="card-title">' + esc(c.title) + '</span>' +
            '<span class="card-excerpt">' + esc(c.excerpt) + '</span>' +
          '</span>' +
        '</button>';
    }).join('');
  }

  /* ---------- 동네이야기 ---------- */
  function renderBoard() {
    var list = allPosts().filter(function (p) {
      return state.cat === '전체' || p.cat === state.cat;
    });

    $('#boardCount').textContent = list.length + '개';
    $('#boardEmpty').hidden = list.length > 0;

    $('#boardList').innerHTML = list.map(function (p, i) {
      var meta = '' +
        '<span class="cat-tag">' + esc(p.cat) + '</span>' +
        '<span>' + esc(p.time) + '</span>' +
        '<span>' + esc(p.author) + '</span>' +
        (p.mine ? '<span class="badge-mine">내가 쓴 글</span>' : '') +
        (p.sample ? '<span class="badge-sample">샘플</span>' : '') +
        '<span>👍 ' + likeCount(p) + '</span>' +
        '<span>💬 ' + commentsOf(p).length + '</span>';
      return '' +
        '<li><button class="post-row" type="button" data-act="post" data-id="' + esc(p.id) + '">' +
          '<span class="rank">' + (i + 1) + '</span>' +
          '<span class="post-main">' +
            '<span class="post-title">' + esc(p.title) + '</span>' +
            '<span class="post-meta">' + meta + '</span>' +
          '</span>' +
          (p.img ? '<img class="post-thumb" src="' + esc(p.img) + '" alt="" loading="lazy">' : '') +
        '</button></li>';
    }).join('');
  }

  /* ---------- 맛집지도 ---------- */
  function renderFood() {
    var list = D.food.filter(function (f) {
      return state.region === '전체' || f.region === state.region;
    });
    $('#foodList').innerHTML = list.map(function (f) {
      return '' +
        '<li><button class="food-card" type="button" data-act="food" data-id="' + esc(f.id) + '">' +
          '<span class="food-top">' +
            '<span class="food-region">' + esc(f.region) + '</span>' +
            '<span class="wait">픽업 대기 <b>' + esc(f.wait) + '</b></span>' +
          '</span>' +
          '<span class="food-name">' + esc(f.name) + '</span>' +
          '<span class="food-kind">' + esc(f.kind) + ' · ' + esc(f.time) + '</span>' +
          '<span class="food-detail">' +
            '<span>픽업</span><span>' + esc(f.pickup) + '</span>' +
            '<span>주차</span><span>' + esc(f.parking) + '</span>' +
            '<span>추천</span><span>' + esc(f.menu) + '</span>' +
          '</span>' +
        '</button></li>';
    }).join('');
  }

  /* ---------- 준비가이드 ---------- */
  function renderGuide() {
    $('#guideList').innerHTML = D.guide.map(function (g) {
      return '' +
        '<li class="step" data-n="' + g.n + '">' +
          '<div class="step-head">' +
            '<span class="step-num">' + g.n + '</span>' +
            '<h2 class="step-title">' + esc(g.title) + '</h2>' +
          '</div>' +
          '<ul>' + g.bullets.map(function (b) { return '<li>' + esc(b) + '</li>'; }).join('') + '</ul>' +
          (g.tip ? '<p class="step-tip">' + esc(g.tip) + '</p>' : '') +
        '</li>';
    }).join('');

    $('#sourceList').innerHTML = D.sources.map(function (s) {
      return '<li><a href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.label) + '</a></li>';
    }).join('');
  }

  /* ================= 뷰 트랙 (1:1 물림 스와이프) ================= */

  function viewOf(tab) { return $('.view[data-view="' + tab + '"]'); }
  function tabIdx(tab) { var i = TABS.indexOf(tab); return i < 0 ? 0 : i; }

  /* ========== 탭 공통 미니 배너: 배경 고정 · 뗏목만 점진 이동 ========== */

  /* 연속 탭 위치(0=홈 … 3=준비가이드) → 뗏목 X좌표 (SVG 안에서는 CSS px = 사용자 단위) */
  function raftXAt(cont) {
    var i = Math.max(0, Math.min(RAFT_STOPS.length - 1, cont));
    var a = Math.floor(i);
    var b = Math.min(a + 1, RAFT_STOPS.length - 1);
    return RAFT_STOPS[a] + (RAFT_STOPS[b] - RAFT_STOPS[a]) * (i - a);
  }

  /* mode: 'animate'(기본, 0.5s 미끄러짐) | 'drag'(손가락 1:1) | 'instant'(첫 그리기) */
  function setRaft(cont, mode) {
    if (!raftBanner || !raftGroup) return;
    var c = Math.max(0, Math.min(TABS.length - 1, cont || 0));
    var x = raftXAt(c);

    if (mode === 'instant') {
      raftBanner.style.transition = 'none';
      raftGroup.style.transition = 'none';
    } else if (mode === 'drag') {
      raftBanner.classList.add('is-dragging');
    } else if (raftBanner.classList.contains('is-dragging')) {
      raftBanner.classList.remove('is-dragging');
      void raftBanner.offsetWidth;   /* transition 규칙을 먼저 확정한 뒤 이동 */
    }

    raftGroup.style.transform = 'translateX(' + x.toFixed(1) + 'px)';

    /* 홈 ↔ 동네이야기(c < 1): 배너는 트랙(.views) 밖 stage에 있으므로,
       동네이야기의 .banner-slot이 오른쪽에서 들어오고 나가는 만큼((1-c)×트랙폭) 오른쪽으로
       옮겨 슬롯을 1:1로 따라가게 한다. c ≥ 1(동네이야기·맛집지도·준비가이드)에서는
       translate3d(0,0,0)으로 제자리에 딱 고정 — 세 탭 사이 이동은 뗏목(.raft-group)만 움직인다. */
    var w = (track && track.clientWidth) || (stage && stage.clientWidth) || 0;
    var off = c < 1 ? (1 - c) * w : 0;
    raftBanner.style.transform = off > 0.05
      ? 'translate3d(' + off.toFixed(1) + 'px, 0, 0)'
      : 'translate3d(0, 0, 0)';

    /* 홈(c === 0)에서는 완전히 안 보이게 — 홈 화면을 덮지 않는다 */
    var visible = c > 0;
    raftBanner.style.opacity = visible ? '1' : '0';
    /* 배너는 보일 때만 눌리게 (바로가기 버튼은 헤더로 옮겨 배너에는 없다) */
    raftBanner.style.pointerEvents = visible ? '' : 'none';
    raftBanner.setAttribute('aria-hidden', visible ? 'false' : 'true');

    if (mode === 'instant') {
      void raftBanner.offsetWidth;
      raftBanner.style.transition = '';
      raftGroup.style.transition = '';
    }
  }

  /* 세 탭 page-head 높이를 같게 맞춰 자리(banner-slot)를 일직선으로 만들고,
     공통 배너를 그 자리에 얹는다. */
  function syncBanner(reset) {
    if (!raftBanner || !track || !stage || bannerBusy) return;
    bannerBusy = true;

    var heads = ['board', 'food', 'guide'].map(function (t) {
      var v = viewOf(t);
      return v ? $('.page-head', v) : null;
    }).filter(Boolean);

    /* 폭이 바뀌년(resize·회전·폰트 로드) 다시 재고, 탭 전환에는 재지 않고 값만 맞춘다 */
    if (reset || bannerWidth !== stage.clientWidth) {
      heads.forEach(function (h) { h.style.minHeight = ''; });
      bannerWidth = stage.clientWidth;
    }
    var tallest = heads.reduce(function (m, h) {
      return Math.max(m, Math.ceil(h.getBoundingClientRect().height));
    }, 0);
    heads.forEach(function (h) {
      if (h.style.minHeight !== tallest + 'px') h.style.minHeight = tallest + 'px';
    });

    var view = viewOf('board');
    var slot = view ? $('.banner-slot', view) : null;
    if (slot) {
      /* 보드 뷰는 스와이프 중 좌우로 밀려 있으므로 "뷰 안에서의 상대 위치"로 재고,
         세로는 트랙이 위아래로 움직이지 않으므로 stage 기준 그대로 쓴다. */
      var sr = stage.getBoundingClientRect();
      var vr = view.getBoundingClientRect();
      var r = slot.getBoundingClientRect();
      var padLeft = parseFloat(getComputedStyle(stage).paddingLeft) || 0;
      raftBanner.style.left = Math.round(padLeft + (r.left - vr.left)) + 'px';
      raftBanner.style.top = Math.round(r.top - sr.top) + 'px';
      raftBanner.style.width = Math.max(0, Math.round(r.width)) + 'px';
      raftBanner.style.height = Math.max(0, Math.round(r.height)) + 'px';
    }

    bannerBusy = false;
  }

  /* 트랙 이동값: -탭번호×100% + 손가락 dx */
  function trackX(idx, dx) {
    return 'translate3d(calc(' + (-idx * 100) + '% + ' + (dx || 0) + 'px), 0, 0)';
  }

  function activeHeight() {
    var v = viewOf(state.tab);
    return v ? Math.round(v.getBoundingClientRect().height) : 0;
  }

  function syncHeight(px) {
    if (!track) return;
    track.style.height = (px == null ? activeHeight() : Math.round(px)) + 'px';
  }

  /* 탭 상태를 화면에 반영 (히스토리·모달은 건드리지 않는다) */
  function setTabUI(tab, opts) {
    opts = opts || {};
    if (TABS.indexOf(tab) === -1) tab = 'home';
    state.tab = tab;

    $$('.view').forEach(function (v) {
      var on = v.dataset.view === tab;
      v.classList.toggle('is-active', on);
      v.setAttribute('aria-hidden', on ? 'false' : 'true');
      try { v.inert = !on; } catch (e) { /* 구형 브라우저 */ }
    });

    if (track) {
      var idx = tabIdx(tab);
      if (opts.animate) {
        /* 스와이프로 넘어온 경우 — 밀려 들어오는 트랙을 이어서 스냅 */
        track.classList.add('is-anim');
        clearTimeout(animTimer);
        animTimer = setTimeout(function () { track.classList.remove('is-anim'); }, 420);
        track.style.transform = trackX(idx, 0);
        syncHeight();
      } else {
        /* 탭바를 눌러 바로 오는 경우 — 애니메이션 없이 즉시 교체 */
        track.classList.add('is-instant');
        track.style.transform = trackX(idx, 0);
        syncHeight();
        void track.offsetHeight;
        track.classList.remove('is-instant');
      }
    }

    $$('.tabbar .tab').forEach(function (b) {
      var on = b.dataset.tab === tab;
      b.classList.toggle('is-active', on);
      if (on) { b.setAttribute('aria-current', 'page'); } else { b.removeAttribute('aria-current'); }
    });

    /* 뗏목+사공만 부두 쪽으로 — 스와이프 중이면 손가락을 1:1로 따라간다 */
    if (!bannerBusy) syncBanner();
    setRaft(tabIdx(tab), drag && drag.active ? 'drag' : 'animate');

    if (tab === 'board' && opts.filter) {
      state.cat = opts.filter;
      $$('#boardChips .chip').forEach(function (c) {
        var on = c.dataset.cat === state.cat;
        c.classList.toggle('is-active', on);
        c.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      renderBoard();
    }

    if (opts.keepScroll !== true) window.scrollTo({ top: 0, behavior: 'auto' });

    if (opts.step) {
      var el = $('.step[data-n="' + opts.step + '"]');
      if (el) {
        el.scrollIntoView({ block: 'center', behavior: 'smooth' });
        el.style.transition = 'box-shadow .3s';
        el.style.boxShadow = '0 0 0 3px rgba(217,78,65,.35)';
        setTimeout(function () { el.style.boxShadow = ''; }, 1400);
      }
    }
  }

  /* ================= 히스토리 (pushState / popstate) ================= */

  /* state 한 칸 = { t: 탭, m: 모달, v: 상세 뷰, y: 그 화면의 스크롤 위치 } */
  function pushHistory(next) {
    var cur = history.state;
    var obj = {
      naruteo: true,
      t: next.t || state.tab,
      m: next.m || null,
      v: next.v || null,
      y: typeof next.y === 'number' ? next.y : Math.round(window.scrollY)
    };

    var curOk = !!(cur && cur.naruteo);
    var curOverlay = curOk && (cur.m || cur.v);     /* 지금 모달·상세 위에 있음 */
    var nextOverlay = obj.m || obj.v;

    if (curOverlay && !nextOverlay) {
      /* 모달·상세에서 탭으로 나가는 이동은 한 칸에 합친다 (뒤로가기 한 번에 원래 탭) */
      history.replaceState(obj, '');
    } else if (curOk && !curOverlay && !nextOverlay && cur.t === obj.t) {
      history.replaceState(obj, '');
    } else {
      history.pushState(obj, '');
    }
  }

  /* 탭 이동 — 사용자가 부르는 유일한 창구 (새 탭은 맨 위에서 시작) */
  function switchTab(tab, opts) {
    opts = opts || {};
    if (TABS.indexOf(tab) === -1) tab = 'home';
    if (modalOpen()) closeModalUI();
    closeReaderUI();
    setTabUI(tab, opts);
    if (!restoring && opts.history !== false) pushHistory({ t: tab, m: null, v: null, y: 0 });
  }
  /* popstate는 "그 자리(state)를 그대로 그린다" — 되돌리기 횟수 계산 없음 */
  function applyHistory(st) {
    var ok = st && st.naruteo;
    var tab = ok && TABS.indexOf(st.t) !== -1 ? st.t : 'home';
    var m = ok ? st.m : null;
    var v = ok ? st.v : null;

    restoring = true;
    if (m) {
      if (!showModal(m, true)) closeModalUI();
    } else {
      closeModalUI();
    }
    if (v && v.kind === 'walk') {
      goWalk(v.id || 'walk1');
    } else {
      closeReaderUI();
    }
    setTabUI(tab, { keepScroll: true });
    restoring = false;

    /* 그 자리로 돌아오면 스크롤도 그 자리에 (상세 → 홈이면 읽던 대문 위치) */
    if (ok && typeof st.y === 'number') window.scrollTo({ top: st.y, behavior: 'auto' });
  }

  /* ================= 상세 읽기 뷰 (#reader) ================= */

  /* 편의 동네 산책·쉼표를 한 리더(#reader) 안에서 갈아 끼운다
     — walk1(덕계) / walk2(서창) / walk3(맥날 2층) / walk4(포항 불꽃) / walk5(진하 가출기) */
  var WALK_TAG = { walk1: '1호 동네 산책', walk2: '2호 동네 산책', walk3: '3호 동네 쉼표', walk4: '4호 다른 동네 나들이', walk5: '5호 진하 나들이' };
  var WALK_IDS = ['walk1', 'walk2', 'walk3', 'walk4', 'walk5'];
  var currentWalk = '';       /* 지금 리더에 열린 글 id — 해시·공유 링크용 */

  /* 각 글의 고유 주소 — https://narouter.kr/walk/1/ … /walk/5/
     2026-12-17: 크롤러·카톡 미리보기가 읽는 독립 정적 페이지로 옮겼다.
     (예전 #walk1~#walk5 해시 링크는 아래 init·hashchange 에서 이 주소로 넘긴다.) */
  function walkPath(id) {
    var m = /^walk([1-5])$/.exec(id || '');
    return '/walk/' + (m ? m[1] : '1') + '/';
  }
  function walkUrl(id) { return 'https://narouter.kr' + walkPath(id); }
  function goWalk(id) { location.href = walkPath(id); }

  function hashWalk() {
    var m = /^#(walk[1-5])$/.exec(location.hash || '');
    return m ? m[1] : '';
  }

  /* 지금 히스토리 칸의 주소만 바꾸고 (칸을 새로 쌓지 않는다) */
  function setHash(id) {
    var url = location.pathname + location.search + (id ? '#' + id : '');
    if (location.pathname + location.search + (location.hash || '') === url) return;
    try { history.replaceState(history.state, '', url); } catch (e) { /* 구형 브라우저 */ }
  }

  /* '다른 이야기 이어 보기' 카드 목록 — 각 글 맨 아래(공유 버튼 아래)에 지금 글만 밖고 쌓는다 */
  var WALK_CARDS = [
    { id: 'walk1', no: '1호 동네 산책', title: '차로만 지나치던 덕계 육교, 올라가 본 적 있으신가요?',
      thumb: 'assets/posts/deokgye-walk-1/overpass-blur.jpg' },
    { id: 'walk2', no: '2호 동네 산책', title: '까악~! 서창 길가 화단에서 움직이는 하얀 솜뭉치의 정체는?',
      thumb: 'assets/posts/seochang-rabbit-2/thumb-mystery.jpg' },
    { id: 'walk3', no: '3호 동네 쉼표', title: '덕계 평일 오후 2시, 2층 통창을 통째로 빌리는 법',
      thumb: 'assets/posts/deokgye-mcd-3/window-seat.jpg' },
    { id: 'walk4', no: '4호 다른 동네 나들이', title: '출장 숙박비 15만 원 ㄷㄷ… 그래도 인정한 포항의 밤',
      thumb: 'assets/posts/pohang-fireworks-4/thumb-homigot.jpg', low: true },
    { id: 'walk5', no: '5호 진하 나들이', title: '남편이 가출을 했어요.',
      thumb: 'assets/posts/jinha-walk-5/thumb-auto-tent.jpg' }
  ];

  function renderWalkMore() {
    $$('.walk-more-list').forEach(function (box) {
      var own = box.dataset.own;
      var idx = 0;
      WALK_CARDS.forEach(function (c, i) { if (c.id === own) idx = i; });
      /* 자기 다음 호부터 이어서 — 1호엔 2·3·4호, 3호엔 4·1·2호 */
      var order = WALK_CARDS.slice(idx + 1).concat(WALK_CARDS.slice(0, idx));
      box.innerHTML = order.map(function (c) {
        return '' +
          '<button class="walk-more-card" type="button" data-act="walk" data-post="' + esc(c.id) + '">' +
            '<img class="walk-more-thumb' + (c.low ? ' walk-more-thumb--low' : '') + '" src="' + esc(c.thumb) + '" alt="" loading="lazy" decoding="async">' +
            '<span class="walk-more-body">' +
              '<span class="walk-more-no">' + esc(c.no) + '</span>' +
              '<span class="walk-more-name">' + esc(c.title) + '</span>' +
            '</span>' +
          '</button>';
      }).join('');
    });
  }

  function showReader(postId, silent) {
    if (!reader) return false;
    /* 예전 호출(showReader(true))도 1호로 열리게 */
    if (typeof postId === 'boolean') { silent = postId; postId = 'walk1'; }
    var id = WALK_IDS.indexOf(postId) !== -1 ? postId : 'walk1';
    if (modalOpen()) closeModalUI();
    $$('.walk-article', reader).forEach(function (a) {
      a.hidden = a.dataset.article !== id;
    });
    var tag = $('#readerTag', reader);
    if (tag && WALK_TAG[id]) tag.textContent = WALK_TAG[id];
    currentWalk = id;
    reader.hidden = false;
    document.body.classList.add('reader-open');
    try { $('#app').inert = true; } catch (e) { /* 구형 브라우저 */ }
    try { $('.tabbar').inert = true; } catch (e) { /* 구형 브라우저 */ }
    if (readerScroll) readerScroll.scrollTop = 0;
    if (!silent && !restoring) {
      /* 열릴 때 반드시 히스토리를 한 칸 쌓는다 — 뒤로가기로 직전 단계 복귀 */
      pushHistory({ t: state.tab, v: { kind: 'walk', id: id }, y: Math.round(window.scrollY) });
    }
    /* 주소창도 그 글의 딥링크(#walkN)로 — 복사·즐겨찾기에 그대로 쓴다 */
    setHash(id);
    var back = $('.reader-back', reader);
    if (back && !silent) { try { back.focus({ preventScroll: true }); } catch (e) {} }
    return true;
  }

  function closeReaderUI() {
    if (!reader || reader.hidden) return;
    currentWalk = '';
    setHash('');
    reader.hidden = true;
    document.body.classList.remove('reader-open');
    try { $('#app').inert = false; } catch (e) {}
    try { $('.tabbar').inert = false; } catch (e) {}
  }

  /* 상단 로고 — 어디에 있든 홈 대문 1페이지 맨 위로 */
  function goHomeTop() {
    if (modalOpen()) closeModalUI();
    closeReaderUI();
    switchTab('home');
    clearSearch();
    window.scrollTo({ top: 0, behavior: 'auto' });
  }

  /* ---------- 검색 ---------- */
  function runSearch(raw) {
    var q = String(raw || '').trim().toLowerCase();
    var box = $('#searchResults');
    var input = $('#searchInput');

    if (!q) {
      box.hidden = true;
      input.setAttribute('aria-expanded', 'false');
      return [];
    }

    var hits = [];
    var hit = function (text) { return String(text).toLowerCase().indexOf(q) !== -1; };

    if (D.walk && hit(D.walk.title + ' ' + D.walk.sub + ' ' + D.walk.text)) {
      hits.push({ kind: 'walk', id: 'walk1', title: D.walk.title, meta: '1호 동네 산책 · 양산 덕계' });
    }
    if (D.walk2 && hit(D.walk2.title + ' ' + D.walk2.sub + ' ' + D.walk2.text)) {
      hits.push({ kind: 'walk', id: 'walk2', title: D.walk2.title, meta: '2호 동네 산책 · 양산 서창' });
    }
    if (D.walk3 && hit(D.walk3.title + ' ' + D.walk3.sub + ' ' + D.walk3.text)) {
      hits.push({ kind: 'walk', id: 'walk3', title: D.walk3.title, meta: '3호 동네 쉼표 · 양산 덕계' });
    }
    if (D.walk4 && hit(D.walk4.title + ' ' + D.walk4.sub + ' ' + D.walk4.text)) {
      hits.push({ kind: 'walk', id: 'walk4', title: D.walk4.title, meta: '4호 다른 동네 나들이 · 경북 포항' });
    }
    if (D.walk5 && hit(D.walk5.title + ' ' + D.walk5.sub + ' ' + D.walk5.text)) {
      hits.push({ kind: 'walk', id: 'walk5', title: D.walk5.title, meta: '5호 진하 나들이 · 울산 울주 진하' });
    }
    D.cards.forEach(function (c) {
      if (hit(c.title + ' ' + c.excerpt + ' ' + c.tag)) {
        hits.push({ kind: 'card', id: c.id, title: c.title, meta: '홈 · ' + c.tag });
      }
    });
    allPosts().forEach(function (p) {
      if (hit(p.title + ' ' + (p.body || []).join(' ') + ' ' + p.cat)) {
        hits.push({ kind: 'post', id: p.id, title: p.title, meta: '동네이야기 · ' + p.cat });
      }
    });
    D.food.forEach(function (f) {
      if (hit(f.name + ' ' + f.kind + ' ' + f.menu + ' ' + f.region)) {
        hits.push({ kind: 'food', id: f.id, title: f.name, meta: '맛집지도 · ' + f.region });
      }
    });
    D.guide.forEach(function (g) {
      if (hit(g.title + ' ' + g.bullets.join(' '))) {
        hits.push({ kind: 'guide', id: String(g.n), title: g.title, meta: '준비가이드 · ' + g.n + '단계' });
      }
    });

    hits = hits.slice(0, 12);

    box.innerHTML = hits.length
      ? hits.map(function (h) {
          return '<button type="button" class="sr-item" data-act="sr" data-kind="' + h.kind + '" data-id="' + esc(h.id) + '">' +
            '<span class="sr-title">' + esc(h.title) + '</span>' +
            '<span class="sr-meta">' + esc(h.meta) + '</span>' +
          '</button>';
        }).join('')
      : '<p class="sr-empty">“' + esc(raw) + '”에 맞는 글이 없습니다. 동네이야기에 물어보세요.</p>';

    box.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    return hits;
  }

  function clearSearch() {
    $('#searchInput').value = '';
    $('#searchResults').hidden = true;
    $('#searchInput').setAttribute('aria-expanded', 'false');
  }

  /* ================= 모달 ================= */
  var modal = null, modalBody = null, lastFocus = null;

  function modalOpen() { return !!(modal && !modal.hidden); }

  function paintModal(html, spec) {
    modal = $('#modal');
    modalBody = $('#modalBody');
    modalBody.innerHTML = html;
    lastFocus = document.activeElement;
    modal.hidden = false;
    document.body.classList.add('modal-open');
    document.body.style.overflow = 'hidden';
    var dialog = $('.modal-dialog', modal);
    dialog.scrollTop = 0;
    try { dialog.focus({ preventScroll: true }); } catch (e) { dialog.focus(); }
    return spec || null;
  }

  function closeModalUI() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    modalBody.innerHTML = '';
    document.body.classList.remove('modal-open');
    document.body.style.overflow = '';
    if (lastFocus && lastFocus.focus) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} }
  }

  /* 사용자가 닫기(✕·배경·닫기·Esc): 히스토리 한 칸을 되돌린다 */
  function requestCloseModal() {
    if (!modalOpen()) return;
    var cur = history.state;
    closeModalUI();
    if (cur && cur.naruteo && cur.m) history.back();
  }

  /* 모달 열기: spec = {kind, id, cat} */
  function showModal(spec, silent) {
    var html = specHtml(spec);
    if (!html) return false;
    paintModal(html, spec);
    if (!silent && !restoring) pushHistory({ t: state.tab, m: spec });
    return true;
  }

  function specHtml(spec) {
    if (!spec || !spec.kind) return null;
    if (spec.kind === 'card') {
      var c = D.cards.filter(function (x) { return x.id === spec.id; })[0];
      return c ? cardHtml(c) : null;
    }
    if (spec.kind === 'post') {
      var p = findPost(spec.id);
      return p ? postHtml(p) : null;
    }
    if (spec.kind === 'food') {
      var f = D.food.filter(function (x) { return x.id === spec.id; })[0];
      return f ? foodHtml(f) : null;
    }
    if (spec.kind === 'write') return writeHtml(spec.cat);
    if (spec.kind === 'shortcut') return shortcutHtml();
    return null;
  }

  /* ---------- 카드 상세 ---------- */
  function cardHtml(c) {
    var body = (c.detail || []).map(function (part) {
      if (part.h) {
        return '<h3>' + esc(part.h) + '</h3><ul>' +
          part.list.map(function (li) { return '<li>' + esc(li) + '</li>'; }).join('') + '</ul>';
      }
      return '<p>' + esc(part.p) + '</p>';
    }).join('');

    var cta = '';
    if (c.cta) {
      if (c.cta.url) {
        /* 우리가 만든 페이지(시뮬레이터)는 같은 탭으로 — 뒤로가기로 나·루터 복귀 */
        cta = '<a class="btn-primary" href="' + esc(c.cta.url) + '">' + esc(c.cta.label) + ' →</a>';
      } else {
        cta = '<button class="btn-primary" type="button" data-act="go" data-tab="' + esc(c.cta.tab) + '"' +
              (c.cta.filter ? ' data-filter="' + esc(c.cta.filter) + '"' : '') + '>' + esc(c.cta.label) + '</button>';
      }
    }

    return '' +
      '<p class="modal-tag">' + esc(c.tag) + '</p>' +
      '<h2 class="modal-title" id="modalTitle">' + esc(c.title) + '</h2>' +
      '<img class="detail-img" src="' + esc(c.img) + '" alt="">' +
      '<div>' + body + '</div>' +
      '<div class="modal-actions">' + cta + '<button class="btn-ghost" type="button" data-act="close-modal">닫기</button></div>';
  }

  /* ---------- 글 상세 + 댓글 ---------- */
  function postHtml(p) {
    var liked = !!likedMap()[p.id];
    var comments = commentsOf(p);
    var body = (p.body || []).map(function (t) { return '<p>' + esc(t) + '</p>'; }).join('');

    var commentHtml = comments.map(function (cm) {
      return '<li class="comment">' +
        '<div class="comment-top"><span class="comment-author">' + esc(cm.author) + '</span>' +
        '<span class="comment-time">' + esc(cm.time) + '</span></div>' +
        '<p class="comment-text">' + esc(cm.text) + '</p></li>';
    }).join('');

    var presetUser = store.get('naruteo.nick.v1', '');

    return '' +
      '<p class="modal-tag">' + esc(p.cat) + (p.sample ? ' · 샘플' : '') + '</p>' +
      '<h2 class="modal-title" id="modalTitle">' + esc(p.title) + '</h2>' +
      '<p class="modal-meta"><span>' + esc(p.author) + '</span><span>' + esc(p.time) + '</span></p>' +
      '<div class="post-detail">' + body + '</div>' +
      '<div class="like-row">' +
        '<button class="like-btn' + (liked ? ' is-on' : '') + '" type="button" data-act="like" data-id="' + esc(p.id) + '" aria-pressed="' + (liked ? 'true' : 'false') + '">' +
          '<span aria-hidden="true">👍</span> 공감 <span class="like-count">' + likeCount(p) + '</span>' +
        '</button>' +
        '<span class="comment-count">댓글 ' + comments.length + '개</span>' +
      '</div>' +
      '<h3 style="margin:16px 0 8px;font-size:13px">댓글</h3>' +
      '<ul class="comments">' + (commentHtml || '<li class="comment"><p class="comment-text">첫 댓글을 남겨 보세요.</p></li>') + '</ul>' +
      '<form class="comment-form" data-act="comment-form" data-id="' + esc(p.id) + '">' +
        '<input type="text" name="comment" maxlength="300" placeholder="' + (presetUser ? esc(presetUser) + '(으)로 남깁니다' : '댓글을 남겨 보세요 (비회원)') + '" aria-label="댓글 내용">' +
        '<button type="submit">등록</button>' +
      '</form>' +
      '<p class="form-note">지금은 이 브라우저에만 저장됩니다. 로그인·서버 저장(Supabase)은 다음 단계에서 붙입니다.</p>';
  }

  function refreshPost(id, focusComment) {
    var p = findPost(id);
    if (p && modalOpen()) {
      modalBody.innerHTML = postHtml(p);
      if (focusComment) {
        var input = $('.comment-form input', modalBody);
        if (input) { input.focus(); }
      }
    }
    renderBoard();
  }

  /* ---------- 글쓰기 ---------- */
  function writeHtml(cat) {
    var cats = ['질문', '맛집', '장비', '알뜰신잡'];
    var pick = cats.indexOf(cat) !== -1 ? cat : '질문';
    var nick = store.get('naruteo.nick.v1', '');

    return '' +
      '<p class="modal-tag">글쓰기</p>' +
      '<h2 class="modal-title" id="modalTitle">동네에 글 남기기</h2>' +
      '<p class="form-note" style="margin:-6px 0 14px">광고·욕설·타인 명의 권유 글은 지웁니다. 실제로 겪은 것만 적어 주세요.</p>' +
      '<form id="writeForm">' +
        '<div class="field"><label for="wCat">갈래</label>' +
          '<select id="wCat" name="cat">' + cats.map(function (c) {
            return '<option value="' + c + '"' + (c === pick ? ' selected' : '') + '>' + c + '</option>';
          }).join('') + '</select></div>' +
        '<div class="field"><label for="wNick">닉네임</label>' +
          '<input id="wNick" name="nick" type="text" maxlength="20" value="' + esc(nick) + '" placeholder="예: 덕계동 라이더">' +
        '</div>' +
        '<div class="field"><label for="wTitle">제목</label>' +
          '<input id="wTitle" name="title" type="text" maxlength="80" placeholder="궁금한 것 한 줄로" required>' +
        '</div>' +
        '<div class="field"><label for="wBody">내용</label>' +
          '<textarea id="wBody" name="body" maxlength="2000" placeholder="상황과 질문을 적어 주세요. 답이 빨리 붙습니다." required></textarea>' +
        '</div>' +
        '<div class="form-actions">' +
          '<button class="btn-coral" type="submit">등록하기</button>' +
          '<button class="btn-ghost" type="button" data-act="close-modal">취소</button>' +
        '</div>' +
      '</form>' +
      '<p class="form-note">지금은 이 브라우저(localStorage)에 저장됩니다. 서버 게시판으로 옮길 때 같은 화면·같은 저장 구조를 그대로 씁니다.</p>';
  }

  function submitWrite(form) {
    var cat = form.cat.value;
    var nick = (form.nick.value || '').trim() || '나';
    var title = (form.title.value || '').trim();
    var body = (form.body.value || '').trim();

    if (title.length < 2) { toast('제목을 두 글자 이상 적어 주세요'); form.title.focus(); return; }
    if (body.length < 5) { toast('내용을 조금 더 적어 주세요'); form.body.focus(); return; }

    var post = {
      id: 'u' + Date.now(),
      cat: cat,
      title: title,
      body: body.split(/\n{2,}/).map(function (s) { return s.trim(); }).filter(Boolean),
      author: nick,
      time: '방금 전',
      likes: 0,
      comments: [],
      mine: true,
      at: Date.now()
    };

    var posts = userPosts();
    posts.unshift(post);
    store.set(KEYS.posts, posts);
    store.set('naruteo.nick.v1', nick);

    switchTab('board', { filter: cat });
    renderBoard();
    toast('글이 등록됐습니다');
  }

  /* ---------- 맛집 상세 ---------- */
  function foodHtml(f) {
    return '' +
      '<p class="modal-tag">맛집지도 · ' + esc(f.region) + '</p>' +
      '<h2 class="modal-title" id="modalTitle">' + esc(f.name) + '</h2>' +
      '<p class="modal-meta"><span>' + esc(f.kind) + '</span><span>' + esc(f.time) + '</span><span>픽업 대기 ' + esc(f.wait) + '</span></p>' +
      '<div class="food-detail" style="margin-top:6px">' +
        '<dt>픽업 동선</dt><dd>' + esc(f.pickup) + '</dd>' +
        '<dt>주차·정차</dt><dd>' + esc(f.parking) + '</dd>' +
        '<dt>추천 메뉴</dt><dd>' + esc(f.menu) + '</dd>' +
      '</div>' +
      '<p class="form-note" style="margin-top:14px">아직 운영자 초안(샘플)입니다. 다녀 보셨다면 실제 이름·대기 시간을 알려 주세요. 맛집지도에 정식으로 올립니다.</p>' +
      '<div class="modal-actions">' +
        '<button class="btn-primary" type="button" data-act="write" data-cat="맛집">이 집 정보 알려주기</button>' +
        '<button class="btn-ghost" type="button" data-act="close-modal">닫기</button>' +
      '</div>';
  }

  /* ---------- 바탕화면 바로가기 안내 (앱 설치 경고창 없이) ---------- */
  function shortcutHtml() {
    var url = 'https://narouter.kr/';
    return '' +
      '<p class="modal-tag">바탕화면 바로가기</p>' +
      '<h2 class="modal-title" id="modalTitle">앱 설치 없이, 바로가기만</h2>' +
      '<p class="sc-lead">앱 설치 경고창 없이 <strong>바탕화면 바로가기</strong>만 만들 수 있어요. 홈 화면에 아이콘 하나가 생기고, 누르면 나·루터가 바로 열립니다.</p>' +
      '<ul class="sc-steps">' +
        '<li><span class="sc-os">안드로이드 · 크롬</span><span class="sc-flow">우측 위 <b>⋮</b> → <b>홈 화면에 추가</b> → <b>바로가기 만들기</b></span></li>' +
        '<li><span class="sc-os">삼성 인터넷</span><span class="sc-flow">우측 아래 <b>≡</b> → <b>현재 페이지 추가</b> → <b>홈 화면</b></span></li>' +
        '<li><span class="sc-os">아이폰 · Safari</span><span class="sc-flow">아래 <b>공유(□↑)</b> → <b>홈 화면에 추가</b></span></li>' +
        '<li><span class="sc-os">PC · 크롬 / 엣지</span><span class="sc-flow">우측 위 <b>⋮</b> → <b>전송, 저장 및 공유</b> → <b>바로가기 만들기</b><br>단축키는 <b>Ctrl+D</b></span></li>' +
      '</ul>' +
      '<div class="sc-copy">' +
        '<button class="btn-coral" type="button" data-act="copy-url">주소 복사 (' + url + ')</button>' +
        '<button class="btn-ghost" type="button" data-act="close-modal">닫기</button>' +
      '</div>' +
      '<p class="form-note">설치형 앱이 아니라서 “앱 검사 권장” 같은 경고창은 뜨지 않습니다. 브라우저가 바로가기만 만들어 줍니다.</p>';
  }

  /* ---------- 이 글 공유하기 (링크 복사 + 토스트) ---------- */
  function copyWalkLink(id) {
    if (WALK_IDS.indexOf(id) === -1) id = currentWalk || 'walk1';
    var url = walkUrl(id);
    var ok = function () {
      toast('글 주소를 복사했어요! 카톡이나 카페에 바로 붙여넣으세요.');
    };
    var fail = function () {
      toast('주소 자동 복사가 안 됐어요 — 주소창의 링크를 길게 눌러 복사해 주세요');
    };

    /* PC·모바일 공통으로 "클립보드 복사 + 토스트"가 확실히 동작하게
       (모바일 공유 시트는 브라우저마다 달라 쓰지 않는다) */
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(ok, function () {
        if (legacyCopy(url)) ok(); else fail();
      });
      return;
    }
    if (legacyCopy(url)) ok(); else fail();
  }

  function copyShortcutUrl() {
    var url = 'https://narouter.kr/';
    var ok = function () { toast('주소를 복사했어요 — narouter.kr'); };
    var fail = function () { toast('주소창의 주소를 길게 눌러 복사해 주세요'); };

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(ok, function () { if (legacyCopy(url)) ok(); else fail(); });
      return;
    }
    if (legacyCopy(url)) ok(); else fail();
  }

  function legacyCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      document.body.appendChild(ta);
      ta.select();
      var done = document.execCommand('copy');
      document.body.removeChild(ta);
      return done;
    } catch (e) { return false; }
  }

  /* ---------- 토스트 ---------- */
  var toastTimer = null;
  function toast(msg) {
    var t = $('#toast');
    t.textContent = msg;
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.hidden = true; }, 2200);
  }

  /* ================= 1:1 물림 스와이프 제스처 ================= */

  function beginDrag(e) {
    var idx = tabIdx(state.tab);
    var h = 0;
    [idx - 1, idx, idx + 1].forEach(function (i) {
      var v = TABS[i] ? viewOf(TABS[i]) : null;
      if (v) h = Math.max(h, Math.round(v.getBoundingClientRect().height));
    });
    drag.active = true;
    drag.pid = e.pointerId;
    track.style.transition = 'none';
    track.classList.add('is-dragging');
    syncHeight(h);
    /* 포인터 캡처는 쓰지 않는다 — 삼성 인터넷 등 모바일 브라우저에서 pointercancel을 유발 */
  }

  function onPointerDown(e) {
    if (modalOpen()) return;
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    if (e.target.closest('input, textarea, select, option, [contenteditable=""], [contenteditable="true"]')) return;
    /* 영상은 재생·탐색(스크러버 드래그)을 가로 스와이프로 가로채지 않는다 */
    if (e.target.closest('video')) return;

    drag = {
      x0: e.clientX, y0: e.clientY, dx: 0, active: false,
      v: 0, lx: e.clientX, lt: (window.performance || Date).now(), pid: e.pointerId
    };
  }

  function onPointerMove(e) {
    if (!drag || e.pointerId !== drag.pid) return;

    var dx = e.clientX - drag.x0;
    var dy = e.clientY - drag.y0;

    if (!drag.active) {
      /* 세로 스크롤이 우세하면 가로 스와이프 포기 */
      if (Math.abs(dy) > 9 && Math.abs(dy) >= Math.abs(dx)) { drag = null; return; }
      if (Math.abs(dx) < 9 || Math.abs(dx) <= Math.abs(dy)) return;
      beginDrag(e);
    }

    var now = (window.performance || Date).now();
    var dt = now - drag.lt;
    if (dt > 0) { drag.v = (e.clientX - drag.lx) / dt; drag.lx = e.clientX; drag.lt = now; }

    var idx = tabIdx(state.tab);
    var d = dx;
    /* 양 끝에서는 고무줄 저항 */
    if ((idx === 0 && d > 0) || (idx === TABS.length - 1 && d < 0)) d *= 0.3;

    drag.dx = d;
    track.style.transform = trackX(idx, d);

    /* 뗏목도 손가락 1:1로 — 탭 사이를 지나는 만큼 뗏목이 미끄러진다 */
    setRaft(idx - d / (track.clientWidth || 1), 'drag');
  }

  function onPointerEnd(e) {
    if (!drag || (e && e.pointerId != null && e.pointerId !== drag.pid)) return;

    var d = drag;
    drag = null;
    if (!d.active) return;

    var idx = tabIdx(state.tab);
    var w = track.clientWidth || 1;
    var dist = Math.abs(d.dx);
    var flick = Math.abs(d.v) > 0.28 && dist > 20;
    var dir = d.dx < 0 ? 1 : -1;
    var target = idx + dir;
    var canGo = target >= 0 && target < TABS.length;
    var commit = canGo && (dist > Math.min(72, w * 0.16) || flick);
    /* pointercancel이어도 drag.active 상태에서 충분히 밀렸거나 속도 방향이 잡혔으면
       위 판정대로 넘기고, 아예 취소된 경우엔 아래 else에서 부드럽게 스냅 복귀한다 */

    track.classList.remove('is-dragging');
    track.style.transition = '';

    if (dist > 6) {
      suppressClick = true;
      setTimeout(function () { suppressClick = false; }, 500);
    }

    if (commit) {
      switchTab(TABS[target], { animate: true });
    } else {
      track.classList.add('is-anim');
      clearTimeout(animTimer);
      animTimer = setTimeout(function () { track.classList.remove('is-anim'); }, 420);
      syncHeight();
      track.style.transform = trackX(idx, 0);
      setRaft(idx, 'animate');
    }
  }

  function bindSwipe() {
    stage = $('#app');
    track = $('#views');
    if (!stage || !track) return;

    stage.addEventListener('pointerdown', onPointerDown);
    /* 가로 스와이프가 잠긴 뒤에는 브라우저가 스크롤·뒤로가기로 제스처를 뺏지 못하게 보호 (세로 스크롤일 땐 drag.active === false) */
    stage.addEventListener('touchmove', function (e) {
      if (drag && drag.active && e.cancelable) e.preventDefault();
    }, { passive: false });
    window.addEventListener('pointermove', onPointerMove, { passive: true });
    window.addEventListener('pointerup', onPointerEnd);
    window.addEventListener('pointercancel', onPointerEnd);
    stage.addEventListener('dragstart', function (e) { if (drag && drag.active) e.preventDefault(); });

    /* 스와이프 직후 카드/버튼 클릭이 따라 붙지 않게 */
    document.addEventListener('click', function (e) {
      if (!suppressClick) return;
      suppressClick = false;
      e.preventDefault();
      e.stopPropagation();
    }, true);

    /* 뷰 높이가 바뀌면(렌더·이미지 로드·회전) 트랙 높이·배너 자리를 다시 맞춘다 */
    var reflow = function () {
      if (drag && drag.active) return;
      syncBanner(true);
      syncHeight();
    };
    if (window.ResizeObserver) {
      var ro = new ResizeObserver(reflow);
      $$('.view').forEach(function (v) { ro.observe(v); });
    }
    window.addEventListener('resize', reflow);
    window.addEventListener('orientationchange', function () { setTimeout(reflow, 250); });
    if (document.fonts && document.fonts.ready) { document.fonts.ready.then(reflow); }
    window.addEventListener('load', reflow);
  }

  /* ---------- 이벤트 ---------- */
  function onAction(el) {
    var act = el.dataset.act;

    if (act === 'tab' || act === 'go') {
      if (el.tagName === 'A') return; /* 시뮬레이터 등 실제 링크는 그대로 이동 */
      switchTab(el.dataset.tab, { filter: el.dataset.filter });
      clearSearch();
      return;
    }

    if (act === 'chip') {
      state.cat = el.dataset.cat;
      $$('#boardChips .chip').forEach(function (c) {
        var on = c === el;
        c.classList.toggle('is-active', on);
        c.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      renderBoard();
      return;
    }

    if (act === 'region') {
      state.region = el.dataset.region;
      $$('#foodChips .chip').forEach(function (c) {
        var on = c === el;
        c.classList.toggle('is-active', on);
        c.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      renderFood();
      return;
    }

    if (act === 'card') { showModal({ kind: 'card', id: el.dataset.id }); return; }
    if (act === 'walk') { goWalk(el.dataset.post); return; }
    if (act === 'reader-back') {
      var hs = history.state;
      if (hs && hs.naruteo && hs.v) history.back();   /* 폰 뒤로가기와 같은 한 칸 */
      else closeReaderUI();
      return;
    }
    if (act === 'walk-top') { scrollReaderTop(); return; }
    if (act === 'home-top') { goHomeTop(); return; }
    if (act === 'post') { showModal({ kind: 'post', id: el.dataset.id }); return; }
    if (act === 'food') { showModal({ kind: 'food', id: el.dataset.id }); return; }
    if (act === 'write') { showModal({ kind: 'write', cat: el.dataset.cat }); return; }
    if (act === 'close-modal') { requestCloseModal(); return; }
    if (act === 'shortcut') { showModal({ kind: 'shortcut' }); return; }
    if (act === 'copy-url') { copyShortcutUrl(); return; }
    if (act === 'share') { copyWalkLink(el.dataset.post || currentWalk); return; }

    if (act === 'like') {
      var id = el.dataset.id;
      var likes = likedMap();
      if (likes[id]) { delete likes[id]; } else { likes[id] = true; }
      store.set(KEYS.likes, likes);
      refreshPost(id);
      return;
    }

    if (act === 'sr') {
      var kind = el.dataset.kind, sid = el.dataset.id;
      clearSearch();
      if (kind === 'card') showModal({ kind: 'card', id: sid });
      else if (kind === 'post') showModal({ kind: 'post', id: sid });
      else if (kind === 'food') showModal({ kind: 'food', id: sid });
      else if (kind === 'guide') switchTab('guide', { step: sid });
      else if (kind === 'walk') goWalk(sid);
      return;
    }
  }

  /* 상세 읽기 뷰 안에서 글 처음으로 — 창이 아니라 리더 스크롤 상자를 움직인다 */
  function scrollReaderTop() {
    if (!readerScroll) return;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    readerScroll.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  }

  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-act]');
    if (!el) return;
    if (el.tagName === 'A' && el.getAttribute('href') === '#') e.preventDefault();
    onAction(el);
  });

  document.addEventListener('submit', function (e) {
    var form = e.target;

    if (form.id === 'writeForm') {
      e.preventDefault();
      submitWrite(form);
      return;
    }

    if (form.dataset.act === 'comment-form') {
      e.preventDefault();
      var id = form.dataset.id;
      var input = form.querySelector('input[name="comment"]');
      var text = (input.value || '').trim();
      if (!text) { input.focus(); return; }
      var map = commentMap();
      map[id] = map[id] || [];
      map[id].push({ author: store.get('naruteo.nick.v1', '') || '나', text: text, time: '방금 전' });
      store.set(KEYS.comments, map);
      refreshPost(id, true);
      return;
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      if (modalOpen()) { requestCloseModal(); return; }
      if (!$('#searchResults').hidden) { clearSearch(); $('#searchInput').blur(); }
    }
    if (e.key === 'Enter' && document.activeElement && document.activeElement.id === 'searchInput') {
      var first = $('.sr-item', $('#searchResults'));
      if (first) { e.preventDefault(); first.click(); }
    }
  });

  window.addEventListener('popstate', function (e) { applyHistory(e.state); });

  /* 페이지가 열린 채로 공유 링크를 붙여넣어 해시만 바뀌는 경우
     — 뒤로/앞으로로 해시가 바뀈으면 그 칸(state)을 그대로 그리고, 새 링크면 한 칸 쌓는다 */
  window.addEventListener('hashchange', function () {
    if (restoring) return;
    var id = hashWalk();
    if (!id) return;
    goWalk(id);   /* 예전 #walkN 링크 → /walk/N/ 정적 페이지 */
  });

  var inputEl = null;
  function bindSearch() {
    inputEl = $('#searchInput');
    inputEl.addEventListener('input', function () { runSearch(inputEl.value); });
    inputEl.addEventListener('focus', function () {
      if (inputEl.value.trim()) runSearch(inputEl.value);
    });
    $('#searchBtn').addEventListener('click', function () {
      var hits = runSearch(inputEl.value);
      if (hits.length === 1) { $('.sr-item', $('#searchResults')).click(); }
    });
    document.addEventListener('click', function (e) {
      if (!e.target.closest('.search-box')) {
        $('#searchResults').hidden = true;
        $('#searchInput').setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* ---------- 시작 ---------- */
  function init() {
    renderFeed();
    renderBoard();
    renderFood();
    renderGuide();
    renderWalkMore();

    raftBanner = $('#raftBanner');
    raftGroup = raftBanner ? $('.raft-group', raftBanner) : null;
    reader = $('#reader');
    readerScroll = $('#readerScroll');

    bindSearch();
    bindSwipe();

    /* 첫 진입: 현재 자리를 히스토리에 새겨 두고(뒤로가기 기준점) 홈을 그린다 */
    history.replaceState({ naruteo: true, t: 'home', m: null, v: null, y: 0 }, '');
    setTabUI('home');
    syncHeight();
    syncBanner(true);
    setRaft(0, 'instant');

    /* 공유 링크(narouter.kr/#walk1~#walk5)로 들어오면 그 글을 바로 연다 */
    var deep = hashWalk();
    if (deep) {
      /* 예전 #walkN 공유 링크 → 글 고유 주소(/walk/N/)로 그대로 넘긴다 */
      location.replace(walkPath(deep));
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
