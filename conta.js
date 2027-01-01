/* Bussola Acquisti: contatore anonimo senza cookie + protezione dalle cornici (v2: comportamento dei visitatori) */
(function () {
  try { if (window.top !== window.self) { window.top.location = window.self.location.href; } } catch (e) {}
  try {
    var ua = navigator.userAgent || "";
    if (navigator.webdriver || /bot|crawl|spider|slurp|lighthouse|headless|preview/i.test(ua)) return;
    if (location.hostname !== "bussolaacquisti.it" && location.hostname !== "www.bussolaacquisti.it") return;
    var qs = new URLSearchParams(location.search);
    // visite nostre (titolare e agenti): aprire una volta una pagina con ?interno=1 le esclude per sempre da quel browser
    try {
      if (qs.get("interno") === "1") localStorage.setItem("bussola_interno", "1");
      if (qs.get("interno") === "0") localStorage.removeItem("bussola_interno");
      if (localStorage.getItem("bussola_interno") === "1") return;
    } catch (e) {}
    var B = "https://abacus.jasoncameron.dev/hit/bussolaacquisti-it/";
    var d = new Date(), D = "" + d.getFullYear() + ("0" + (d.getMonth() + 1)).slice(-2) + ("0" + d.getDate()).slice(-2);
    var P = (location.pathname.replace(/^\//, "").replace(/\.html$/, "") || "home").replace(/[^A-Za-z0-9_.-]/g, "").slice(0, 60) || "home";
    var fatti = {};
    var hit = function (k) { if (fatti[k]) return; fatti[k] = 1; try { fetch(B + k, { mode: "cors", keepalive: true, credentials: "omit", referrerPolicy: "no-referrer" }).catch(function () {}); } catch (e) {} };
    var r = (document.referrer || "").toLowerCase(), s = "diretto";
    if (r && r.indexOf(location.hostname) < 0) {
      s = /tiktok/.test(r) ? "tiktok" : /youtu/.test(r) ? "youtube" : /instagram/.test(r) ? "instagram" : /pinterest|pin\.it/.test(r) ? "pinterest" :
          /t\.me|telegram/.test(r) ? "telegram" : /google\./.test(r) ? "google" : /bing\.|duckduckgo|yahoo|ecosia|qwant/.test(r) ? "altri-motori" :
          /facebook|fb\.|threads/.test(r) ? "facebook" : "altri-siti";
    } else if (r) { s = "interno"; }
    var da = (qs.get("da") || "").replace(/[^a-z0-9-]/gi, "").slice(0, 20);
    if (da) s = "da-" + da;
    var mob = (window.matchMedia && matchMedia("(max-width: 760px)").matches) ? "mob" : "desk";
    hit("visite"); hit("visite-" + D); hit("p-" + P); hit(mob + "-" + D);
    if (s !== "interno") { hit("fonte-" + s); hit("fonte-" + s + "-" + D); hit("ingresso-" + P); }
    else { hit("pagine-interne-" + D); }
    // quanto resta (tempo con la pagina visibile)
    var visibile = 0, ultimo = Date.now(), attiva = !document.hidden;
    var soglie = [[10, "t10"], [30, "t30"], [60, "t60"], [180, "t180"]];
    var conta_tempo = function () {
      var ora = Date.now(); if (attiva) visibile += (ora - ultimo) / 1000; ultimo = ora;
      for (var i = 0; i < soglie.length; i++) if (visibile >= soglie[i][0]) hit(soglie[i][1] + "-" + D);
    };
    document.addEventListener("visibilitychange", function () { conta_tempo(); attiva = !document.hidden; });
    setInterval(conta_tempo, 5000);
    // crescita-36: una persona vera tocca, scorre, muove il mouse o usa la tastiera; i programmi automatici di solito no.
    // "umano-D" (e umano-mob/desk) separa le visite vere da quelle automatiche, che gonfiano "diretto" e "desk".
    var umano = function () { hit("umano-" + D); hit("umano-" + mob + "-" + D); ["touchstart", "scroll", "mousemove", "keydown"].forEach(function (ev) { window.removeEventListener(ev, umano, true); }); };
    ["touchstart", "scroll", "mousemove", "keydown"].forEach(function (ev) { window.addEventListener(ev, umano, { capture: true, passive: true }); });
    // fin dove scende
    var scroll = function () {
      var h = document.documentElement, tot = Math.max(1, h.scrollHeight - h.clientHeight), p = (h.scrollTop || document.body.scrollTop) / tot;
      if (p >= 0.25) hit("s25-" + D); if (p >= 0.5) hit("s50-" + D); if (p >= 0.9) hit("s90-" + D);
    };
    window.addEventListener("scroll", scroll, { passive: true });
    // ha visto un bottone Amazon? (almeno metà visibile per 1 secondo)
    if (window.IntersectionObserver) {
      // crescita (1/1/2027): prima c'era UN solo timer per tutti i bottoni: nello stesso giro di controllo il bottone fuori schermo
      // cancellava il timer di quello visibile, quindi "bottone visto" non veniva quasi mai contato. Ora un timer per ogni bottone.
      var osservati = false, tempi = new Map();
      var io = new IntersectionObserver(function (voci) {
        voci.forEach(function (v) {
          var el = v.target, tm = tempi.get(el);
          if (v.isIntersecting && v.intersectionRatio >= 0.5) {
            if (!tm && el.offsetParent !== null) tempi.set(el, setTimeout(function () { hit("vamz-" + D); hit("v-" + P); }, 1000));
          } else if (tm) { clearTimeout(tm); tempi.delete(el); }
        });
      }, { threshold: [0, 0.5] });
      var osserva = function () {
        if (osservati) return; osservati = true;
        var bb = document.querySelectorAll('a[href*="amazon."], a[href*="amzn.to"]');
        for (var i = 0; i < bb.length; i++) io.observe(bb[i]);
      };
      if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", osserva); else osserva();
    }
    // click
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest("a, button") : null;
      if (!a) return;
      var href = a.href || "";
      if (/amazon\.|amzn\.to/.test(href)) { hit("amazon"); hit("amazon-" + D); hit("a-" + P); }
      else if (/awin1\.com/.test(href)) { hit("awin"); hit("awin-" + D); hit("w-" + P); }
      else if (href && href.indexOf(location.hostname) >= 0) { hit("clic-interno-" + D); }
      else if (/t\.me|whatsapp|pinterest/.test(href)) { hit("clic-social-" + D); }
      else if (a.tagName === "BUTTON") { hit("clic-bottone-" + D); }
    }, true);
  } catch (e) {}
})();
