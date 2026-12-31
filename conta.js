/* Bussola Acquisti: contatore anonimo senza cookie + protezione dalle cornici */
(function () {
  try { if (window.top !== window.self) { window.top.location = window.self.location.href; } } catch (e) {}
  try {
    var ua = navigator.userAgent || "";
    if (navigator.webdriver || /bot|crawl|spider|slurp|lighthouse|headless|preview/i.test(ua)) return;
    if (location.hostname !== "bussolaacquisti.it" && location.hostname !== "www.bussolaacquisti.it") return;
    var B = "https://abacus.jasoncameron.dev/hit/bussolaacquisti-it/";
    var d = new Date(), D = "" + d.getFullYear() + ("0" + (d.getMonth() + 1)).slice(-2) + ("0" + d.getDate()).slice(-2);
    var P = (location.pathname.replace(/^\//, "").replace(/\.html$/, "") || "home").replace(/[^A-Za-z0-9_.-]/g, "").slice(0, 60) || "home";
    var hit = function (k) { try { fetch(B + k, { mode: "cors", keepalive: true, credentials: "omit", referrerPolicy: "no-referrer" }).catch(function () {}); } catch (e) {} };
    var r = (document.referrer || "").toLowerCase(), s = "diretto";
    if (r && r.indexOf(location.hostname) < 0) {
      s = /tiktok/.test(r) ? "tiktok" : /youtu/.test(r) ? "youtube" : /instagram/.test(r) ? "instagram" : /pinterest|pin\.it/.test(r) ? "pinterest" :
          /t\.me|telegram/.test(r) ? "telegram" : /google\./.test(r) ? "google" : /bing\.|duckduckgo|yahoo|ecosia|qwant/.test(r) ? "altri-motori" :
          /facebook|fb\.|threads/.test(r) ? "facebook" : "altri-siti";
    } else if (r) { s = "interno"; }
    var da = (new URLSearchParams(location.search).get("da") || "").replace(/[^a-z0-9-]/gi, "").slice(0, 20);
    if (da) s = "da-" + da;
    hit("visite"); hit("visite-" + D); hit("p-" + P);
    if (s !== "interno") { hit("fonte-" + s); hit("fonte-" + s + "-" + D); }
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest("a") : null;
      if (!a || !a.href) return;
      if (/amazon\.|amzn\.to/.test(a.href)) { hit("amazon"); hit("amazon-" + D); hit("a-" + P); }
      else if (/awin1\.com/.test(a.href)) { hit("awin"); hit("awin-" + D); hit("w-" + P); }
    }, true);
  } catch (e) {}
})();
