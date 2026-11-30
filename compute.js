// The compute strip in the hero: a band 2 cells wide, like the compute band of Mr Klanky (effect "Random").
// A few cells light each frame and fade over LIFE frames. It draws on a canvas.
// It stops when the strip is off screen or the tab is hidden. With reduced motion, it shows one still frame.
(() => {
  const strip = document.querySelector(".compute-strip");
  if (!strip) return;
  const CELL = 10, LIFE = 7, FRAME_MS = 90;
  const canvas = document.createElement("canvas");
  strip.appendChild(canvas);
  const ctx = canvas.getContext("2d");
  const css = getComputedStyle(strip);
  const on = css.getPropertyValue("--cell-on").trim() || "#00ff41";
  const off = css.getPropertyValue("--cell-off").trim() || "rgba(255,255,255,0.06)";
  const hot = css.getPropertyValue("--cell-hot").trim() || "#b9ffcb";
  let cols = 0, rows = 0, life = [], timer = 0, visible = true;

  function resize() {
    const dpr = window.devicePixelRatio || 1, w = strip.clientWidth, h = strip.clientHeight;
    const nc = Math.floor(w / CELL), nr = Math.floor(h / CELL);
    canvas.width = nc * CELL * dpr; canvas.height = nr * CELL * dpr;
    canvas.style.width = nc * CELL + "px"; canvas.style.height = nr * CELL + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (nc !== cols || nr !== rows) { cols = nc; rows = nr; life = new Array(cols * rows).fill(0); }
    draw();
  }

  function tick() {
    const n = cols * rows;
    for (let i = 0; i < n; i++) if (life[i] > 0) life[i]--;
    for (let k = 0; k < Math.max(2, Math.round(n / 40)); k++) life[Math.floor(Math.random() * n)] = LIFE;
    draw();
  }

  function draw() {
    ctx.clearRect(0, 0, cols * CELL, rows * CELL);
    for (let i = 0; i < cols * rows; i++) {
      const x = (i % cols) * CELL + 1, y = Math.floor(i / cols) * CELL + 1, l = life[i];
      if (l === LIFE) { ctx.globalAlpha = 1; ctx.fillStyle = hot; }
      else if (l > 0) { ctx.globalAlpha = 0.2 + 0.8 * l / LIFE; ctx.fillStyle = on; }
      else { ctx.globalAlpha = 1; ctx.fillStyle = off; }
      ctx.fillRect(x, y, CELL - 2, CELL - 2);
    }
    ctx.globalAlpha = 1;
  }

  function run() {
    const go = visible && !document.hidden && !matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (go && !timer) timer = setInterval(tick, FRAME_MS);
    if (!go && timer) { clearInterval(timer); timer = 0; }
  }

  new ResizeObserver(resize).observe(strip);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; run(); }).observe(strip);
  document.addEventListener("visibilitychange", run);
  resize();
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { for (let k = 0; k < LIFE; k++) tick(); }
  run();
})();
