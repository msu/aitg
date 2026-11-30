// The compute strip in the hero: a band 2 cells wide, like the compute band of Mr Klanky (effect "Random").
// A few cells light each frame and fade over LIFE frames. Each cell is an element, as in Mr Klanky, so the browser
// draws it sharp at any zoom (a canvas can blur at a fractional pixel ratio).
// It stops when the strip is off screen or the tab is hidden. With reduced motion, it shows one still frame.
(() => {
  const strip = document.querySelector(".compute-strip");
  if (!strip) return;
  const CELL = 10, LIFE = 7, FRAME_MS = 90;
  let cells = [], life = [], timer = 0, visible = true;

  function resize() {
    const cols = Math.max(1, Math.floor(strip.clientWidth / CELL));
    const n = cols * Math.floor(strip.clientHeight / CELL);
    strip.style.setProperty("--cols", cols);
    while (cells.length < n) { const i = document.createElement("i"); strip.appendChild(i); cells.push(i); life.push(0); }
    while (cells.length > n) { cells.pop().remove(); life.pop(); }
  }

  function tick() {
    const n = cells.length;
    for (let i = 0; i < n; i++) if (life[i] > 0) life[i]--;
    for (let k = 0; k < Math.max(2, Math.round(n / 40)); k++) life[Math.floor(Math.random() * n)] = LIFE;
    for (let i = 0; i < n; i++) {
      const l = life[i], c = cells[i];
      c.className = l === LIFE ? "is-hot" : l > 0 ? "is-on" : "";
      c.style.opacity = l > 0 && l < LIFE ? String(0.25 + 0.75 * l / LIFE) : "";
    }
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
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) for (let k = 0; k < LIFE; k++) tick();
  run();
})();
