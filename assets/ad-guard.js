/* Client-side ad guard for the Ayoub Bnmr sites.
   Policy (project owner's rule): remove only haram inventory (casino, betting, adult,
   dating, alcohol) and piracy, and software/APK install inventory (owner's order,
   26 December 2026): app-install banners are pulled too, never counted.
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
    // haram in Arabic and French (owner's rule, 30 Dec 2026)
    "قمار", "مراهن", "كازينو", "بوكر", "يانصيب", "روليت", "سلوتس", "مراهنة", "خمور", "خمر",
    "كحول", "بيرة", "نبيذ", "ويسكي", "فودكا", "شامبانيا", "سجائر", "تبغ", "فيب", "مواعدة",
    "تعارف", "للكبار", "إباحي", "اباحي", "عاري", "عارية", "مثير", "paris sportifs",
    "pari sportif", "pariez", "misez", "alcool", "bière", "whisky", "vodka", "champagne",
    "cigarette", "tabac", "rencontre", "célibataire", "porno", "adulte", "coquin",
    // piracy
    "torrent", "free movie", "full movie", "watch free", "free stream", "free hd movie",
    // software and APK installs (owner's order, 26 December 2026)
    "apk", "install", "download", "your phone is", "your device",
    "notification", "virus", "cleaner", "booster", "battery saver"
  ];

  function text(el) {
    var t = (el.innerText || "").toLowerCase();
    // Network creatives dodge word lists by swapping a letter for punctuation
    // ("Live Football Games For !Free", "!stream now"). Fold every non-alphanumeric
    // character to a space before matching so those variants still match.
    t = t.replace(/[^a-z0-9\u0600-\u06ff]+/g, " ").replace(/\s+/g, " ");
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
