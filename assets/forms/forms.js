/* NAYA feedback and bug forms. Sends answers to a Google Form in the background (no pop-up, no redirect).
   Each form element carries data-action (the Google Form's formResponse URL) and data-fallback (its viewform URL).
   Each .field carries data-entry (the numeric Google entry id) and data-type. */
(function () {
  "use strict";
  var form = document.getElementById("naya-form");
  if (!form) return;
  var OTHER = "__other_option__";
  var sendBtn = document.getElementById("send");
  var banner = document.getElementById("banner");
  var thanks = document.getElementById("thanks");
  var card = document.getElementById("card");
  var fields = Array.prototype.slice.call(form.querySelectorAll(".field[data-entry]"));

  function q(el, sel) { return el.querySelector(sel); }
  function all(el, sel) { return Array.prototype.slice.call(el.querySelectorAll(sel)); }
  function isOther(input) { return input.hasAttribute("data-other"); }

  function setError(field, msg) {
    var err = q(field, ".err");
    var ctl = q(field, "input[type=text],input[type=email],textarea");
    if (err) { err.textContent = msg || ""; err.hidden = !msg; }
    if (ctl && field.dataset.type !== "checkbox" && field.dataset.type !== "radio") {
      if (msg) ctl.setAttribute("aria-invalid", "true"); else ctl.removeAttribute("aria-invalid");
    }
    var other = q(field, ".other-text");
    if (other && !other.hidden && msg && /other/i.test(msg)) other.setAttribute("aria-invalid", "true");
    else if (other) other.removeAttribute("aria-invalid");
  }

  // Build the exact list of [name, value] pairs that Google expects.
  function payloadPairs() {
    var pairs = [];
    fields.forEach(function (f) {
      var id = "entry." + f.dataset.entry;
      var type = f.dataset.type;
      if (type === "checkbox" || type === "radio") {
        all(f, "input[type=" + type + "]:checked").forEach(function (inp) {
          if (isOther(inp)) {
            var txt = q(f, ".other-text");
            pairs.push([id, OTHER]);
            pairs.push([id + ".other_option_response", (txt.value || "").trim()]);
          } else {
            pairs.push([id, inp.value]);
          }
        });
      } else {
        var el = q(f, "input,textarea");
        var v = (el.value || "").trim();
        if (v) pairs.push([id, v]);
      }
    });
    pairs.push(["pageHistory", "0"]);
    return pairs;
  }

  function buildFormData() {
    var fd = new FormData();
    payloadPairs().forEach(function (p) { fd.append(p[0], p[1]); });
    return fd;
  }

  function validate() {
    var firstBad = null;
    fields.forEach(function (f) {
      var type = f.dataset.type, msg = "";
      if (type === "checkbox" || type === "radio") {
        var checked = all(f, "input[type=" + type + "]:checked");
        if (f.hasAttribute("data-required") && checked.length === 0) msg = "Please choose an answer.";
        checked.forEach(function (inp) {
          if (isOther(inp) && !(q(f, ".other-text").value || "").trim()) msg = "Please type your answer for Other.";
        });
      } else {
        var el = q(f, "input,textarea");
        var v = (el.value || "").trim();
        if (f.hasAttribute("data-required") && !v) msg = "This one is needed.";
        else if (type === "email" && v && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) msg = "That email doesn't look right.";
      }
      setError(f, msg);
      if (msg && !firstBad) firstBad = f;
    });
    if (firstBad) {
      var target = q(firstBad, "input:not([type=hidden]),textarea");
      if (target) target.focus();
      firstBad.scrollIntoView({ block: "center" });
    }
    return !firstBad;
  }

  // Show the Other text box only while Other is ticked; offer Clear on optional single choices.
  fields.forEach(function (f) {
    var type = f.dataset.type;
    if (type !== "checkbox" && type !== "radio") return;
    var other = q(f, ".other-text");
    var clear = q(f, ".clear");
    function sync() {
      var on = all(f, "input[data-other]:checked").length > 0;
      if (other) { other.hidden = !on; if (!on) other.value = ""; }
      if (clear) clear.hidden = all(f, "input:checked").length === 0;
      setError(f, "");
    }
    all(f, "input").forEach(function (i) {
      i.addEventListener("change", function () { sync(); if (i.checked && isOther(i) && other) other.focus(); });
    });
    if (clear) clear.addEventListener("click", function () {
      all(f, "input").forEach(function (i) { i.checked = false; });
      sync();
    });
    sync();
  });
  fields.forEach(function (f) {
    all(f, "input[type=text],input[type=email],textarea").forEach(function (el) {
      el.addEventListener("input", function () { setError(f, ""); });
    });
  });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (sendBtn.disabled) return;
    banner.hidden = true;
    if (!validate()) return;
    var label = sendBtn.textContent;
    sendBtn.disabled = true;
    sendBtn.setAttribute("aria-busy", "true");
    sendBtn.textContent = "Sending…";
    var fallback = form.dataset.fallback;
    fetch(form.dataset.action, { method: "POST", mode: "no-cors", body: buildFormData() })
      .then(function () {
        form.hidden = true;
        var intro = document.getElementById("intro");
        if (intro) intro.hidden = true;
        thanks.hidden = false;
        window.scrollTo(0, 0);
        var h = q(thanks, "h2");
        if (h) { h.setAttribute("tabindex", "-1"); h.focus(); }
      })
      .catch(function () {
        banner.className = "banner bad";
        banner.innerHTML = "We couldn't send that just now. Please try again, or <a target=\"_blank\" rel=\"noopener\" href=\"" + fallback + "\">fill it in on Google Forms</a>.";
        banner.hidden = false;
        sendBtn.disabled = false;
        sendBtn.removeAttribute("aria-busy");
        sendBtn.textContent = label;
      });
  });

  var again = document.getElementById("again");
  if (again) again.addEventListener("click", function () {
    form.reset();
    fields.forEach(function (f) { setError(f, ""); var o = q(f, ".other-text"); if (o) o.hidden = true; var c = q(f, ".clear"); if (c) c.hidden = true; });
    thanks.hidden = true;
    form.hidden = false;
    var intro = document.getElementById("intro");
    if (intro) intro.hidden = false;
    sendBtn.disabled = false;
    sendBtn.removeAttribute("aria-busy");
    sendBtn.textContent = form.dataset.sendLabel || "Send";
    banner.hidden = true;
    window.scrollTo(0, 0);
  });
})();
