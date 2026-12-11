/* Stage controls (Fit / 100% / Fullscreen dialog, scroll fade), quick jump ("/" focuses it), atlas filters. */
(() => {
  document.querySelectorAll(".ls-stage").forEach((st) => {
    const sc = st.querySelector(".ls-scroll"); if (!sc) return;
    const fade = () => sc.classList.toggle("is-more", sc.scrollWidth - sc.clientWidth - sc.scrollLeft > 4);
    sc.addEventListener("scroll", fade, { passive: true }); addEventListener("resize", fade); fade();
    st.addEventListener("click", (e) => {
      const b = e.target.closest("[data-ls]"); if (!b) return;
      const a = b.dataset.ls;
      if (a === "fit" || a === "full") {
        const on = b.getAttribute("aria-pressed") !== "true";
        st.querySelectorAll('[data-ls="fit"],[data-ls="full"]').forEach((x) => x.setAttribute("aria-pressed", "false"));
        b.setAttribute("aria-pressed", on); if (on) sc.dataset.zoom = a; else delete sc.dataset.zoom; fade();
      } else if (a === "open") {
        const d = st.querySelector("dialog"), body = d.querySelector(".ls-dlg-body");
        if (!body.firstChild) { const s = sc.querySelector("svg").cloneNode(true); s.style.width = getComputedStyle(sc).getPropertyValue("--natw"); body.append(s); }
        d.showModal();
      } else if (a === "close") st.querySelector("dialog").close();
    });
  });
  const form = document.querySelector(".qj");
  if (form) {
    const q = form.querySelector("input"), ul = form.querySelector("ul");
    let idx = null, hits = [], sel = 0;
    const load = () => idx || (idx = fetch("/jump.json").then((r) => r.json()));
    const draw = () => ul.replaceChildren(...hits.slice(0, 8).map((r, i) => {
      const li = document.createElement("li"), a = document.createElement("a"); a.href = r.u; a.setAttribute("aria-selected", i === sel);
      const b = document.createElement("b"); b.textContent = r.g; const s = document.createElement("span"); s.textContent = r.t; a.append(b, s); li.append(a); return li; }));
    q.addEventListener("focus", load);
    q.addEventListener("input", () => load().then((rows) => {
      const t = q.value.trim().toLowerCase().replace(/^#/, ""); sel = 0;
      if (!t) { hits = []; draw(); return; }
      hits = rows.filter((r) => r.k.includes(t)).sort((a, b) => (a.k.startsWith(t) ? 0 : 1) - (b.k.startsWith(t) ? 0 : 1)); draw(); }));
    q.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") { sel = Math.min(sel + 1, Math.min(hits.length, 8) - 1); draw(); e.preventDefault(); }
      else if (e.key === "ArrowUp") { sel = Math.max(sel - 1, 0); draw(); e.preventDefault(); }
      else if (e.key === "Escape") { q.value = ""; hits = []; draw(); q.blur(); }
    });
    form.addEventListener("submit", (e) => { e.preventDefault(); if (hits[sel]) location.href = hits[sel].u; });
    document.addEventListener("click", (e) => { if (!form.contains(e.target)) { hits = []; draw(); } });
    document.addEventListener("keydown", (e) => {
      if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
      const t = e.target; if (t.closest && t.closest("input,textarea,select,[contenteditable]")) return;
      e.preventDefault(); q.focus();
    });
  }
  const grid = document.querySelector(".at-grid");
  if (grid) {
    const items = [...grid.children], f = { op: "", st: "", nu: "", q: "" }, count = document.querySelector(".at-count");
    const apply = () => {
      let n = 0;
      items.forEach((li) => { const d = li.dataset;
        let ok = (!f.op || d.op.split(" ").includes(f.op)) && (!f.st || d.st === f.st) && (!f.nu || d.nu === "1");
        if (ok && f.q) ok = (" " + d.codes.toLowerCase() + " ").includes(" " + f.q) || d.sec === f.q || ("§" + d.sec) === f.q || d.q === f.q.replace("#", "");
        li.classList.toggle("is-off", !ok); if (ok) n++; });
      count.textContent = n + " / " + items.length;
    };
    document.addEventListener("click", (e) => {
      const b = e.target.closest("[data-f]"); if (!b) return;
      if (b.tagName === "A") { e.preventDefault(); }
      const k = b.dataset.f, on = b.getAttribute("aria-pressed") !== "true";
      document.querySelectorAll(`[data-f="${k}"]`).forEach((x) => x.setAttribute("aria-pressed", "false"));
      b.setAttribute("aria-pressed", on); f[k] = on ? b.dataset.v : "";
      if (b.tagName === "A") document.getElementById("atlas").scrollIntoView();
      apply();
    });
    const s = document.querySelector("#at-q");
    s.addEventListener("input", () => { f.q = s.value.trim().toLowerCase(); apply(); });
    const st = new URLSearchParams(location.search).get("st");
    if (st) { const b = document.querySelector(`button[data-f="st"][data-v="${st}"]`); if (b) b.click(); } else apply();
  }
})();
