// Password gate. This is NOT security: the check runs in the browser, and the repo and its history are public.
// It keeps casual visitors out. Only SHA-256 hashes are here, never a password or a code.
// Unlock: the password, or a share link "?k=<code>". The browser remembers the unlock (localStorage).
// Make a share code: scripts/new-code.py "<who>". Revoke a code: delete its line in CODES.
// Change the password: scripts/new-code.py --password.
(function () {
  var PW_HASH = "725b6dde716bfa84ef46e0ae23b3572fd5c02fc0c6a355b53e86a601923bd1c7";
  // The share codes: SHA-256 of the code, and who got it.
  var CODES = {
    // codes:start
    "4ca91407efd2dd22db59430dd4e30667ba8459b3c9329bec144646c77f3f232f": "Carson",
    // codes:end
  };
  var KEY = "aitg-unlock";
  var EMAIL = "carson.gross@montana.edu";
  if (location.protocol === "file:" || location.hostname === "localhost" || location.hostname === "127.0.0.1") return;

  var store = {
    get: function () { try { return localStorage.getItem(KEY); } catch (e) { return null; } },
    set: function (v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  };
  var valid = function (h) { return !!h && (h === PW_HASH || Object.prototype.hasOwnProperty.call(CODES, h)); };
  if (valid(store.get())) return;

  var hex = function (buf) {
    return Array.prototype.map.call(new Uint8Array(buf), function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
  };
  var sha = function (text) {
    if (!window.crypto || !crypto.subtle) return Promise.resolve("");
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)).then(hex);
  };

  var root = document.documentElement;
  root.classList.add("aitg-locked");
  var css = [
    "html.aitg-locked, html.aitg-locked body { background: #04060d !important; overflow: hidden !important; }",
    "html.aitg-locked body > :not(#aitg-lock) { display: none !important; }",
    "#aitg-lock { position: fixed; inset: 0; z-index: 2147483647; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 26px; padding: 24px;",
    "  background: radial-gradient(ellipse at 50% 42%, #14234f 0%, #070b1a 55%, #02030a 100%); color: #c9d2ea;",
    "  font: 15px/1.5 ui-monospace, 'SF Mono', Menlo, Consolas, monospace; letter-spacing: 0.04em; }",
    "#aitg-lock canvas { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }",
    "#aitg-lock > :not(canvas) { position: relative; }",
    "#aitg-lock .mark { display: flex; flex-direction: column; align-items: center; opacity: 0; animation: aitg-in 2.4s ease-out 0.2s forwards; }",
    "#aitg-lock .mark img { width: min(220px, 52vw); animation: aitg-float 4s cubic-bezier(0.45, 0, 0.55, 1) infinite, aitg-glow 4s ease-in-out infinite; }",
    "#aitg-lock .mark::after { content: ''; width: 40%; height: 16px; margin-top: 4px; border-radius: 50%; background: radial-gradient(closest-side, rgba(244, 180, 37, 0.35), transparent); animation: aitg-shadow 4s cubic-bezier(0.45, 0, 0.55, 1) infinite; }",
    "@keyframes aitg-float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-14px); } }",
    "@keyframes aitg-glow { 0%, 100% { filter: drop-shadow(0 0 10px rgba(244, 180, 37, 0.25)); } 50% { filter: drop-shadow(0 0 28px rgba(244, 180, 37, 0.6)); } }",
    "@keyframes aitg-shadow { 0%, 100% { transform: scaleX(1); opacity: 0.9; } 50% { transform: scaleX(0.75); opacity: 0.45; } }",
    "@keyframes aitg-in { to { opacity: 1; } }",
    "#aitg-lock .line { min-height: 1.5em; margin: 0; color: #8f9bc0; text-align: center; }",
    "#aitg-lock .line::after { content: '_'; margin-left: 2px; color: #f4b425; animation: aitg-blink 1s steps(1) infinite; }",
    "@keyframes aitg-blink { 50% { opacity: 0; } }",
    "#aitg-lock form { display: flex; align-items: center; gap: 10px; opacity: 0; animation: aitg-in 1.2s ease-out 2.6s forwards; }",
    "#aitg-lock input { font: inherit; letter-spacing: 0.3em; text-align: center; width: 230px; padding: 8px 4px; border: 0; border-bottom: 1px solid rgba(201, 210, 234, 0.35); background: transparent; color: #f2f4fb; caret-color: #f4b425; outline: none; transition: border-color 0.3s; }",
    "#aitg-lock input:focus { border-color: #f4b425; }",
    "#aitg-lock input::placeholder { color: rgba(201, 210, 234, 0.35); letter-spacing: 0.2em; }",
    "#aitg-lock button { font: inherit; padding: 6px 10px; border: 1px solid rgba(244, 180, 37, 0.5); border-radius: 2px; background: transparent; color: #f4b425; cursor: pointer; transition: background 0.3s; }",
    "#aitg-lock button:hover, #aitg-lock button:focus-visible { background: rgba(244, 180, 37, 0.12); outline: none; }",
    "#aitg-lock .err { min-height: 1.5em; margin: -10px 0 0; color: #e0796f; font-size: 13px; }",
    "#aitg-lock.shake form { animation: aitg-shake 0.4s; opacity: 1; }",
    "@keyframes aitg-shake { 20%, 60% { transform: translateX(-6px); } 40%, 80% { transform: translateX(6px); } }",
    "#aitg-lock .contact { position: absolute; bottom: 22px; margin: 0; font-size: 12px; color: rgba(201, 210, 234, 0.45); opacity: 0; animation: aitg-in 1.5s ease-out 3.4s forwards; }",
    "#aitg-lock .contact a { color: rgba(244, 180, 37, 0.75); text-decoration: none; border-bottom: 1px dotted rgba(244, 180, 37, 0.5); }",
    "#aitg-lock .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }",
    "#aitg-lock.open { animation: aitg-out 0.7s ease-in forwards; }",
    "@keyframes aitg-out { to { opacity: 0; transform: scale(1.04); } }",
    "@media (prefers-reduced-motion: reduce) { #aitg-lock *, #aitg-lock *::after { animation: none !important; opacity: 1 !important; } }"
  ].join("\n");
  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  var unlock = function (h) {
    store.set(h);
    var lock = document.getElementById("aitg-lock");
    var done = function () { root.classList.remove("aitg-locked"); if (lock) lock.remove(); };
    if (!lock) return done();
    lock.classList.add("open");
    setTimeout(done, 700);
  };

  // Slow gold and blue dust that drifts up.
  var dust = function (canvas) {
    var ctx = canvas.getContext("2d");
    if (!ctx || (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)) return;
    var dpr = window.devicePixelRatio || 1, w = 0, h = 0, motes = [];
    var size = function () { w = canvas.clientWidth; h = canvas.clientHeight; canvas.width = w * dpr; canvas.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); };
    size();
    window.addEventListener("resize", size);
    for (var i = 0; i < 90; i++) {
      motes.push({ x: Math.random() * w, y: Math.random() * h, r: Math.random() * 1.6 + 0.3, v: Math.random() * 0.25 + 0.05,
        p: Math.random() * Math.PI * 2, gold: Math.random() < 0.3 });
    }
    var tick = function (t) {
      if (!canvas.isConnected) return;
      ctx.clearRect(0, 0, w, h);
      motes.forEach(function (m) {
        m.y -= m.v; m.x += Math.sin(t / 3000 + m.p) * 0.15;
        if (m.y < -4) { m.y = h + 4; m.x = Math.random() * w; }
        var a = 0.25 + 0.35 * (0.5 + 0.5 * Math.sin(t / 900 + m.p));
        ctx.beginPath(); ctx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
        ctx.fillStyle = m.gold ? "rgba(244,180,37," + a + ")" : "rgba(160,180,240," + a * 0.8 + ")";
        ctx.fill();
      });
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };

  // The line types itself, one letter at a time.
  var type = function (el, text) {
    var i = 0;
    var step = function () { el.textContent = text.slice(0, ++i); if (i < text.length) setTimeout(step, 55 + Math.random() * 60); };
    setTimeout(step, 1400);
  };

  var show = function () {
    if (!document.body || document.getElementById("aitg-lock") || valid(store.get())) return;
    var lock = document.createElement("div");
    lock.id = "aitg-lock";
    lock.innerHTML =
      '<canvas aria-hidden="true"></canvas>' +
      '<div class="mark" aria-hidden="true"><img src="/assets/wordmark.svg" alt=""></div>' +
      '<p class="line" aria-hidden="true"></p>' +
      '<form><label for="aitg-pw" class="sr">Password</label>' +
      '<input id="aitg-pw" type="password" placeholder="speak the word" autocomplete="current-password" spellcheck="false">' +
      '<button type="submit" aria-label="Enter">&#8594;</button></form>' +
      '<p class="err" role="alert"></p>' +
      '<p class="contact">seeking entry? <a href="mailto:' + EMAIL + '?subject=AITG">' + EMAIL + '</a></p>';
    document.body.appendChild(lock);
    dust(lock.querySelector("canvas"));
    type(lock.querySelector(".line"), "something is being built here.");
    var input = lock.querySelector("input");
    var err = lock.querySelector(".err");
    setTimeout(function () { input.focus(); }, 2700);
    lock.querySelector("form").addEventListener("submit", function (e) {
      e.preventDefault();
      sha(input.value).then(function (h) {
        if (h === PW_HASH) return unlock(h);
        err.textContent = "not yet.";
        lock.classList.remove("shake"); void lock.offsetWidth; lock.classList.add("shake");
        input.select();
      });
    });
  };

  // A share link: "?k=<code>". If the code is in CODES, remember it and remove it from the address bar.
  var m = /(?:^|[?&])k=([^&#]+)/.exec(location.search);
  if (m) {
    sha(decodeURIComponent(m[1])).then(function (h) {
      if (!Object.prototype.hasOwnProperty.call(CODES, h)) return;
      var rest = location.search.replace(/([?&])k=[^&#]*&?/, "$1").replace(/[?&]$/, "");
      try { history.replaceState(null, "", location.pathname + rest + location.hash); } catch (e) {}
      unlock(h);
    });
  }

  if (document.body) show();
  else document.addEventListener("DOMContentLoaded", show);
})();
