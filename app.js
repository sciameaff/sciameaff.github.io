(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  // tema chiaro/scuro
  $("#bTema")?.addEventListener("click", () => {
    const s = document.documentElement.classList.toggle("scuro");
    try { localStorage.tema = s ? "scuro" : "chiaro"; } catch (e) {}
  });

  // barra di lettura
  const prog = $("#prog");
  if (prog && $(".art")) addEventListener("scroll", () => {
    const h = document.documentElement; prog.style.width = (h.scrollTop / (h.scrollHeight - h.clientHeight) * 100) + "%";
  }, { passive: true });

  // indice che segue la lettura
  const links = $$(".toc a[href^='#']");
  if (links.length && "IntersectionObserver" in window) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) links.forEach(a => a.classList.toggle("on", a.getAttribute("href") === "#" + e.target.id));
    }), { rootMargin: "-20% 0px -70% 0px" });
    links.forEach(a => { const t = document.getElementById(a.getAttribute("href").slice(1)); t && io.observe(t); });
  }

  // ricerca
  let idx = null, sel = 0;
  const modal = $("#cerca"), q = $("#q"), ris = $("#ris");
  const norm = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const STOP = new Set("il lo la i gl gli le un una uno di da in con su per tra fra e o a al allo alla ai agli alle del dello della dei degli delle nel nella sul sulla come che quale quali cosa mio mia".split(" "));
  async function apri() {
    modal.hidden = false; q.value = ""; q.focus();
    if (!idx) { try { idx = await (await fetch("cerca.json")).json(); } catch (e) { idx = []; } }
    mostra(q.value);
  }
  function chiudi() { modal.hidden = true; }
  function mostra(v) {
    if (!idx) return;
    const t = norm(v).split(/[^a-z0-9]+/).filter(w => w && !STOP.has(w)).map(w => w.length > 4 ? w.slice(0, Math.max(4, w.length - 2)) : w);
    const r = idx.map(a => { const h = norm(a.t + " " + a.d + " " + a.z + " " + a.k); return [t.reduce((n, w) => n + (h.includes(w) ? (norm(a.t).includes(w) ? 3 : 1) : 0), 0), a]; })
      .filter(x => !t.length || x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 8);
    sel = 0;
    ris.innerHTML = r.map(([, a], i) => `<li><a href="${esc(a.s)}.html" class="${i ? "" : "on"}"><b>${esc(a.t)}</b><small>${esc(a.z)} · ${esc(a.d)}</small></a></li>`).join("") || "<li class='hint'>Nessuna guida trovata: prova con un'altra parola.</li>";
  }
  ["#bCerca", "#bCerca2"].forEach(s => $(s)?.addEventListener("click", apri));
  q?.addEventListener("input", () => mostra(q.value));
  modal?.addEventListener("click", e => { if (e.target === modal) chiudi(); });
  addEventListener("keydown", e => {
    if (e.key === "/" && modal.hidden && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); apri(); }
    if (modal.hidden) return;
    const a = $$("#ris a");
    if (e.key === "Escape") chiudi();
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); sel = (sel + (e.key === "ArrowDown" ? 1 : a.length - 1)) % (a.length || 1); a.forEach((x, i) => x.classList.toggle("on", i === sel)); }
    if (e.key === "Enter" && a[sel]) location.href = a[sel].href;
  });

  // home: scegli una sezione
  const wd = $("#wizdata");
  if (wd) {
    const data = JSON.parse(wd.textContent), out = $("#wizr");
    $$(".chip[data-w]").forEach(b => b.addEventListener("click", () => {
      $$(".chip").forEach(x => x.classList.toggle("on", x === b));
      out.innerHTML = (data[b.dataset.w] || []).map(x => `<a href="${esc(x.s)}.html">${esc(x.t)} →</a>`).join("");
    }));
  }

  // test "quale fa per te"
  $$(".quiz").forEach(qz => {
    const res = JSON.parse($(".qdata", qz).textContent), box = $(".qr", qz);
    $("[data-quiz]", qz).addEventListener("click", () => {
      const scelte = $$("input:checked", qz).map(i => i.value), tot = $$(".qd", qz).length;
      if (scelte.length < tot) { box.hidden = false; box.innerHTML = "Rispondi a tutte le domande per vedere il risultato."; return; }
      const conta = {}; scelte.forEach(v => conta[v] = (conta[v] || 0) + 1);
      const best = Object.entries(conta).sort((a, b) => b[1] - a[1])[0][0];
      const r = res[best] || {}; box.hidden = false;
      box.innerHTML = `<b>${esc(r.titolo || "Il nostro consiglio")}</b><p style="margin:.4em 0 0">${esc(r.testo || "")}</p>`;
    });
  });

  // barra prodotto in basso su telefono (crescita-25): il primo bottone della guida resta a portata di pollice
  (() => {
    const key = $(".key"), b0 = $(".key .btn-amz");
    if (!key || !b0 || !matchMedia("(max-width:960px)").matches || !("IntersectionObserver" in window)) return;
    try { if (sessionStorage.nobarra) return; } catch (e) {}
    const altri = $$(".key .btn-amz").length > 1;
    const bar = document.createElement("div");
    bar.className = "barra-amz"; bar.hidden = true;
    bar.innerHTML = `<div class="ba-in"><small>Scelta consigliata · link affiliato</small><a class="btn-amz" href="${esc(b0.href)}" target="_blank" rel="sponsored nofollow noopener">${esc(b0.textContent)}</a>${altri ? '<button class="ba-altri" type="button">Vedi gli altri tipi</button>' : ""}</div><button class="ba-x" type="button" aria-label="Chiudi">×</button>`;
    document.body.appendChild(bar);
    const D = new Date(), G = "" + D.getFullYear() + ("0" + (D.getMonth() + 1)).slice(-2) + ("0" + D.getDate()).slice(-2);
    const hit = k => { try { if (location.hostname.endsWith("bussolaacquisti.it")) fetch("https://abacus.jasoncameron.dev/hit/bussolaacquisti-it/" + k, { mode: "cors", keepalive: true, credentials: "omit", referrerPolicy: "no-referrer" }).catch(() => {}); } catch (e) {} };
    $("a", bar).addEventListener("click", () => { hit("barra"); hit("barra-" + G); });
    $(".ba-altri", bar)?.addEventListener("click", () => key.scrollIntoView({ behavior: "smooth", block: "center" }));
    let visti = new Set(), via = false;
    const agg = () => { bar.hidden = via || visti.size > 0 || scrollY < 250; };
    $(".ba-x", bar).addEventListener("click", () => { via = true; agg(); try { sessionStorage.nobarra = 1; } catch (e) {} });
    const io = new IntersectionObserver(es => { es.forEach(e => e.isIntersecting ? visti.add(e.target) : visti.delete(e.target)); agg(); });
    [key, $("footer"), ...$$(".prose a.btn-amz, .prose a[href*='awin1.com']")].forEach(x => x && io.observe(x));
    addEventListener("scroll", agg, { passive: true });
  })();

  // copia link
  $$("[data-copia]").forEach(b => b.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(b.dataset.copia); b.style.color = "var(--c)"; b.title = "Link copiato"; } catch (e) {}
  }));
})();
