/* data/partners-state.js — is «شراكات صناعية» switched on? (the owner's switch in /admin, functions/_lib/partners.js; OFF by default).
   Loaded only by the pages that show the board's UI (partners.html, the factory dashboard's link, the «🤝» box of an open tender on
   opportunity.html), never by every page. ONE GET of /api/me/partners/state (public, cached 5 minutes by the browser and, here, in
   sessionStorage), then <html> gets the class mig-partners-on or mig-partners-off: elements of class mig-partners-only show only with
   mig-partners-on, and mig-partners-offmsg only with mig-partners-off (site.py SHARED_CSS). No answer = OFF.
   MIGPARTNERS.ready(fn(on)) runs fn once the state is known. ES5. */
(function () {
  "use strict";
  var W = window, D = document, K = "mig-pt-on", st = null, cb = [];
  if (W.MIGPARTNERS) return;
  function set(on) {
    if (st !== null) return;
    st = on === true;
    var h = D.documentElement, c = (" " + h.className + " ").replace(/ mig-partners-(on|off) /g, " ");
    h.className = (c + "mig-partners-" + (st ? "on" : "off")).replace(/^\s+|\s+$/g, "");
    var l = cb; cb = [];
    for (var i = 0; i < l.length; i++) { try { l[i](st); } catch (e) {} }
  }
  W.MIGPARTNERS = { ready: function (f) { if (st !== null) f(st); else cb.push(f); }, on: function () { return st === true; } };
  try { var c = JSON.parse(W.sessionStorage.getItem(K) || "null"); if (c && Date.now() - c.t < 3e5 && Date.now() >= c.t) { set(c.on === true); return; } } catch (e) {}
  if (!W.fetch) { set(false); return; }
  W.fetch("/api/me/partners/state", { credentials: "omit", headers: { Accept: "application/json" } }).then(function (r) { return r.ok ? r.json() : { on: false }; }).then(function (j) {
    var on = !!(j && j.on === true);
    try { W.sessionStorage.setItem(K, JSON.stringify({ on: on, t: Date.now() })); } catch (e) {}
    set(on);
  }, function () { set(false); });
})();
