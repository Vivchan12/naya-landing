(function(){
  "use strict";
  // Mockup note: no Google Analytics code exists in this file. A real build would load it only when consent.analytics === true.
  var KEY = "naya-cookie-choice", LKEY = "naya-lang";
  var I18N = JSON.parse(document.getElementById("i18n").textContent);
  var LANGS = ["en", "zh-Hant-HK", "zh-Hans"];
  var cur = "en";
  function t(k){ return (I18N[cur] && I18N[cur][k]) || I18N.en[k] || ""; }
  var toast = document.getElementById("toast"), tt;
  function say(msg){ toast.textContent = msg; toast.hidden = false; clearTimeout(tt); tt = setTimeout(function(){ toast.hidden = true; }, 2800); }

  var box = document.getElementById("cookie"), prefs = document.getElementById("ck-prefs"),
      setBtn = document.getElementById("ck-settings"), sw = document.getElementById("sw-ana");

  function setBadges(lang){
    document.querySelectorAll(".store-badge").forEach(function(img){
      img.hidden = img.getAttribute("data-badge") !== lang;
    });
  }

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
    document.documentElement.lang = lang;
    document.title = t("meta.title");
    var md = document.querySelector('meta[name="description"]'); if (md) md.setAttribute("content", t("meta.desc"));
    document.querySelectorAll(".lang button").forEach(function(b){ b.setAttribute("aria-pressed", b.getAttribute("data-lang") === lang ? "true" : "false"); });
    setBadges(lang);
    showPrefs(!prefs.hidden);
    if (save){ try { localStorage.setItem(LKEY, lang); } catch(e){} }
  }
  document.querySelectorAll(".lang button").forEach(function(b){
    b.addEventListener("click", function(){ setLang(b.getAttribute("data-lang"), true); });
  });

  document.addEventListener("click", function(e){
    var a = e.target.closest && e.target.closest("a[data-ph]");
    if (a){ e.preventDefault(); say(t("js.ph").replace("{x}", a.getAttribute("data-ph"))); return; }
    var oc = e.target.closest && e.target.closest(".open-cookies, #open-cookies");
    if (oc){ open("footer", oc); }
  });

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

  var form = document.getElementById("early-bird");
  if (form){
    form.addEventListener("submit", function(e){
      e.preventDefault();
      say(t("js.formPending"));
    });
  }

  var start = "en";
  try { start = localStorage.getItem(LKEY) || "en"; } catch(e){}
  var q = /[?&]lang=([^&#]+)/.exec(location.search); if (q) start = decodeURIComponent(q[1]);
  setLang(start, !!q);
  window.nayaConsent = read();
  if (!window.nayaConsent) open();
  if (location.hash === "#cookies") open("footer", document.getElementById("open-cookies"));
  window.nayaSetLang = setLang;
})();
