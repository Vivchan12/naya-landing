(function(){
  "use strict";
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
    var langField = document.getElementById("em-d-lang"); if (langField) langField.value = lang;
    showPrefs(!prefs.hidden);
    if (save){ try { localStorage.setItem(LKEY, lang); } catch(e){} }
  }
  document.querySelectorAll(".lang button").forEach(function(b){
    b.addEventListener("click", function(){ setLang(b.getAttribute("data-lang"), true); });
  });

  document.addEventListener("click", function(e){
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
    var email = document.getElementById("em-d");
    var errBox = document.getElementById("em-d-err");
    var thanks = document.getElementById("em-d-thanks");
    var consent = document.getElementById("em-d-consent");
    var langField = document.getElementById("em-d-lang");
    var sendBtn = form.querySelector("button[type=submit]");
    function setErr(msg){
      if (!errBox) return;
      if (msg){ errBox.textContent = msg; errBox.hidden = false; if (email) email.setAttribute("aria-invalid","true"); }
      else { errBox.textContent = ""; errBox.hidden = true; if (email) email.removeAttribute("aria-invalid"); }
    }
    function valid(){
      var v = ((email && email.value) || "").trim();
      if (!v){ setErr(t("form.invalid")); if (email) email.focus(); return false; }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)){ setErr(t("form.invalidEmail")); if (email) email.focus(); return false; }
      setErr("");
      return true;
    }
    if (email) email.addEventListener("input", function(){ setErr(""); });
    form.addEventListener("submit", function(e){
      e.preventDefault();
      if (sendBtn && sendBtn.disabled) return;
      if (!valid()) return;
      var action = form.getAttribute("data-action");
      if (!action){ setErr(t("form.error")); return; }
      if (langField) langField.value = cur;
      var label = sendBtn.textContent;
      sendBtn.disabled = true;
      sendBtn.setAttribute("aria-busy","true");
      sendBtn.textContent = t("form.sending");
      var fd = new FormData();
      fd.append(form.getAttribute("data-email-entry") || "email", email.value.trim());
      fd.append(form.getAttribute("data-lang-entry") || "language", cur);
      fetch(action, { method: "POST", mode: "no-cors", body: fd })
        .then(function(){
          form.hidden = true;
          if (consent) consent.hidden = true;
          setErr("");
          if (thanks){ thanks.hidden = false; thanks.focus(); }
        })
        .catch(function(){
          setErr(t("form.error"));
          sendBtn.disabled = false;
          sendBtn.removeAttribute("aria-busy");
          sendBtn.textContent = label;
        });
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

  var navToggle = document.querySelector(".nav-toggle");
  var navPanel = document.getElementById("site-nav");
  function setNav(open){
    if (!navToggle || !navPanel) return;
    navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    navPanel.classList.toggle("is-open", open);
  }
  if (navToggle && navPanel){
    navToggle.addEventListener("click", function(){
      setNav(navToggle.getAttribute("aria-expanded") !== "true");
    });
    navPanel.querySelectorAll("a").forEach(function(a){
      a.addEventListener("click", function(){ setNav(false); });
    });
    document.addEventListener("keydown", function(e){
      if (e.key === "Escape" && navToggle.getAttribute("aria-expanded") === "true"){
        setNav(false);
        navToggle.focus();
      }
    });
    document.addEventListener("click", function(e){
      if (navToggle.getAttribute("aria-expanded") !== "true") return;
      if (navPanel.contains(e.target) || navToggle.contains(e.target)) return;
      setNav(false);
    });
    window.addEventListener("resize", function(){
      if (window.matchMedia("(min-width:901px)").matches) setNav(false);
    });
  }

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  var skyStops = [
    [0,    [255,246,222], [252,229,178]],
    [0.28, [252,229,178], [246,201,138]],
    [0.52, [246,201,138], [243,181,122]],
    [0.74, [243,181,122], [237,179,154]],
    [1,    [237,179,154], [230,176,154]]
  ];
  function mix(a, b, t){ return a.map(function(v, i){ return Math.round(v + (b[i] - v) * t); }); }
  function rgb(c){ return "rgb(" + c[0] + "," + c[1] + "," + c[2] + ")"; }
  function skyAt(p){
    p = Math.max(0, Math.min(1, p));
    for (var i = 1; i < skyStops.length; i++){
      if (p <= skyStops[i][0] || i === skyStops.length - 1){
        var a = skyStops[i - 1], b = skyStops[i];
        var t = (p - a[0]) / ((b[0] - a[0]) || 1);
        return [mix(a[1], b[1], t), mix(a[2], b[2], t)];
      }
    }
  }
  var skyTick = false;
  function paintSky(){
    skyTick = false;
    if (reduceMotion.matches){
      document.documentElement.style.removeProperty("--sky-a");
      document.documentElement.style.removeProperty("--sky-b");
      document.documentElement.style.removeProperty("--sun-y");
      document.documentElement.style.removeProperty("--sun-o");
      return;
    }
    var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    var p = window.scrollY / max;
    var cols = skyAt(p);
    var root = document.documentElement;
    root.style.setProperty("--sky-a", rgb(cols[0]));
    root.style.setProperty("--sky-b", rgb(cols[1]));
    root.style.setProperty("--sun-y", (6 + p * 58).toFixed(2) + "%");
    root.style.setProperty("--sun-o", (0.92 - p * 0.28).toFixed(3));
    var navA = cols[0];
    root.style.setProperty("--nav-bg", "rgba(" + Math.round(navA[0] * 0.18 + 252 * 0.82) + "," + Math.round(navA[1] * 0.18 + 236 * 0.82) + "," + Math.round(navA[2] * 0.18 + 214 * 0.82) + ",0.9)");
  }
  function requestSky(){
    if (skyTick) return;
    skyTick = true;
    requestAnimationFrame(paintSky);
  }
  window.addEventListener("scroll", requestSky, { passive: true });
  window.addEventListener("resize", requestSky);
  if (reduceMotion.addEventListener) reduceMotion.addEventListener("change", requestSky);
  paintSky();
})();
