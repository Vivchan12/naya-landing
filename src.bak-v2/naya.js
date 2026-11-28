(function(){
  "use strict";
  // Mockup only: no Google Analytics code exists in this file. A real build would load it only when consent.analytics === true.
  var KEY = "naya-cookie-choice";
  var toast = document.getElementById("toast"), tt;
  function say(msg){ toast.textContent = msg; toast.hidden = false; clearTimeout(tt); tt = setTimeout(function(){ toast.hidden = true; }, 2600); }

  // Language switch
  document.querySelectorAll(".lang button[aria-disabled='true']").forEach(function(b){
    b.addEventListener("click", function(){ say(b.getAttribute("data-soon")); });
  });

  // Placeholder links
  document.querySelectorAll("a[data-ph]").forEach(function(a){
    a.addEventListener("click", function(e){ e.preventDefault(); say("Placeholder: " + a.getAttribute("data-ph") + " to come."); });
  });

  // Install tabs (ARIA tabs, arrow keys)
  var tabs = Array.prototype.slice.call(document.querySelectorAll("[role='tab']"));
  function select(t, focus){
    tabs.forEach(function(x){
      var on = x === t;
      x.setAttribute("aria-selected", on ? "true" : "false");
      x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) t.focus();
  }
  tabs.forEach(function(t, i){
    t.addEventListener("click", function(){ select(t); });
    t.addEventListener("keydown", function(e){
      var n = null;
      if (e.key === "ArrowRight") n = tabs[(i + 1) % tabs.length];
      else if (e.key === "ArrowLeft") n = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (e.key === "Home") n = tabs[0];
      else if (e.key === "End") n = tabs[tabs.length - 1];
      if (n){ e.preventDefault(); select(n, true); }
    });
  });
  // Pick Android tab first on Android phones
  if (/Android/i.test(navigator.userAgent)) select(document.getElementById("tab-and"));

  // Cookie banner
  var box = document.getElementById("cookie"), prefs = document.getElementById("ck-prefs"),
      setBtn = document.getElementById("ck-settings"), sw = document.getElementById("sw-ana");
  function read(){ try { return JSON.parse(localStorage.getItem(KEY)); } catch(e){ return null; } }
  function save(analytics){
    var c = { essential: true, analytics: !!analytics, at: new Date().toISOString() };
    try { localStorage.setItem(KEY, JSON.stringify(c)); } catch(e){}
    window.nayaConsent = c;
    box.hidden = true;
    say("Your choice is saved.");
    if (box.dataset.from === "footer" && lastOpener) lastOpener.focus();
  }
  var lastOpener = null;
  function open(from, el){
    lastOpener = el || null;
    var c = read();
    sw.setAttribute("aria-checked", c && c.analytics ? "true" : "false");
    box.dataset.from = from || "";
    box.hidden = false;
    if (from === "footer"){ showPrefs(true); box.querySelector("h2").setAttribute("tabindex","-1"); box.querySelector("h2").focus(); }
  }
  function showPrefs(on){ prefs.hidden = !on; setBtn.setAttribute("aria-expanded", on ? "true" : "false"); setBtn.textContent = on ? "Hide settings" : "Settings"; }
  window.nayaConsent = read();
  if (!window.nayaConsent) open();
  document.getElementById("ck-accept").addEventListener("click", function(){ save(true); });
  document.getElementById("ck-reject").addEventListener("click", function(){ save(false); });
  document.getElementById("ck-save").addEventListener("click", function(){ save(sw.getAttribute("aria-checked") === "true"); });
  setBtn.addEventListener("click", function(){ showPrefs(prefs.hidden); });
  sw.addEventListener("click", function(){ sw.setAttribute("aria-checked", sw.getAttribute("aria-checked") === "true" ? "false" : "true"); });
  document.getElementById("open-cookies").addEventListener("click", function(e){ open("footer", e.currentTarget); });
  document.querySelectorAll(".open-cookies").forEach(function(b){ b.addEventListener("click", function(e){ open("footer", e.currentTarget); }); });
  document.addEventListener("keydown", function(e){ if (e.key === "Escape" && !box.hidden && box.dataset.from === "footer"){ box.hidden = true; if (lastOpener) lastOpener.focus(); } });
})();
