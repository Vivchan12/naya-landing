(function(){
  "use strict";
  // Mockup only: no Google Analytics code exists in this file. A real build would load it only when consent.analytics === true.
  var KEY = "naya-cookie-choice", LKEY = "naya-lang";
  var I18N = JSON.parse(document.getElementById("i18n").textContent);
  var LANGS = ["en", "zh-Hant-HK", "zh-Hans"];
  var cur = "en";
  function t(k){ return (I18N[cur] && I18N[cur][k]) || I18N.en[k] || ""; }
  var toast = document.getElementById("toast"), tt;
  function say(msg){ toast.textContent = msg; toast.hidden = false; clearTimeout(tt); tt = setTimeout(function(){ toast.hidden = true; }, 2600); }

  // Language switch
  var box = document.getElementById("cookie"), prefs = document.getElementById("ck-prefs"),
      setBtn = document.getElementById("ck-settings"), sw = document.getElementById("sw-ana");
  function setLang(lang, save){
    if (LANGS.indexOf(lang) < 0) lang = "en";
    cur = lang;
    var d = I18N[lang] || {}, en = I18N.en;
    document.querySelectorAll("[data-i18n]").forEach(function(el){
      var k = el.getAttribute("data-i18n"); var v = d[k] != null ? d[k] : en[k];
      if (v != null && el.innerHTML !== v) el.innerHTML = v;
    });
    document.querySelectorAll("[data-i18n-a]").forEach(function(el){
      var k = el.getAttribute("data-i18n-a"); var v = d[k] || en[k] || {};
      Object.keys(en[k] || {}).forEach(function(a){ el.setAttribute(a, (v[a] != null ? v[a] : en[k][a])); });
    });
    // Simplified Chinese readers (mainland) see WeChat first; EN and 繁 see WhatsApp first. Moves the DOM so reading order matches.
    var wa = document.getElementById("fb-whatsapp"), wc = document.getElementById("fb-wechat");
    if (wa && wc){ if (lang === "zh-Hans") wa.parentNode.insertBefore(wc, wa); else wa.parentNode.insertBefore(wc, wa.nextSibling); }
    document.documentElement.lang = lang;
    document.title = t("meta.title");
    var md = document.querySelector('meta[name="description"]'); if (md) md.setAttribute("content", t("meta.desc"));
    document.querySelectorAll(".lang button").forEach(function(b){ b.setAttribute("aria-pressed", b.getAttribute("data-lang") === lang ? "true" : "false"); });
    showPrefs(!prefs.hidden);
    if (save){ try { localStorage.setItem(LKEY, lang); } catch(e){} }
  }
  document.querySelectorAll(".lang button").forEach(function(b){
    b.addEventListener("click", function(){ setLang(b.getAttribute("data-lang"), true); });
  });

  // Placeholder links and cookie-settings buttons (delegated, so they survive language swaps)
  document.addEventListener("click", function(e){
    var a = e.target.closest && e.target.closest("a[data-ph]");
    if (a){ e.preventDefault(); say(t("js.ph").replace("{x}", a.getAttribute("data-ph"))); return; }
    var oc = e.target.closest && e.target.closest(".open-cookies, #open-cookies");
    if (oc){ open("footer", oc); }
  });

  // Install tabs (ARIA tabs, arrow keys)
  var tabs = Array.prototype.slice.call(document.querySelectorAll("[role='tab']"));
  function select(tb, focus){
    tabs.forEach(function(x){
      var on = x === tb;
      x.setAttribute("aria-selected", on ? "true" : "false");
      x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) tb.focus();
  }
  tabs.forEach(function(tb, i){
    tb.addEventListener("click", function(){ select(tb); });
    tb.addEventListener("keydown", function(e){
      var n = null;
      if (e.key === "ArrowRight") n = tabs[(i + 1) % tabs.length];
      else if (e.key === "ArrowLeft") n = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (e.key === "Home") n = tabs[0];
      else if (e.key === "End") n = tabs[tabs.length - 1];
      if (n){ e.preventDefault(); select(n, true); }
    });
  });
  if (/Android/i.test(navigator.userAgent)) select(document.getElementById("tab-and"));

  // Cookie banner
  function read(){ try { return JSON.parse(localStorage.getItem(KEY)); } catch(e){ return null; } }
  var lastOpener = null;
  function save(analytics){
    var c = { essential: true, analytics: !!analytics, at: new Date().toISOString() };
    try { localStorage.setItem(KEY, JSON.stringify(c)); } catch(e){}
    window.nayaConsent = c;
    box.hidden = true;
    say(t("js.saved"));
    if (box.dataset.from === "footer" && lastOpener) lastOpener.focus();
  }
  function open(from, el){
    lastOpener = el || null;
    var c = read();
    sw.setAttribute("aria-checked", c && c.analytics ? "true" : "false");
    box.dataset.from = from || "";
    box.hidden = false;
    if (from === "footer"){ showPrefs(true); var h = box.querySelector("h2"); h.setAttribute("tabindex","-1"); h.focus(); }
  }
  function showPrefs(on){ prefs.hidden = !on; setBtn.setAttribute("aria-expanded", on ? "true" : "false"); setBtn.textContent = on ? t("js.hideSettings") : t("js.settings"); }
  document.getElementById("ck-accept").addEventListener("click", function(){ save(true); });
  document.getElementById("ck-reject").addEventListener("click", function(){ save(false); });
  document.getElementById("ck-save").addEventListener("click", function(){ save(sw.getAttribute("aria-checked") === "true"); });
  setBtn.addEventListener("click", function(){ showPrefs(prefs.hidden); });
  sw.addEventListener("click", function(){ sw.setAttribute("aria-checked", sw.getAttribute("aria-checked") === "true" ? "false" : "true"); });
  document.addEventListener("keydown", function(e){ if (e.key === "Escape" && !box.hidden && box.dataset.from === "footer"){ box.hidden = true; if (lastOpener) lastOpener.focus(); } });

  // Start: ?lang= in the address wins, then the saved choice, then English
  var start = "en";
  try { start = localStorage.getItem(LKEY) || "en"; } catch(e){}
  var q = /[?&]lang=([^&#]+)/.exec(location.search); if (q) start = decodeURIComponent(q[1]);
  setLang(start, !!q);
  window.nayaConsent = read();
  if (!window.nayaConsent) open();
  window.nayaSetLang = setLang;
})();
