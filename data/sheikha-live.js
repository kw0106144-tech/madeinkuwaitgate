/* «كلّمي شيخة»: a live video call with Sheikha (Anam) on every page. ES5 only.
   The page asks the platform for a short-lived session token (/api/sheikha/session; the Anam key never reaches the browser), then
   loads the pinned Anam JS SDK (exact file + Subresource Integrity) and streams Sheikha into a small window. Nothing is stored. */
(function () {
  if (window.__sheikhaLive) return; window.__sheikhaLive = 1;
  var EN = function () { return window.MIGLANG === "en"; };
  var T = function (ar, en) { return EN() ? en : ar; };
  var SDK_V = "4.29.1", SDK_SRI = "sha384-S+prKbl1DuQHFJl/uMWM/WVzZuZuToG2n+SqaNi51unIiPRH746eVdsfYGdAyYPf";
  var SDK_URLS = ["https://cdn.jsdelivr.net/npm/@anam-ai/js-sdk@" + SDK_V + "/dist/umd/anam.js", "https://unpkg.com/@anam-ai/js-sdk@" + SDK_V + "/dist/umd/anam.js"];
  var API = "/api/sheikha/session";
  var IMG = "img/sheikha.webp";
  var st = { client: null, busy: false, live: false };

  var css = ""
    + ".shk-btn{position:fixed;z-index:61;left:12px;bottom:calc(env(safe-area-inset-bottom,0px) + 86px);display:flex;align-items:center;gap:8px;padding:5px 14px 5px 5px;border-radius:40px;border:2px solid #fff;background:#005A2B;color:#fff;font:700 14px/1.2 inherit;font-family:inherit;cursor:pointer;box-shadow:0 6px 22px rgba(0,0,0,.25)}"
    + ".shk-btn img{width:44px;height:44px;border-radius:50%;display:block;object-fit:cover}"
    + ".shk-btn:hover{filter:brightness(1.08)}"
    + ".shk-box{position:fixed;z-index:62;left:12px;bottom:calc(env(safe-area-inset-bottom,0px) + 20px);width:min(360px,calc(100vw - 24px));background:#0B1F14;border-radius:18px;overflow:hidden;box-shadow:0 14px 40px rgba(0,0,0,.4);color:#fff;font-family:inherit}"
    + ".shk-box[hidden]{display:none}"
    + ".shk-v{position:relative;aspect-ratio:3/4;background:#0B1F14 center/cover no-repeat}"
    + ".shk-v video{width:100%;height:100%;object-fit:cover;display:block}"
    + ".shk-st{position:absolute;inset:auto 0 0 0;padding:10px 12px;background:linear-gradient(transparent,rgba(0,0,0,.75));font-size:13px;line-height:1.5}"
    + ".shk-bar{display:flex;gap:8px;padding:10px;justify-content:center;background:#0B1F14}"
    + ".shk-bar button{border:0;border-radius:24px;padding:9px 16px;font:700 13px/1 inherit;font-family:inherit;cursor:pointer}"
    + ".shk-go{background:#22C55E;color:#06210F}.shk-end{background:#DC2626;color:#fff}.shk-mic{background:#1F3A2B;color:#fff}"
    + ".shk-x{position:absolute;top:8px;inset-inline-end:8px;width:32px;height:32px;border-radius:50%;border:0;background:rgba(0,0,0,.45);color:#fff;font-size:18px;cursor:pointer;z-index:2}"
    + ".shk-note{font-size:11.5px;color:#B7C9BE;padding:0 12px 10px;text-align:center}";
  var sEl = document.createElement("style"); sEl.textContent = css; document.head.appendChild(sEl);

  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "shk-btn"; btn.setAttribute("translate", "no");
  var box = document.createElement("div");
  box.className = "shk-box"; box.hidden = true; box.setAttribute("translate", "no"); box.setAttribute("role", "dialog");
  function paint() {
    btn.innerHTML = '<img src="' + IMG + '" alt="" width="44" height="44"><span>' + T("كلّم شيخة بالفيديو", "Video call Sheikha") + "</span>";
    btn.setAttribute("aria-label", T("مكالمة فيديو مع شيخة", "Video call with Sheikha"));
  }
  box.innerHTML = '<div class="shk-v" style="background-image:url(' + IMG + ')"><button type="button" class="shk-x" aria-label="✕">✕</button>'
    + '<video id="shk-video" autoplay playsinline></video><div class="shk-st"></div></div>'
    + '<div class="shk-bar"></div><div class="shk-note"></div>';
  var vid = box.querySelector("video"), stEl = box.querySelector(".shk-st"), bar = box.querySelector(".shk-bar"), note = box.querySelector(".shk-note");

  function say(t) { stEl.textContent = t || ""; }
  function ui(mode) {
    var h = "";
    if (mode === "idle") h = '<button type="button" class="shk-go">' + T("ابدأ المكالمة", "Start the call") + "</button>";
    else if (mode === "live") h = '<button type="button" class="shk-mic">' + T("كتم المايك", "Mute") + '</button><button type="button" class="shk-end">' + T("إنهاء", "End") + "</button>";
    else h = '<button type="button" class="shk-end">' + T("إلغاء", "Cancel") + "</button>";
    bar.innerHTML = h;
    note.textContent = T("شيخة مساعدة رقمية بالذكاء الاصطناعي. المكالمة تحتاج المايكروفون.", "Sheikha is an AI digital assistant. The call needs your microphone.");
    var g = bar.querySelector(".shk-go"), e = bar.querySelector(".shk-end"), m = bar.querySelector(".shk-mic");
    if (g) g.onclick = start;
    if (e) e.onclick = stop;
    if (m) m.onclick = function () {
      if (!st.client) return;
      try {
        if (m.getAttribute("data-off")) { st.client.unmuteInputAudio(); m.removeAttribute("data-off"); m.textContent = T("كتم المايك", "Mute"); }
        else { st.client.muteInputAudio(); m.setAttribute("data-off", "1"); m.textContent = T("شغّل المايك", "Unmute"); }
      } catch (x) {}
    };
  }
  function open() { paint(); box.hidden = false; btn.hidden = true; if (!st.busy && !st.live) { ui("idle"); say(T("هلا والله! اضغط «ابدأ المكالمة» وكلّم شيخة عن المصانع والمناقصات والفرص.", "Hello! Press «Start the call» and talk to Sheikha about factories, tenders and opportunities.")); } }
  function close() { stop(); box.hidden = true; btn.hidden = false; }
  box.querySelector(".shk-x").onclick = close;
  btn.onclick = open;

  var sdkP = null;
  function loadSdk() {
    if (window.anam && typeof window.anam.createClient === "function") return Promise.resolve(window.anam);
    if (sdkP) return sdkP;
    sdkP = new Promise(function (res, rej) {
      var i = 0;
      (function next() {
        if (i >= SDK_URLS.length) { sdkP = null; rej(new Error("sdk")); return; }
        var sc = document.createElement("script");
        sc.src = SDK_URLS[i++]; sc.integrity = SDK_SRI; sc.crossOrigin = "anonymous"; sc.referrerPolicy = "no-referrer"; sc.async = true;
        sc.onload = function () { if (window.anam && typeof window.anam.createClient === "function") res(window.anam); else next(); };
        sc.onerror = function () { if (sc.parentNode) sc.parentNode.removeChild(sc); next(); };
        document.head.appendChild(sc);
      })();
    });
    return sdkP;
  }
  function token() {
    return fetch(API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ persona: "sheikha", lang: EN() ? "en" : "ar" }), credentials: "same-origin" })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.sessionToken) { var e = new Error(j.code || "token"); e.code = j.code; throw e; } return j.sessionToken; }); });
  }
  function fail(code) {
    st.busy = false; st.live = false; st.client = null; ui("idle");
    var m = {
      sheikha_off: T("مكالمات شيخة بتشتغل قريب جداً.", "Calls with Sheikha are coming very soon."),
      rate_limited: T("جرّبت كذا مرة. حاول بعد شوي.", "Too many tries. Please try again a little later."),
      daily_cap: T("المكالمات اليوم وصلت حدها. حاول بكرة.", "Today's calls are full. Please try again tomorrow."),
      mic: T("محتاجين إذن المايكروفون عشان تكلّم شيخة.", "Sheikha needs microphone permission."),
      sdk: T("ما قدرنا نحمّل المكالمة. تأكد من الإنترنت وجرّب مرة ثانية.", "The call could not load. Check your connection and try again.")
    };
    say(m[code] || T("ما قدرنا نبدأ المكالمة. جرّب مرة ثانية.", "The call could not start. Please try again."));
  }
  function start() {
    if (st.busy || st.live) return;
    st.busy = true; ui("connecting"); say(T("لحظات، نوصلك بشيخة…", "One moment, connecting you to Sheikha…"));
    Promise.all([token(), loadSdk()]).then(function (a) {
      if (!st.busy) return;
      var A = a[1], c;
      try { c = A.createClient(a[0], { metrics: { disableClientMetrics: true }, api: { retry: { maxAttempts: 1 } } }); } catch (e) { fail("start"); return; }
      st.client = c;
      var E = A.AnamEvent || {};
      var on = function (k, fn) { if (E[k]) c.addListener(E[k], function (x, y) { if (st.client !== c) return; try { fn(x, y); } catch (z) {} }); };
      on("MIC_PERMISSION_DENIED", function () { stop(); fail("mic"); });
      on("SESSION_READY", function () { st.busy = false; st.live = true; ui("live"); say(""); });
      on("VIDEO_PLAY_STARTED", function () { box.querySelector(".shk-v").style.backgroundImage = "none"; });
      on("CONNECTION_CLOSED", function () { if (st.client === c) { st.client = null; st.live = false; st.busy = false; ui("idle"); say(T("انتهت المكالمة. تقدر تبدأ مكالمة جديدة.", "The call ended. You can start a new one.")); } });
      var pr; try { pr = c.streamToVideoElement(vid.id); } catch (e) { pr = Promise.reject(e); }
      Promise.resolve(pr).then(null, function () { if (st.client === c) { stop(); fail("start"); } });
    }, function (e) { fail(e && e.code ? e.code : (e && e.message === "sdk" ? "sdk" : "start")); });
  }
  function stop() {
    var c = st.client; st.client = null; st.busy = false; st.live = false;
    if (c) { try { c.stopStreaming(); } catch (e) {} }
    try { vid.srcObject = null; } catch (e) {}
    box.querySelector(".shk-v").style.backgroundImage = "url(" + IMG + ")";
    ui("idle");
  }
  window.addEventListener("pagehide", function () { if (st.client) stop(); });
  /* the language switch repaints the labels */
  document.addEventListener("click", function (ev) { var t = ev.target; if (t && t.closest && t.closest("#lng")) setTimeout(function () { paint(); if (!st.busy && !st.live) ui("idle"); }, 50); });

  function mount() { paint(); document.body.appendChild(btn); document.body.appendChild(box); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
  window.SHEIKHA_LIVE = { open: open, close: close, state: function () { return { busy: st.busy, live: st.live }; } };
})();
