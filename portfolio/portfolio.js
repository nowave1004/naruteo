/* 나·루터 공개 포트폴리오 (/portfolio/) — 대문 분류 필터 — 2026-12-22 (대문 리디자인: 대표 2-Up + 피드 섹션 대응)
   · JS 없이도 8장 카드가 모두 그대로 보인다(원문 HTML 에 hidden 없음).
   · 분류 칩(전체·생활정보·공공시설·동네 산책·동네 쉼표·나들이)을 누르면 data-cat 이 맞는 카드만 남기고,
     카드가 하나도 남지 않은 섹션(머리말 포함)은 통째로 숨긴다. '전체'에서만 시리즈 띠를 보여 준다. */
(function () {
  var chips = document.querySelectorAll('#pfChips .pf-chip');
  var list = document.getElementById('pfList');
  if (!chips.length || !list) return;
  var cards = Array.prototype.slice.call(list.querySelectorAll('.pf-card'));
  var sections = Array.prototype.slice.call(list.querySelectorAll('[data-pf-section]'));
  var count = document.getElementById('pfCount');
  var empty = document.getElementById('pfEmpty');
  var labels = { all: '전체', walk: '동네 산책', pause: '동네 쉼표', trip: '다른 동네 나들이', public: '공공시설', life: '생활정보' };

  function apply(filter) {
    var shown = 0;
    cards.forEach(function (card) {
      var match = filter === 'all' || card.getAttribute('data-cat') === filter;
      if (match) { card.removeAttribute('hidden'); shown++; }
      else { card.setAttribute('hidden', ''); }
    });
    sections.forEach(function (sec) {
      var isSeries = sec.getAttribute('data-pf-section') === 'series';
      var show = filter === 'all' || (!isSeries && !!sec.querySelector('.pf-card:not([hidden])'));
      if (show) sec.removeAttribute('hidden');
      else sec.setAttribute('hidden', '');
    });
    Array.prototype.forEach.call(chips, function (c) {
      var on = c.getAttribute('data-filter') === filter;
      c.classList.toggle('is-active', on);
      c.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    if (count) count.textContent = (labels[filter] || '전체') + ' ' + shown + '편';
    if (empty) empty.hidden = shown !== 0;
  }

  Array.prototype.forEach.call(chips, function (chip) {
    chip.addEventListener('click', function () {
      var filter = chip.getAttribute('data-filter') || 'all';
      if (filter !== 'all' && !labels[filter]) filter = 'all';
      apply(filter);
    });
  });
})();
