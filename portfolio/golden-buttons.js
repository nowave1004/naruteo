/* 나·루터 황금 단추 V2 반응 바 — /portfolio/1~8/ 글 하단 공통 (2026-12-22 · Supabase 실시간 연동)
   · 3종: like(좋아요) / empathy(공감해요) / followup(후속 기사 원해요!)
   · 미선택 문구 '눌러보세요.' / 선택 문구: 좋아요 감사합니다. · 공감해 주셔서 감사합니다. · 후속 기사, 꼭 챙겨 볼게요.
   · 내 선택 여부만 이 기기의 localStorage 키 narutr:reaction:v2:<postId>:<kind> (값 '1' = 선택됨)에 기억한다.
   · 전체 숫자(count)는 Supabase public.narutr_reactions 를 실시간 조회해 표시하고,
     누를 때마다 원자적 RPC narutr_reaction_toggle(+1 / -1)가 돌려준 새 count 로 확정한다.
       · 읽기: GET  /rest/v1/narutr_reactions?post_id=eq.<postId>&select=kind,count
       · 증감: POST /rest/v1/rpc/narutr_reaction_toggle  { p_post_id, p_kind, p_delta: 1|-1 } → 새 count(정수, >= 0)
     · 페이지 진입 조회가 실패하면 콘솔 에러 없이 localStorage 값으로 조용히 폴백.
     · 클릭 후 RPC 가 실패하면 숫자·선택 상태를 안전하게 원복하고 반응 바 아래 안내 문구로 조용히 알린다.
     · 같은 버튼에 요청이 진행 중일 때(inFlight)는 중복 클릭을 무시한다(연타 방지).
   · 효과음: 기본 켜짐(수동 끄기 토글 유지). 저장된 값이 없으면 ON, '효과음 켜기' 토글을 끄면 '0' 저장으로 OFF 유지 · 켜면 '1' 저장.
       · 선택 시 해당 WAV 1개 재생, 취소 시 무음. 모바일 자동재생 거부(play() reject)는 조용히 삼킨다.
       · 토글 상태 저장 키: narutr:reaction:v2:sound (값 '0' = 꺼짐 · 그 밖/없음 = 켜짐)
       · 이전 소리는 pause() + currentTime = 0 으로 끊어 중첩 재생 방지.
   · 475ms 3D 전진+반동(쑤욱 확정안) / 해제 230ms / prefers-reduced-motion 존중. */
(function () {
  'use strict';

  var BASE = '/portfolio/assets/golden-buttons/';
  var SOUND_KEY = 'narutr:reaction:v2:sound';

  /* Supabase 프로젝트 — publishable(anon) key 는 브라우저에 내려도 되는 공개 키.
     테이블은 RLS 로 공개 SELECT 만 허용하고, 변경은 RPC(narutr_reaction_toggle)로만 된다.
     (키 원문·SQL 은 documents/narutr-reactions-setup.sql · README 6장 참고) */
  var SB_URL = 'https://sluupjpyaacppgukrkpu.supabase.co';
  var SB_KEY = 'sb_publishable_EVuI8Kmhkp7h9r32se4mgw_QvN_7_hv';
  var REQ_TIMEOUT_MS = 8000;

  var NOTE_DEFAULT = '모두의 응원이 실시간으로 모여요.';
  var NOTE_ERROR = '지금은 연결이 잠시 느려요. 잠시 후 다시 눌러 주세요.';

  var KINDS = {
    like: { off: '눌러보세요.', thanks: '좋아요 감사합니다.', sound: 'like-tok.wav' },
    empathy: { off: '눌러보세요.', thanks: '공감해 주셔서 감사합니다.', sound: 'empathy-ttiring.wav' },
    followup: { off: '눌러보세요.', thanks: '후속 기사, 꼭 챙겨 볼게요.', sound: 'followup-ppyorong.wav' }
  };

  function ownKey(postId, kind) {
    return 'narutr:reaction:v2:' + postId + ':' + kind;
  }
  function readOwn(postId, kind) {
    try { return localStorage.getItem(ownKey(postId, kind)) === '1'; } catch (e) { return false; }
  }
  function writeOwn(postId, kind, on) {
    try {
      if (on) localStorage.setItem(ownKey(postId, kind), '1');
      else localStorage.removeItem(ownKey(postId, kind));
    } catch (e) {}
  }

  /* ===== Supabase 실시간 반응 어댑터 =====
     · readCounts(postId) → Promise<{ like, empathy, followup }>  전체 숫자(서버 집계)
     · toggle(postId, kind, delta) → Promise<number>  서버가 돌려준 새 count(+1 / -1)
     · 실패는 모두 reject 로 넘겨 화면 쪽에서 조용히 폴백·원복한다(콘솔 에러 없음). */
  function sbHeaders(json) {
    var h = { apikey: SB_KEY, Authorization: 'Bearer ' + SB_KEY, Accept: 'application/json' };
    if (json) h['Content-Type'] = 'application/json';
    return h;
  }

  function sbFetch(url, options) {
    return new Promise(function (resolve, reject) {
      var ctrl = null;
      var timer = null;
      try { if (typeof AbortController === 'function') ctrl = new AbortController(); } catch (e) {}
      function clearTimer() {
        if (timer) { clearTimeout(timer); timer = null; }
      }
      if (ctrl) {
        timer = setTimeout(function () {
          timer = null;
          try { ctrl.abort(); } catch (e) {}
        }, REQ_TIMEOUT_MS);
      }
      try {
        fetch(url, {
          method: (options && options.method) || 'GET',
          headers: (options && options.headers) || sbHeaders(false),
          body: (options && options.body) || undefined,
          cache: 'no-store',
          signal: ctrl ? ctrl.signal : undefined
        }).then(function (res) {
          clearTimer();
          if (!res.ok) { reject(new Error('HTTP ' + res.status)); return; }
          res.json().then(resolve, reject);
        }, function (err) {
          clearTimer();
          reject(err);
        });
      } catch (err) {
        clearTimer();
        reject(err);
      }
    });
  }

  var ReactionAdapter = {
    /* 글 하나의 3종 전체 숫자: { like, empathy, followup } — 서버에 행이 없는 종류는 0 */
    readCounts: function (postId) {
      var url = SB_URL + '/rest/v1/narutr_reactions?post_id=eq.' + encodeURIComponent(postId) + '&select=kind,count';
      return sbFetch(url).then(function (rows) {
        var out = { like: 0, empathy: 0, followup: 0 };
        if (Array.isArray(rows)) {
          rows.forEach(function (r) {
            if (!r || typeof r.kind !== 'string' || !Object.prototype.hasOwnProperty.call(out, r.kind)) return;
            var n = parseInt(r.count, 10);
            out[r.kind] = (isFinite(n) && n > 0) ? n : 0;
          });
        }
        return out;
      });
    },
    /* 증감(+1 / -1) → 서버가 돌려준 새 count(정수, >= 0) */
    toggle: function (postId, kind, delta) {
      return sbFetch(SB_URL + '/rest/v1/rpc/narutr_reaction_toggle', {
        method: 'POST',
        headers: sbHeaders(true),
        body: JSON.stringify({ p_post_id: postId, p_kind: kind, p_delta: delta })
      }).then(function (value) {
        var n = parseInt(value, 10);
        if (!isFinite(n) || n < 0) throw new Error('invalid count');
        return n;
      });
    }
  };

  function getSoundPref() {
    // 기본 켜짐: 저장된 값이 없거나 '1' 이면 ON, 명시적으로 끈 '0' 일 때만 OFF.
    try { return localStorage.getItem(SOUND_KEY) !== '0'; } catch (e) { return true; }
  }
  function setSoundPref(on) {
    try { localStorage.setItem(SOUND_KEY, on ? '1' : '0'); } catch (e) {}
  }

  var playing = null;
  function stopSound() {
    if (playing) {
      try { playing.pause(); playing.currentTime = 0; } catch (e) {}
      playing = null;
    }
  }
  function playSound(kind, enabled) {
    if (!enabled) return;
    var file = KINDS[kind] && KINDS[kind].sound;
    if (!file) return;
    stopSound();   // 이전 소리와 중첩 방지
    try {
      var audio = new Audio(BASE + 'sounds/' + file);
      audio.volume = 0.65;
      playing = audio;
      var p = audio.play();
      if (p && typeof p.catch === 'function') p.catch(function () {});
    } catch (e) {}
  }

  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function render(card, state) {
    var kind = card.getAttribute('data-kind');
    var spec = KINDS[kind];
    if (!spec) return;
    var icon = card.querySelector('.gb-icon');
    var count = card.querySelector('.gb-count');
    var msg = card.querySelector('.gb-msg');
    card.setAttribute('aria-pressed', state.on ? 'true' : 'false');
    if (icon) icon.src = BASE + 'icons/' + kind + (state.on ? '-on.png' : '-off.png');
    if (count) count.textContent = String(state.count);
    if (msg) msg.textContent = state.on ? spec.thanks : spec.off;
  }

  function animate(card, nextOn) {
    var icon = card.querySelector('.gb-icon');
    var plus = card.querySelector('.gb-plus');
    if (reducedMotion() || !icon) return;
    try {
      [icon, plus].forEach(function (el) {
        if (el && el.getAnimations) el.getAnimations().forEach(function (a) { a.cancel(); });
      });
    } catch (e) {}
    card.classList.remove('gb-animating');
    void card.offsetWidth;
    card.classList.add('gb-animating');

    // 쑤욱 확정안: 선택 475ms 3D 전진+반동 / 해제 230ms
    var motion = nextOn
      ? [
          { transform: 'perspective(450px) scale(1)' },
          { transform: 'perspective(450px) rotateX(12deg) translateZ(-10px) scale(.91)', offset: 0.18 },
          { transform: 'perspective(450px) rotateY(-12deg) translateY(-13px) translateZ(66px) scale(1.17)', offset: 0.54 },
          { transform: 'perspective(450px) scale(1)' }
        ]
      : [
          { transform: 'scale(1.06)' },
          { transform: 'scale(.94)', offset: 0.48 },
          { transform: 'scale(1)' }
        ];
    var anim = icon.animate(motion, {
      duration: nextOn ? 475 : 230,
      easing: 'cubic-bezier(.2,.7,.25,1)'
    });
    anim.onfinish = function () { card.classList.remove('gb-animating'); };
    anim.oncancel = function () { card.classList.remove('gb-animating'); };

    if (nextOn && plus) {
      plus.animate(
        [
          { opacity: 0, transform: 'translateY(0)' },
          { opacity: 1, offset: 0.25 },
          { opacity: 0, transform: 'translateY(-25px)' }
        ],
        { duration: 560, easing: 'ease-out' }
      );
    }
  }

  function initBar(bar) {
    var postId = bar.getAttribute('data-post-id') || '';
    if (!postId) return;
    var cards = Array.prototype.slice.call(bar.querySelectorAll('.gb-card'));
    var soundInput = bar.querySelector('.gb-sound-input');
    var noteEl = bar.querySelector('.gb-note');
    var noteTimer = null;

    // 효과음 토글: 기본 켜짐 + 저장된 상태 복원(끄면 '0' 저장으로 꺼짐 유지)
    var soundOn = getSoundPref();
    if (soundInput) {
      soundInput.checked = soundOn;
      soundInput.addEventListener('change', function () {
        soundOn = soundInput.checked;
        setSoundPref(soundOn);
        if (!soundOn) stopSound();
      });
    }

    // API 실패 시 조용히 안내: 반응 바 아래 문구만 잠깐 바꿨다가 되돌린다(콘솔 에러 없음).
    function quietNotice() {
      if (!noteEl) return;
      if (noteTimer) clearTimeout(noteTimer);
      noteEl.textContent = NOTE_ERROR;
      noteTimer = setTimeout(function () {
        noteTimer = null;
        noteEl.textContent = NOTE_DEFAULT;
      }, 3200);
    }

    var items = [];
    cards.forEach(function (card) {
      var kind = card.getAttribute('data-kind');
      if (!kind || !KINDS[kind]) return;

      // 내 선택 여부는 이 기기(localStorage)에 — 전체 숫자는 서버에서 받아 합친다.
      // 서버 응답 전까지는 저장된 내 선택만 0/1로 보여 준다(실패 시 이 값이 그대로 폴백).
      var own = readOwn(postId, kind);
      var item = {
        card: card,
        kind: kind,
        state: { on: own, count: own ? 1 : 0 },
        inFlight: false,   // 같은 버튼 요청 진행 중 — 연타 무시
        touched: false     // 내가 이미 눌러 숫자를 바꾼 버튼 — 늦게 온 초기 조회로 덮지 않는다
      };
      items.push(item);

      render(card, item.state);
      try { var pre = new Image(); pre.src = BASE + 'icons/' + kind + '-on.png'; } catch (e) {}

      card.addEventListener('click', function () {
        if (item.inFlight) return;   // 연타 방지: 같은 버튼에 요청이 진행 중이면 무시
        var prev = { on: item.state.on, count: item.state.count };
        var nextOn = !prev.on;
        var delta = nextOn ? 1 : -1;

        // 1) 즉시 낙관적 UI — 숫자(+1/-1)·모션·효과음을 기다리지 않고 바로 반영
        item.inFlight = true;
        item.touched = true;
        item.state = { on: nextOn, count: Math.max(0, prev.count + delta) };
        render(card, item.state);
        if (nextOn) playSound(kind, soundOn);
        else stopSound();   // 취소 시 무음
        animate(card, nextOn);

        // 2) 서버 확정 — RPC(+1/-1)가 돌려준 실제 전체 숫자로 마무리, 실패하면 안전하게 원복
        ReactionAdapter.toggle(postId, kind, delta).then(function (serverCount) {
          item.inFlight = false;
          writeOwn(postId, kind, nextOn);
          item.state = { on: nextOn, count: serverCount };
          render(card, item.state);
        }, function () {
          item.inFlight = false;
          item.state = prev;
          render(card, item.state);   // 숫자·선택 상태 원복 (localStorage 는 건드리지 않는다)
          quietNotice();
        });
      });
    });

    // 페이지 진입 시 Supabase 에서 3종 전체 숫자를 한 번에 읽어 온다.
    // 실패하면 콘솔 에러 없이 위의 localStorage 값 그대로 조용히 폴백한다.
    ReactionAdapter.readCounts(postId).then(function (counts) {
      items.forEach(function (item) {
        if (item.inFlight || item.touched) return;
        var n = (counts && typeof counts[item.kind] === 'number') ? counts[item.kind] : 0;
        item.state = { on: item.state.on, count: n };
        render(item.card, item.state);
      });
    }, function () {});
  }

  function boot() {
    var bars = document.querySelectorAll('.gb-bar');
    Array.prototype.forEach.call(bars, initBar);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
