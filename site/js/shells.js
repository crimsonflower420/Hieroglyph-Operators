// Shell maps: hovering or focusing a tree node highlights its signs in the layout box. No framework.
(function () {
  function set(card, ids, on) {
    card.querySelectorAll('.ql-s').forEach(function (s) {
      s.classList.toggle('on', on && ids.indexOf(s.getAttribute('data-i')) >= 0);
    });
  }
  function handler(e) {
    var li = e.target.closest && e.target.closest('.st li[data-s]');
    var card = e.target.closest && e.target.closest('.shell-card');
    if (!card) return;
    card.querySelectorAll('.st .on').forEach(function (x) { x.classList.remove('on'); });
    if (!li || e.type === 'mouseout' || e.type === 'focusout') { set(card, [], false); return; }
    li.classList.add('on');
    set(card, li.getAttribute('data-s').split(' '), true);
  }
  ['mouseover', 'focusin', 'mouseout', 'focusout'].forEach(function (t) {
    document.addEventListener(t, handler, { passive: true });
  });
})();
