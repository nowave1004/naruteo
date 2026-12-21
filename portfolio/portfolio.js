/* 나·루터 공개 포트폴리오 (/portfolio/) — 게시판 분류 필터 — 2026-12-21
   · JS 없이도 7장 카드가 모두 그대로 보인다(원문 HTML 에 hidden 없음).
   · 분류 칩(전체·동네 산책·동네 쉼표·다른 동네 나들이·공공시설·생활정보)을 누르면 data-cat 이 맞는 카드만 남긴다. */
(function () {
  var chips = document.querySelectorAll('#pfChips .pf-chip');
  var list = document.getElementById('pfList');
  if (!chips.length || !list) return;
  var cards = Array.prototype.slice.call(list.querySelectorAll('.pf-card'));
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
