/* Client-side ad guard for the Ayoub Bnmr sites.
   Removes individual native-banner tiles whose text or links look like software/APK
   install offers, fake system or browser notifications, live-streaming and piracy,
   betting or adult inventory. It removes the smallest matching block, so one bad
   tile never takes the whole banner with it. Fails open: any error leaves the ad alone. */
(function () {
  "use strict";
  var BLOCK = ["apk","download","install","notification","virus","your phone is","your device",
    "free movie","watch free","watch live","watch now","watch online","free stream","streaming",
    "torrent","casino","betting","poker","jackpot","lottery","free spin","spin to","slots",
    "porn","xxx","adult","nude","sexy","selfie","dating","singles","hot girls","hookup",
    "her message","open her","click to see","meet women","lonely","tonight","thriller","hd film",
    "free hd","full movie"];
  // A tile is only kept when it also looks like a normal product or service ad.
  var ALLOW = ["hotel","travel","flight","tour","trip","book","course","learn","study","school",
    "shop","store","deal","discount","offer","price","compare","save","insurance","bank","phone",
    "laptop","software","app ","tools","business","market","delivery","furniture","home","kitchen",
    "fashion","clothes","shoes","beauty","health","fitness","garden","car ","energy","solar"];

  function textBad(el) {
    var t = (el.innerText || "").toLowerCase();
    if (!t) { return false; }
    if (t.length > 2000) { t = t.slice(0, 2000); }
    for (var i = 0; i < BLOCK.length; i++) {
      if (t.indexOf(BLOCK[i]) > -1) { return true; }
    }
    return false;
  }

  function allowOk(el) {
    var t = (el.innerText || "").toLowerCase();
    for (var i = 0; i < ALLOW.length; i++) {
      if (t.indexOf(ALLOW[i]) > -1) { return true; }
    }
    return false;
  }

  function linkBad(el) {
    var links = el.querySelectorAll("a[href]");
    for (var j = 0; j < links.length; j++) {
      var h = (links[j].getAttribute("href") || "").toLowerCase();
      if (h.indexOf(".apk") > -1 || h.indexOf(".exe") > -1 || h.indexOf(".dmg") > -1) { return true; }
    }
    return false;
  }

  function smallestBad(el, out) {
    var kids = el.children, matchedChild = false;
    for (var i = 0; i < kids.length; i++) {
      if (smallestBad(kids[i], out)) { matchedChild = true; }
    }
    if (!matchedChild && (textBad(el) || linkBad(el) || !allowOk(el))) {
      out.push(el);
      return true;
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
        // A network container (its code is a <script>) renders in a cross-origin iframe
        // the guard cannot read; leave it to the network rather than delete the slot.
        if (kid.querySelector("script")) { continue; }
        // Never judge an iframe: a network creative is cross-origin, so its text is
        // unreadable here and removing it would delete every ad that fills.
        if (kid.tagName === "IFRAME" || kid.querySelector("iframe")) { continue; }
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
