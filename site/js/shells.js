// Shell maps: highlight a tree node's signs in the layout box and the node itself.
// Triggers: mouse hover, keyboard focus (:focus-within via focusin), and tap/click (pinned until tapped again). No framework.
(function () {
  var pinned = null;
  function card(el) { return el.closest && el.closest('.shell-card'); }
  function clear(c) {
    if (!c) return;
    c.querySelectorAll('.on').forEach(function (x) { x.classList.remove('on'); });
    c.querySelectorAll('[aria-pressed="true"]').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
  }
  function lit(c, li) {
    clear(c);
    if (!li) return;
    li.classList.add('on');
    var ids = (li.getAttribute('data-s') || '').split(' ');
    c.querySelectorAll('.ql-s').forEach(function (s) { s.classList.toggle('on', ids.indexOf(s.getAttribute('data-i')) >= 0); });
    var sg = li.querySelector('.st-sign');
    if (sg) sg.setAttribute('aria-pressed', 'true');
  }
  function nodeOf(t) { return t.closest && t.closest('.st li[data-s]'); }
  function hover(e) {
    var c = card(e.target); if (!c || pinned === c) return;
    var li = nodeOf(e.target);
    if (e.type === 'mouseout') { if (!c.contains(e.relatedTarget)) { clear(c); } else if (li && !li.contains(e.relatedTarget)) { var up = e.relatedTarget.closest && nodeOf(e.relatedTarget); lit(c, up); } return; }
    if (e.type === 'focusout') { if (!c.contains(e.relatedTarget)) { clear(c); } else { lit(c, e.relatedTarget.closest && nodeOf(e.relatedTarget)); } return; }
    if (li) lit(c, li); else if (!e.target.closest('.ql')) clear(c);
  }
  ['mouseover', 'focusin', 'mouseout', 'focusout'].forEach(function (t) { document.addEventListener(t, hover, { passive: true }); });
  document.addEventListener('click', function (e) {
    var c = card(e.target);
    document.querySelectorAll('.shell-card').forEach(function (x) { if (x !== c && x === pinned) { clear(x); pinned = null; } });
    if (!c) { if (pinned) { clear(pinned); pinned = null; } return; }
    var li = nodeOf(e.target);
    if (!li) { var qs = e.target.closest('.ql-s'); if (qs) li = c.querySelector('.st li.st-leaf[data-s="' + qs.getAttribute('data-i') + '"]'); }
    if (!li) { if (pinned === c && !e.target.closest('summary')) { clear(c); pinned = null; } return; }
    if (e.target.closest('summary') && !e.target.closest('.st-sign')) return;   // summary toggles collapse
    if (li.classList.contains('on') && pinned === c) { clear(c); pinned = null; return; }
    lit(c, li); pinned = c;
  });
  // bracket notation: closed on narrow screens, always shown from 40rem up (CSS)
  var narrow = window.matchMedia('(max-width: 40rem)');
  function foldBrackets() { document.querySelectorAll('details.brk').forEach(function (d) { d.open = !narrow.matches; }); }
  foldBrackets();
  if (narrow.addEventListener) narrow.addEventListener('change', foldBrackets);
  // jump strip
  var sel = document.getElementById('jump-sec');
  if (sel) sel.addEventListener('change', function () { if (sel.value) location.hash = sel.value; });
  // edge fade when a tree overflows its card sideways
  function fades() {
    document.querySelectorAll('.shell-body').forEach(function (b) {
      var over = b.scrollWidth - b.clientWidth > 2;
      b.classList.toggle('ov-r', over && b.scrollLeft + b.clientWidth < b.scrollWidth - 2);
      b.classList.toggle('ov-l', over && b.scrollLeft > 2);
    });
  }
  fades();
  window.addEventListener('resize', fades, { passive: true });
  document.addEventListener('scroll', function (e) { if (e.target.classList && e.target.classList.contains('shell-body')) fades(); }, true);
  document.addEventListener('toggle', fades, true);
})();
