/* Client-side ad guard for the Ayoub Bnmr sites.
   Policy (project owner's rule): remove only haram inventory (casino, betting, adult,
   dating, alcohol) and piracy. Everything else stays, including app-install banners:
   those are allowed and counted, never pulled, so the daily review has a real number.
   It removes the smallest matching block, so one bad tile never takes the whole banner.
   It never judges a cross-origin iframe or an empty container: nothing readable there,
   and removing them would delete inventory that is about to fill. Fails open. */
(function () {
  "use strict";
  var BLOCK = [
    // gambling and betting
    "casino", "betting", "bet ", "poker", "jackpot", "lottery", "free spin", "spin to",
    "slots", "slot machine", "roulette", "bookmaker", "odds ",
    // adult and dating
    "porn", "xxx", "adult", "nude", "naked", "sexy", "escort", "dating", "singles",
    "hot girls", "hookup", "her message", "open her", "meet women", "lonely tonight",
    // alcohol and tobacco
    "alcohol", "beer", "wine", "whisky", "whiskey", "vodka", "champagne", "liquor",
    "cigarette", "vape", "tobacco",
    // piracy
    "torrent", "free movie", "full movie", "watch free", "free stream", "free hd movie",
    "download movie", "hd film"
  ];
  // Allowed but counted: app-install and system-alert style banners.
  var APPINSTALL = ["apk", "install", "download", "your phone is", "your device",
    "notification", "virus", "cleaner", "booster", "battery saver"];

  function text(el) {
    var t = (el.innerText || "").toLowerCase();
    return t.length > 2000 ? t.slice(0, 2000) : t;
  }
  function has(list, t) {
    for (var i = 0; i < list.length; i++) {
      if (t.indexOf(list[i]) > -1) { return true; }
    }
    return false;
  }
  function linkBad(el) {
    var links = el.querySelectorAll("a[href]");
    for (var j = 0; j < links.length; j++) {
      var h = (links[j].getAttribute("href") || "").toLowerCase();
      if (h.indexOf(".exe") > -1 || h.indexOf(".dmg") > -1) { return true; }
    }
    return false;
  }

  var counted = false;
  function countAppInstall() {
    if (counted) { return; }
    counted = true;
    try {
      var tag = document.querySelector("script[data-goatcounter]");
      if (!tag) { return; }
      var url = tag.getAttribute("data-goatcounter") + "?p=" +
        encodeURIComponent(location.pathname + "?ad=app-install") + "&e=1";
      fetch(url, { mode: "no-cors", keepalive: true });
    } catch (e) {}
  }

  function smallestBad(el, out) {
    var kids = el.children, matchedChild = false;
    for (var i = 0; i < kids.length; i++) {
      if (smallestBad(kids[i], out)) { matchedChild = true; }
    }
    if (!matchedChild) {
      var t = text(el);
      if (t && (has(BLOCK, t) || linkBad(el))) { out.push(el); return true; }
    }
    return matchedChild;
  }

  function sweep() {
    var wraps = document.querySelectorAll(".ad-wrap");
    for (var i = 0; i < wraps.length; i++) {
      var kids = wraps[i].children;
      for (var k = 0; k < kids.length; k++) {
        var kid = kids[k];
        if (kid.tagName === "SCRIPT") { continue; }
        if (kid.tagName === "IFRAME" || kid.querySelector("iframe")) { continue; }
        if (!kid.innerText.trim() && !kid.querySelector("a") && !kid.querySelector("img")) { continue; }
        if (has(APPINSTALL, text(kid))) { countAppInstall(); }
        var found = [];
        if (smallestBad(kid, found)) {
          for (var f = 0; f < found.length; f++) {
            if (found[f].parentNode) { found[f].parentNode.removeChild(found[f]); }
          }
        }
      }
    }
  }

  function start() {
    try {
      sweep();
      var obs = new MutationObserver(function () { try { sweep(); } catch (e) {} });
      var wraps = document.querySelectorAll(".ad-wrap");
      for (var i = 0; i < wraps.length; i++) {
        obs.observe(wraps[i], { childList: true, subtree: true });
      }
    } catch (e) {}
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else { start(); }
})();
