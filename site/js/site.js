/* Theme (Light / Auto / Dark) and language (JA / EN) toggles. */
(function () {
  var THEME = 'ho-theme', LANG = 'ho-lang', root = document.documentElement;
  function applyTheme() {
    var t = localStorage.getItem(THEME);
    var pref = (t === 'light' || t === 'dark') ? t : 'auto';
    var theme = pref === 'auto' ? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light') : pref;
    root.setAttribute('data-theme', theme); root.setAttribute('data-theme-preference', pref);
    root.style.colorScheme = theme;
    document.querySelectorAll('.theme-toggle input').forEach(function (i) { i.checked = i.value === pref; });
  }
  function applyLang(l) {
    root.lang = l; root.setAttribute('data-lang', l);
    document.querySelectorAll('.lang-toggle input').forEach(function (i) { i.checked = i.value === l; });
    var t = document.querySelector('meta[name="title-' + l + '"]');
    if (t) document.title = t.content;
  }
  document.addEventListener('DOMContentLoaded', function () {
    applyTheme(); applyLang(root.getAttribute('data-lang') || 'ja');
    document.querySelectorAll('.theme-toggle input').forEach(function (i) {
      i.addEventListener('change', function () {
        if (i.value === 'auto') localStorage.removeItem(THEME); else localStorage.setItem(THEME, i.value);
        applyTheme();
      });
    });
    document.querySelectorAll('.lang-toggle input').forEach(function (i) {
      i.addEventListener('change', function () { localStorage.setItem(LANG, i.value); applyLang(i.value); drawInterlinear(); });
    });
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);
  });
})();
/* Thin lines between the words an interlinear is allowed to pair. */
function drawInterlinear() {
  document.querySelectorAll('.il').forEach(function (box) {
    var svg = box.querySelector('svg.il-svg');
    if (!svg) return;
    var r = box.getBoundingClientRect();
    svg.setAttribute('width', r.width);
    svg.setAttribute('height', r.height);
    svg.setAttribute('viewBox', '0 0 ' + r.width + ' ' + r.height);
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var groups = {};
    box.querySelectorAll('.il-w[data-pair]').forEach(function (el) {
      (el.getAttribute('data-pair') || '').split(/\s+/).forEach(function (id) {
        if (!id) return;
        (groups[id] = groups[id] || []).push(el);
      });
    });
    Object.keys(groups).forEach(function (id) {
      var els = groups[id];
      for (var i = 0; i < els.length; i++) {
        for (var j = i + 1; j < els.length; j++) {
          if (els[i].getAttribute('data-script') === els[j].getAttribute('data-script')) continue;
          var a = els[i].getBoundingClientRect();
          var b = els[j].getBoundingClientRect();
          var line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
          line.setAttribute('x1', (a.left + a.right) / 2 - r.left);
          line.setAttribute('y1', a.bottom - r.top);
          line.setAttribute('x2', (b.left + b.right) / 2 - r.left);
          line.setAttribute('y2', b.top - r.top);
          svg.appendChild(line);
        }
      }
    });
  });
}
document.addEventListener('DOMContentLoaded', drawInterlinear);
window.addEventListener('resize', drawInterlinear);
/* On narrow screens the nav scrolls sideways; keep the current page in view. */
document.addEventListener('DOMContentLoaded', function () {
  var ul = document.querySelector('nav.primary ul'), cur = document.querySelector('nav.primary [aria-current]');
  if (ul && cur && ul.scrollWidth > ul.clientWidth) ul.scrollLeft = Math.max(0, cur.parentNode.offsetLeft - ul.clientWidth / 2 + cur.offsetWidth / 2);
});
