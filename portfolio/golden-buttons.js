/* 나·루터 황금 단추 V2 반응 바 — /portfolio/1~8/ 글 하단 공통 (2026-12-22)
   · 3종: like(좋아요) / empathy(공감해요) / followup(후속 기사 원해요!)
   · 미선택 문구 '눌러보세요.' / 선택 문구: 좋아요 감사합니다. · 공감해 주셔서 감사합니다. · 후속 기사, 꼭 챙겨 볼게요.
   · 가짜 예시 숫자 없음 — 지금은 localStorage 안전 선배포라 실제 저장된 내 선택만 0부터 센다.
   · Supabase 실연동 시: 아래 ReactionAdapter 객체 하나만 교체하면 화면 코드는 그대로 쓴다.
       · read(postId, kind) → { on:boolean, count:number }
       · toggle(postId, kind, nextOn) → { on:boolean, count:number }
       · localStorage 키: narutr:reaction:v2:<postId>:<kind> (값 '1' = 선택됨)
   · 효과음: 기본 꺼짐. '효과음 켜기' 토글을 켠 기기에서만 선택 시 해당 WAV 1개 재생, 취소 시 무음.
       · 토글 상태 저장 키: narutr:reaction:v2:sound
       · 이전 소리는 pause() + currentTime = 0 으로 끊어 중첩 재생 방지.
   · 475ms 3D 전진+반동(쑤욱 확정안) / 해제 230ms / prefers-reduced-motion 존중. */
(function () {
  'use strict';

  var BASE = '/portfolio/assets/golden-buttons/';
  var SOUND_KEY = 'narutr:reaction:v2:sound';

  var KINDS = {
    like: { off: '눌러보세요.', thanks: '좋아요 감사합니다.', sound: 'like-tok.wav' },
    empathy: { off: '눌러보세요.', thanks: '공감해 주셔서 감사합니다.', sound: 'empathy-ttiring.wav' },
    followup: { off: '눌러보세요.', thanks: '후속 기사, 꼭 챙겨 볼게요.', sound: 'followup-ppyorong.wav' }
  };

  /* ===== [Supabase 전환 어댑터 — 이 객체 하나만 교체] =====
     지금은 기기(localStorage)에만 저장하는 안전 선배포판.
     서버 연동 시 read/toggle 을 Supabase 집계 RPC·중복 방지(사용자 1회)·취소 처리로 바꾸면 된다. */
  var ReactionAdapter = {
    read: function (postId, kind) {
      var on = false;
      try { on = localStorage.getItem('narutr:reaction:v2:' + postId + ':' + kind) === '1'; } catch (e) {}
      return { on: on, count: on ? 1 : 0 };   // 서버 집계 전: 실제 저장된 내 선택만 0 또는 1
    },
    toggle: function (postId, kind, nextOn) {
      try {
        var k = 'narutr:reaction:v2:' + postId + ':' + kind;
        if (nextOn) localStorage.setItem(k, '1');
        else localStorage.removeItem(k);
      } catch (e) {}
      return { on: nextOn, count: nextOn ? 1 : 0 };
    }
  };

  function getSoundPref() {
    try { return localStorage.getItem(SOUND_KEY) === '1'; } catch (e) { return false; }
  }
  function setSoundPref(on) {
    try {
      if (on) localStorage.setItem(SOUND_KEY, '1');
      else localStorage.removeItem(SOUND_KEY);
    } catch (e) {}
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

  function initBar(bar) {
    var postId = bar.getAttribute('data-post-id') || '';
    if (!postId) return;
    var cards = Array.prototype.slice.call(bar.querySelectorAll('.gb-card'));
    var soundInput = bar.querySelector('.gb-sound-input');

    // 효과음 토글: 기본 꺼짐 + 저장된 상태 복원
    var soundOn = getSoundPref();
    if (soundInput) {
      soundInput.checked = soundOn;
      soundInput.addEventListener('change', function () {
        soundOn = soundInput.checked;
        setSoundPref(soundOn);
        if (!soundOn) stopSound();
      });
    }

    function render(card, state) {
      var kind = card.getAttribute('data-kind');
      var spec = KINDS[kind];
      var icon = card.querySelector('.gb-icon');
      var count = card.querySelector('.gb-count');
      var msg = card.querySelector('.gb-msg');
      card.setAttribute('aria-pressed', state.on ? 'true' : 'false');
      if (icon) icon.src = BASE + 'icons/' + kind + (state.on ? '-on.png' : '-off.png');
      if (count) count.textContent = String(state.count);
      if (msg) msg.textContent = state.on ? spec.thanks : spec.off;
    }

    cards.forEach(function (card) {
      var kind = card.getAttribute('data-kind');
      if (!kind || !KINDS[kind]) return;

      render(card, ReactionAdapter.read(postId, kind));   // 저장된 실제 선택(없으면 0)
      try { var pre = new Image(); pre.src = BASE + 'icons/' + kind + '-on.png'; } catch (e) {}

      card.addEventListener('click', function () {
        var nextOn = card.getAttribute('aria-pressed') !== 'true';
        render(card, ReactionAdapter.toggle(postId, kind, nextOn));

        if (nextOn) playSound(kind, soundOn);
        else stopSound();   // 취소 시 무음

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
      });
    });
  }

  function boot() {
    var bars = document.querySelectorAll('.gb-bar');
    Array.prototype.forEach.call(bars, initBar);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
