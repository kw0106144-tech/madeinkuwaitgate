/* «شيخة» standing at the bottom-left of every page, like Janna on Made in Egypt Gate: a cut-out of the real Sheikha (her Anam avatar),
   no box and no background, with an invitation bubble beside her («🎥 اضغط هنا ونتكلم», «💬 اكتبلي», «📝 سجّل مصنعك»).
   🎥 starts her live video call IN PLACE: the live video takes her spot, its edges faded into the page (no frame), with small controls.
   The page asks the platform for a short-lived session token (/api/sheikha/session; the Anam key never reaches the browser), then loads
   the pinned Anam JS SDK (exact file + Subresource Integrity). Nothing about the visitor is stored. ES5 only. */
(function () {
  if (window.__sheikhaLive) return; window.__sheikhaLive = 1;
  var EN = function () { return window.MIGLANG === "en"; };
  var T = function (ar, en) { return EN() ? en : ar; };
  var SDK_V = "4.29.1", SDK_SRI = "sha384-S+prKbl1DuQHFJl/uMWM/WVzZuZuToG2n+SqaNi51unIiPRH746eVdsfYGdAyYPf";
  var SDK_URLS = ["https://cdn.jsdelivr.net/npm/@anam-ai/js-sdk@" + SDK_V + "/dist/umd/anam.js", "https://unpkg.com/@anam-ai/js-sdk@" + SDK_V + "/dist/umd/anam.js"];
  var API = "/api/sheikha/session", FIG = "img/sheikha-stand.webp";
  var st = { client: null, busy: false, live: false };
  var ss = function (k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } };
  var RM = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);

  var css = ""
    + ".shk{position:fixed;z-index:61;left:0;bottom:0;pointer-events:none;font-family:inherit}"
    + ".shk *{box-sizing:border-box}"
    + ".shk-fig{display:block;pointer-events:auto;cursor:pointer;height:clamp(230px,36vh,400px);width:auto;border:0;padding:0;background:none;margin:0 0 0 6px;transform-origin:50% 100%;filter:drop-shadow(0 10px 18px rgba(0,0,0,.28))}"
    + ".shk-fig img{height:100%;width:auto;display:block}"
    + ".shk-breathe{animation:shkB 4.6s ease-in-out infinite}"
    + "@keyframes shkB{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-3px) scale(1.008)}}"
    + ".shk-dot{position:absolute;left:calc(6px + 18%);bottom:14px;display:flex;align-items:center;gap:6px;background:#fff;color:#0F172A;border-radius:20px;padding:4px 10px 4px 8px;font:700 12px/1 inherit;font-family:inherit;box-shadow:0 3px 10px rgba(0,0,0,.18);pointer-events:auto;cursor:pointer;border:0}"
    + ".shk-dot i{width:9px;height:9px;border-radius:50%;background:#22C55E;display:block}"
    + ".shk-bub{position:absolute;bottom:clamp(120px,20vh,230px);left:calc(clamp(230px,36vh,400px) * .62);width:min(380px,calc(100vw - 24px));background:#fff;color:#0F172A;border-radius:18px;box-shadow:0 12px 36px rgba(0,0,0,.22);padding:16px 16px 14px;pointer-events:auto}"
    + ".shk-bub[hidden]{display:none}"
    + ".shk-bub:before{content:'';position:absolute;left:-9px;bottom:34px;border:10px solid transparent;border-right-color:#fff;border-left:0}"
    + ".shk-bub p{margin:0 28px 12px 4px;font-size:15.5px;line-height:1.75}"
    + ".shk-bx{position:absolute;top:8px;right:8px;width:28px;height:28px;border-radius:50%;border:0;background:#F1F5F9;color:#475569;font-size:15px;cursor:pointer;line-height:28px;padding:0}"
    + ".shk[dir=rtl] .shk-bx{right:auto;left:8px}"
    + ".shk-big{display:block;width:100%;min-height:48px;border:0;border-radius:14px;background:#005A2B;color:#fff;font:800 17px/1.2 inherit;font-family:inherit;cursor:pointer;margin-bottom:8px}"
    + ".shk-big.pulse{animation:shkP 1.2s ease-in-out 3}"
    + "@keyframes shkP{0%,100%{box-shadow:0 0 0 0 rgba(0,90,43,.45)}50%{box-shadow:0 0 0 9px rgba(0,90,43,0)}}"
    + ".shk-row{display:flex;gap:8px}"
    + ".shk-row button{flex:1;min-height:40px;border:0;border-radius:12px;font:700 14px/1.2 inherit;font-family:inherit;cursor:pointer}"
    + ".shk-chat{background:#F1F5F9;color:#0F172A}.shk-reg{background:#FDECEC;color:#B91C1C}"
    + ".shk-live{position:absolute;left:4px;bottom:0;width:clamp(230px,25vw,340px);pointer-events:auto}"
    + ".shk-live[hidden]{display:none}"
    + ".shk-vw{position:relative;width:100%;aspect-ratio:3/4;-webkit-mask-image:radial-gradient(ellipse 72% 78% at 50% 46%,#000 58%,transparent 100%);mask-image:radial-gradient(ellipse 72% 78% at 50% 46%,#000 58%,transparent 100%);background:center/cover no-repeat}"
    + ".shk-vw video{width:100%;height:100%;object-fit:cover;display:block}"
    + ".shk-vw.key{aspect-ratio:auto;height:clamp(250px,40vh,440px);-webkit-mask-image:linear-gradient(to right,transparent 0,#000 7%,#000 93%,transparent 100%);mask-image:linear-gradient(to right,transparent 0,#000 7%,#000 93%,transparent 100%);background:none!important}"
    + ".shk-vw.key video{position:absolute;width:2px;height:2px;opacity:0;pointer-events:none}"
    + ".shk-cv{display:none;height:100%;width:auto;filter:drop-shadow(0 10px 18px rgba(0,0,0,.28))}"
    + ".shk-vw.key .shk-cv{display:block}"
    + ".shk-live.k{width:auto}"
    + ".shk-ctl{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);display:flex;gap:8px;white-space:nowrap}"
    + ".shk-ctl button{border:0;border-radius:22px;padding:9px 15px;font:700 13px/1 inherit;font-family:inherit;cursor:pointer;box-shadow:0 3px 10px rgba(0,0,0,.25)}"
    + ".shk-end{background:#DC2626;color:#fff}.shk-mic{background:#fff;color:#0F172A}"
    + ".shk-msg{position:absolute;left:8%;right:8%;bottom:58px;text-align:center;background:rgba(255,255,255,.95);color:#0F172A;border-radius:12px;padding:8px 10px;font-size:13.5px;line-height:1.55;box-shadow:0 4px 14px rgba(0,0,0,.18)}"
    + ".shk-msg:empty{display:none}"
    + ".shk-ai{position:absolute;top:10%;left:50%;transform:translateX(-50%);background:rgba(15,23,42,.72);color:#fff;border-radius:12px;padding:3px 9px;font-size:11px;white-space:nowrap}"
    + ".shk.r{left:auto;right:0}.shk.r .shk-fig{margin:0 6px 0 0}.shk.r .shk-dot{left:auto;right:calc(6px + 18%)}"
    + ".shk.r .shk-bub{left:auto;right:calc(clamp(230px,36vh,400px) * .62)}"
    + ".shk.r .shk-bub:before{left:auto;right:-9px;border-right-color:transparent;border-left:10px solid #fff;border-right:0}"
    + ".shk.r .shk-live{left:auto;right:4px}"
    + "@media (max-width:640px){.shk-fig{height:205px}.shk-bub,.shk.r .shk-bub{position:fixed;left:12px;right:12px;width:auto;bottom:214px}.shk-bub:before{display:none}.shk-dot{bottom:8px}.shk-live{width:70vw}}"
    + "@media (prefers-reduced-motion:reduce){.shk-breathe,.shk-big.pulse{animation:none}}";
  var sEl = document.createElement("style"); sEl.textContent = css; document.head.appendChild(sEl);

  var root = document.createElement("div");
  root.className = "shk"; root.setAttribute("translate", "no");
  root.innerHTML = '<button type="button" class="shk-fig' + (RM ? "" : " shk-breathe") + '"><img src="' + FIG + '" alt="" width="560" height="750" decoding="async"></button>'
    + '<button type="button" class="shk-dot"><i></i><span></span></button>'
    + '<div class="shk-bub" hidden role="dialog"><button type="button" class="shk-bx" aria-label="✕">✕</button><p></p>'
    + '<button type="button" class="shk-big"></button><div class="shk-row"><button type="button" class="shk-chat"></button><button type="button" class="shk-reg"></button></div></div>'
    + '<div class="shk-live" hidden><div class="shk-vw" style="background-image:url(' + FIG + ')"><video id="shk-video" autoplay playsinline></video><canvas class="shk-cv"></canvas>'
    + '<span class="shk-ai"></span><div class="shk-msg"></div><div class="shk-ctl"></div></div></div>';
  var q = function (s) { return root.querySelector(s); };
  var fig = q(".shk-fig"), dot = q(".shk-dot"), bub = q(".shk-bub"), big = q(".shk-big"), live = q(".shk-live"), vw = q(".shk-vw"), vid = q("video"), cv = q(".shk-cv"), msg = q(".shk-msg"), ctl = q(".shk-ctl");

  /* The live avatar stands on a plain chroma-green background: each frame is drawn into the canvas with the green made transparent
     (soft edge + green spill removed), so Sheikha stands on the page itself while she talks. The canvas is about 420 px tall; a frame
     costs a few milliseconds. If a frame cannot be read, the plain video with faded edges is shown instead. */
  var K = { on: false, raf: 0, ctx: null, w: 0, h: 0 };
  function keyFrame() {
    K.raf = 0;
    if (!K.on) return;
    if (vid.readyState >= 2 && vid.videoWidth) {
      var vw0 = vid.videoWidth, vh0 = vid.videoHeight, sx = Math.round(vw0 * 0.14), sw = vw0 - 2 * sx;
      var H = Math.min(420, vh0), W = Math.round(sw * H / vh0);
      if (W !== K.w || H !== K.h) { cv.width = W; cv.height = H; K.w = W; K.h = H; }
      try {
        K.ctx.drawImage(vid, sx, 0, sw, vh0, 0, 0, W, H);
        var im = K.ctx.getImageData(0, 0, W, H), d = im.data, i, r, g, b, m, x;
        for (i = 0; i < d.length; i += 4) {
          r = d[i]; g = d[i + 1]; b = d[i + 2]; m = r > b ? r : b; x = g - m;
          if (x > 70) d[i + 3] = 0;
          else if (x > 22) { d[i + 3] = Math.round(255 * (70 - x) / 48); d[i + 1] = m; }
          else if (x > 0) d[i + 1] = m;
        }
        K.ctx.putImageData(im, 0, 0);
      } catch (e) { keyOff(); return; }
    }
    K.raf = requestAnimationFrame(keyFrame);
  }
  function keyOn() {
    if (K.on || !cv.getContext || !window.requestAnimationFrame) return;
    try { K.ctx = cv.getContext("2d", { willReadFrequently: true }); } catch (e) { K.ctx = null; }
    if (!K.ctx) return;
    K.on = true; vw.className = "shk-vw key"; live.className = "shk-live k"; K.raf = requestAnimationFrame(keyFrame);
  }
  function keyOff() { K.on = false; if (K.raf) cancelAnimationFrame(K.raf); K.raf = 0; vw.className = "shk-vw"; live.className = "shk-live"; }

  function paint() {
    root.setAttribute("dir", EN() ? "ltr" : "rtl"); root.setAttribute("lang", EN() ? "en" : "ar"); root.className = EN() ? "shk r" : "shk";
    fig.setAttribute("aria-label", T("شيخة، مساعدة المنصة", "Sheikha, the platform's assistant"));
    q(".shk-dot span").textContent = T("شيخة", "Sheikha");
    q(".shk-bub p").textContent = T("حياكم الله في منصة صنع في الإمارات! 👋 أنا شيخة. تبي أدوّر لك على مصنع، ولا منتج، ولا مناقصة؟",
      "Welcome to Made in UAE Gate! 👋 I'm Sheikha. Shall I find you a factory, a product or a tender?");
    big.textContent = "🎥 " + T("اضغط هنا ونتكلم", "Tap here and let's talk");
    q(".shk-chat").textContent = "💬 " + T("اكتبلي", "Write to me");
    q(".shk-reg").textContent = "📝 " + T("سجّل مصنعك", "Register your factory");
    q(".shk-ai").textContent = T("مساعدة رقمية بالذكاء الاصطناعي", "AI digital assistant");
  }
  function openBub(pulse) { if (st.busy || st.live) return; bub.hidden = false; if (pulse && !RM) { big.classList.remove("pulse"); void big.offsetWidth; big.classList.add("pulse"); } }
  function shutBub() { bub.hidden = true; ss("shk-shut", "1"); }
  fig.onclick = function () { if (st.busy || st.live) return; if (bub.hidden) openBub(true); else shutBub(); };
  dot.onclick = function () { if (!st.busy && !st.live) openBub(true); };
  q(".shk-bx").onclick = shutBub;
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !bub.hidden) shutBub(); });
  big.onclick = start;
  /* 💬 «اكتبلي»: the platform's own WhatsApp (the same number as the site's header) */
  q(".shk-chat").onclick = function () { bub.hidden = true; window.open("https://wa.me/971569855558?text=" + encodeURIComponent(T("مرحبا، أبي أستفسر عن منصة صنع في الإمارات", "Hello, I have a question about Made in UAE Gate")), "_blank", "noopener"); };
  q(".shk-reg").onclick = function () { location.href = "register.html"; };

  function controls(mode) {
    ctl.innerHTML = mode === "live"
      ? '<button type="button" class="shk-mic">' + T("كتم المايك", "Mute") + '</button><button type="button" class="shk-end">' + T("إنهاء", "End") + "</button>"
      : '<button type="button" class="shk-end">' + T("إلغاء", "Cancel") + "</button>";
    var e = q(".shk-end"), m = q(".shk-mic");
    if (e) e.onclick = stop;
    if (m) m.onclick = function () {
      if (!st.client) return;
      try {
        if (m.getAttribute("data-off")) { st.client.unmuteInputAudio(); m.removeAttribute("data-off"); m.textContent = T("كتم المايك", "Mute"); }
        else { st.client.muteInputAudio(); m.setAttribute("data-off", "1"); m.textContent = T("شغّل المايك", "Unmute"); }
      } catch (x) {}
    };
  }
  function showLive(on) { live.hidden = !on; fig.style.visibility = on ? "hidden" : ""; dot.style.display = on ? "none" : ""; if (on) bub.hidden = true; }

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
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.sessionToken) { var e = new Error(j.code || "token"); e.code = j.code; throw e; } return j; }); });
  }
  function fail(code) {
    st.busy = false; st.live = false; st.client = null; showLive(false);
    var m = {
      sheikha_off: T("مكالمات شيخة بتشتغل قريب جداً.", "Calls with Sheikha are coming very soon."),
      rate_limited: T("جرّبت كذا مرة. حاول بعد شوي.", "Too many tries. Please try again a little later."),
      daily_cap: T("المكالمات اليوم وصلت حدها. حاول بكرة.", "Today's calls are full. Please try again tomorrow."),
      mic: T("محتاجين إذن المايكروفون عشان تكلّم شيخة.", "Sheikha needs microphone permission."),
      sdk: T("ما قدرنا نحمّل المكالمة. تأكد من الإنترنت وجرّب مرة ثانية.", "The call could not load. Check your connection and try again.")
    };
    q(".shk-bub p").textContent = m[code] || T("ما قدرنا نبدأ المكالمة. جرّب مرة ثانية.", "The call could not start. Please try again.");
    bub.hidden = false;
  }
  function start() {
    if (st.busy || st.live) return;
    st.busy = true; showLive(true); controls("connecting"); msg.textContent = T("لحظات، نوصلك بشيخة…", "One moment, connecting you to Sheikha…");
    Promise.all([token(), loadSdk()]).then(function (a) {
      if (!st.busy) return;
      var A = a[1], c;
      st.stand = a[0].stand === true;
      try { c = A.createClient(a[0].sessionToken, { metrics: { disableClientMetrics: true }, api: { retry: { maxAttempts: 1 } } }); } catch (e) { fail("start"); return; }
      st.client = c;
      var E = A.AnamEvent || {};
      var on = function (k, fn) { if (E[k]) c.addListener(E[k], function (x, y) { if (st.client !== c) return; try { fn(x, y); } catch (z) {} }); };
      on("MIC_PERMISSION_DENIED", function () { stop(); fail("mic"); });
      on("SESSION_READY", function () { st.busy = false; st.live = true; controls("live"); msg.textContent = ""; });
      on("VIDEO_PLAY_STARTED", function () { vw.style.backgroundImage = "none"; if (st.stand) keyOn(); });
      on("CONNECTION_CLOSED", function () { if (st.client === c) { keyOff(); st.client = null; st.live = false; st.busy = false; vw.style.backgroundImage = "url(" + FIG + ")"; showLive(false); paint(); openBub(false); } });
      var pr; try { pr = c.streamToVideoElement(vid.id); } catch (e) { pr = Promise.reject(e); }
      Promise.resolve(pr).then(null, function () { if (st.client === c) { stop(); fail("start"); } });
    }, function (e) { fail(e && e.code ? e.code : (e && e.message === "sdk" ? "sdk" : "start")); });
  }
  function stop() {
    var c = st.client; st.client = null; st.busy = false; st.live = false;
    if (c) { try { c.stopStreaming(); } catch (e) {} }
    keyOff();
    try { vid.srcObject = null; } catch (e) {}
    vw.style.backgroundImage = "url(" + FIG + ")"; msg.textContent = "";
    showLive(false);
  }
  window.addEventListener("pagehide", function () { if (st.client) stop(); });
  /* the language switch repaints the words */
  document.addEventListener("click", function (ev) { var t = ev.target; if (t && t.closest && t.closest("#lng")) setTimeout(paint, 50); });

  function mount() {
    paint(); document.body.appendChild(root);
    /* the invitation opens by itself once per tab session, a moment after the page settles; ✕ → never by itself again in this tab */
    if (!ss("shk-shut") && !ss("shk-invited")) setTimeout(function () { if (!ss("shk-shut")) { ss("shk-invited", "1"); openBub(true); } }, 2500);
  }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
  window.SHEIKHA_LIVE = { open: start, close: stop, invite: function () { openBub(true); }, state: function () { return { busy: st.busy, live: st.live }; } };
})();
