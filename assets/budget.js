/* Arssi: wedding budget calculator. Client side only, nothing leaves the page.
   No price is ever hard-coded: every figure comes from the visitor's own quotes. */
(function () {
  "use strict";
  var rows = ["hall", "caterer", "negafa", "band", "photo", "henna", "dress", "transport", "other"];
  var cap = document.getElementById("b-cap");
  if (!cap) { return; }

  var guests = document.getElementById("b-guests");
  var pp = document.getElementById("b-pp");
  var out = document.getElementById("b-out");
  var reset = document.getElementById("b-reset");
  var KEY = "arssi-budget-v1";

  function num(el) {
    if (!el) { return 0; }
    var v = parseFloat((el.value || "").replace(/[^0-9.]/g, ""));
    return isNaN(v) ? 0 : v;
  }
  function fmt(n) {
    return new Intl.NumberFormat("ar-MA", { maximumFractionDigits: 0 }).format(Math.round(n));
  }
  function inputs() {
    var o = {};
    for (var i = 0; i < rows.length; i++) {
      o[rows[i]] = document.getElementById("b-" + rows[i]);
    }
    return o;
  }

  function fillCaterer() {
    var c = document.getElementById("b-caterer");
    if (!c || c.dataset.manual === "1") { return; }
    var v = num(guests) * num(pp);
    c.value = v > 0 ? String(Math.round(v)) : "";
  }

  function calc() {
    var ins = inputs(), total = 0, i, v, parts = [];
    for (i = 0; i < rows.length; i++) {
      v = num(ins[rows[i]]);
      total += v;
      parts.push([rows[i], v]);
    }
    var c = num(cap), g = num(guests);
    var left = c - total;
    var perGuest = g > 0 ? total / g : 0;
    var lines = [];
    lines.push("<p class=\"b-total\"><strong>" + "المجموع المخطط: " + fmt(total) + " درهم" + "</strong></p>");
    if (c > 0) {
      lines.push("<p class=\"" + (left < 0 ? "b-over" : "b-left") + "\">" +
        (left < 0 ? "فوق السقف بـ " + fmt(-left) + " درهم" : "الباقي من السقف: " + fmt(left) + " درهم") + "</p>");
    }
    if (g > 0) {
      lines.push("<p>" + "الكلفة لكل مدعو: " + fmt(perGuest) + " درهم" + "</p>");
    }
    if (total > 0) {
      var list = [];
      for (i = 0; i < parts.length; i++) {
        if (parts[i][1] <= 0) { continue; }
        var pct = Math.round((parts[i][1] / total) * 100);
        var label = document.getElementById("l-" + parts[i][0]);
        list.push("<li>" + (label ? label.textContent.trim() : parts[i][0]) + ": " + pct + "٪</li>");
      }
      if (list.length) {
        lines.push("<p>" + "توزيع المجموع:" + "</p><ul>" + list.join("") + "</ul>");
      }
    }
    if (total === 0) {
      lines.push("<p>" + "أدخل الأرقام من عروضك أنت، وسترى المجموع والباقي هنا." + "</p>");
    }
    out.innerHTML = lines.join("");
    save();
  }

  function save() {
    try {
      var o = { cap: cap.value, guests: guests ? guests.value : "", pp: pp ? pp.value : "" };
      var ins = inputs();
      for (var i = 0; i < rows.length; i++) {
        o[rows[i]] = ins[rows[i]] ? ins[rows[i]].value : "";
      }
      localStorage.setItem(KEY, JSON.stringify(o));
    } catch (e) {}
  }

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) { return; }
      var o = JSON.parse(raw);
      if (o.cap) { cap.value = o.cap; }
      if (guests && o.guests) { guests.value = o.guests; }
      if (pp && o.pp) { pp.value = o.pp; }
      var ins = inputs();
      for (var i = 0; i < rows.length; i++) {
        if (ins[rows[i]] && o[rows[i]]) { ins[rows[i]].value = o[rows[i]]; }
      }
      var c = document.getElementById("b-caterer");
      if (c && c.value) { c.dataset.manual = "1"; }
    } catch (e) {}
  }

  function bind(el) {
    if (!el) { return; }
    el.addEventListener("input", function () {
      if (el.id === "b-caterer") { el.dataset.manual = el.value ? "1" : "0"; }
      if (el.id === "b-guests" || el.id === "b-pp") { fillCaterer(); }
      calc();
    });
  }

  var ins = inputs();
  bind(cap); bind(guests); bind(pp);
  for (var i = 0; i < rows.length; i++) { bind(ins[rows[i]]); }

  if (reset) {
    reset.addEventListener("click", function () {
      try { localStorage.removeItem(KEY); } catch (e) {}
      cap.value = ""; if (guests) { guests.value = ""; } if (pp) { pp.value = ""; }
      var ins2 = inputs();
      for (var j = 0; j < rows.length; j++) {
        if (ins2[rows[j]]) { ins2[rows[j]].value = ""; delete ins2[rows[j]].dataset.manual; }
      }
      calc();
    });
  }

  load();
  fillCaterer();
  calc();
})();
