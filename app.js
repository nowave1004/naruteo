/* 나·루터 (NA+ROUTER) — app.js
 * 데이터: window.NARUTEO (data.js)
 * 저장: localStorage (글쓰기·댓글·공감) — Supabase 연동 시 store 부분만 교체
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

  var state = { tab: 'home', cat: '전체', region: '전체' };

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

  /* ---------- 탭 ---------- */
  function switchTab(tab, opts) {
    opts = opts || {};
    state.tab = tab;

    $$('.view').forEach(function (v) { v.hidden = v.dataset.view !== tab; });
    $$('.tabbar .tab').forEach(function (b) {
      var on = b.dataset.tab === tab;
      b.classList.toggle('is-active', on);
      if (on) { b.setAttribute('aria-current', 'page'); } else { b.removeAttribute('aria-current'); }
    });

    if (tab === 'board' && opts.filter) {
      state.cat = opts.filter;
      $$('#boardChips .chip').forEach(function (c) {
        var on = c.dataset.cat === state.cat;
        c.classList.toggle('is-active', on);
        c.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      renderBoard();
    }

    window.scrollTo({ top: 0, behavior: 'auto' });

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

  /* ---------- 모달 ---------- */
  var modal = null, modalBody = null, lastFocus = null;

  function openModal(html) {
    modal = $('#modal');
    modalBody = $('#modalBody');
    modalBody.innerHTML = html;
    lastFocus = document.activeElement;
    modal.hidden = false;
    document.body.style.overflow = 'hidden';
    var dialog = $('.modal-dialog', modal);
    dialog.scrollTop = 0;
    dialog.focus();
  }

  function closeModal() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    modalBody.innerHTML = '';
    document.body.style.overflow = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  /* ---------- 카드 상세 ---------- */
  function openCard(id) {
    var c = D.cards.filter(function (x) { return x.id === id; })[0];
    if (!c) return;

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
        cta = '<a class="btn-primary" href="' + esc(c.cta.url) + '" target="_blank" rel="noopener">' + esc(c.cta.label) + ' ↗</a>';
      } else {
        cta = '<button class="btn-primary" type="button" data-act="go" data-tab="' + esc(c.cta.tab) + '"' +
              (c.cta.filter ? ' data-filter="' + esc(c.cta.filter) + '"' : '') + '>' + esc(c.cta.label) + '</button>';
      }
    }

    openModal('' +
      '<p class="modal-tag">' + esc(c.tag) + '</p>' +
      '<h2 class="modal-title" id="modalTitle">' + esc(c.title) + '</h2>' +
      '<img class="detail-img" src="' + esc(c.img) + '" alt="">' +
      '<div>' + body + '</div>' +
      '<div class="modal-actions">' + cta + '<button class="btn-ghost" type="button" data-act="close-modal">닫기</button></div>');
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

  function openPost(id) {
    var p = findPost(id);
    if (!p) return;
    openModal(postHtml(p));
  }

  function refreshPost(id, focusComment) {
    var p = findPost(id);
    if (p && modal && !modal.hidden) {
      modalBody.innerHTML = postHtml(p);
      if (focusComment) {
        var input = $('.comment-form input', modalBody);
        if (input) { input.focus(); }
      }
    }
    renderBoard();
  }

  /* ---------- 글쓰기 ---------- */
  function openWrite(cat) {
    var cats = ['질문', '맛집', '장비', '알뜰신잡'];
    var pick = cats.indexOf(cat) !== -1 ? cat : '질문';
    var nick = store.get('naruteo.nick.v1', '');

    openModal('' +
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
      '<p class="form-note">지금은 이 브라우저(localStorage)에 저장됩니다. 서버 게시판으로 옮길 때 같은 화면·같은 저장 구조를 그대로 씁니다.</p>');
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

    closeModal();
    switchTab('board', { filter: cat });
    renderBoard();
    toast('글이 등록됐습니다');
  }

  /* ---------- 맛집 상세 ---------- */
  function openFood(id) {
    var f = D.food.filter(function (x) { return x.id === id; })[0];
    if (!f) return;
    openModal('' +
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
      '</div>');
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

  /* ---------- 이벤트 ---------- */
  function onAction(el) {
    var act = el.dataset.act;

    if (act === 'tab' || act === 'go') {
      if (el.tagName === 'A') return; /* 시뮬레이터 등 외부 링크는 그대로 */
      if (el.closest('#modal') && !$('#modal').hidden) closeModal();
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

    if (act === 'card') { openCard(el.dataset.id); return; }
    if (act === 'post') { openPost(el.dataset.id); return; }
    if (act === 'food') { openFood(el.dataset.id); return; }
    if (act === 'write') { openWrite(el.dataset.cat); return; }
    if (act === 'close-modal') { closeModal(); return; }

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
      if (kind === 'card') openCard(sid);
      else if (kind === 'post') openPost(sid);
      else if (kind === 'food') openFood(sid);
      else if (kind === 'guide') switchTab('guide', { step: sid });
      return;
    }
  }

  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-act]');
    if (!el) return;
    if (el.tagName === 'A' && el.dataset.act === 'tab') e.preventDefault();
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
      if (modal && !modal.hidden) { closeModal(); return; }
      if (!$('#searchResults').hidden) { clearSearch(); $('#searchInput').blur(); }
    }
    if (e.key === 'Enter' && document.activeElement && document.activeElement.id === 'searchInput') {
      var first = $('.sr-item', $('#searchResults'));
      if (first) { e.preventDefault(); first.click(); }
    }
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
    bindSearch();
    switchTab('home');
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
