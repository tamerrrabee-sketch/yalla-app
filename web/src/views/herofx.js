/* Phase 14: light effects for the Home hero (.h14).
   - Gold dust: a few tiny glowing specks drifting up through the light, drawn on one canvas.
   - Parallax: on a mouse or trackpad, the photo and the sun glow shift a few pixels with the pointer.
   Both stop when the hero is off screen or the tab is hidden, and neither runs when the visitor
   asks for reduced motion. Purely decorative: the canvas is aria-hidden and nothing depends on it. */
let cur = null, raf = 0, io = null, onVis = null;
// own random source, so the effect never shifts the app's Math.random sequence (tests seed it)
let sd = 20261217; const rnd = () => (sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296;

function stop() { if (raf) cancelAnimationFrame(raf); raf = 0; }

/** @param {HTMLElement} sec */
function dust(sec) {
  const cv = /** @type {HTMLCanvasElement|null} */ (sec.querySelector('.h14dust'));
  const x = cv && cv.getContext('2d');
  if (!cv || !x) return;
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  let W = 0, H = 0, P = [];
  const size = () => {
    const r = sec.getBoundingClientRect(); W = r.width; H = r.height;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); x.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = W < 600 ? 22 : 42;
    P = Array.from({ length: n }, () => spawn(true));
  };
  const rtl = document.documentElement.dir === 'rtl';
  // specks gather on the photo side (right on wide screens, top on phones)
  const spawn = first => {
    const wide = W >= 1000, side = wide ? (rtl ? rnd() * W * .62 : W * .38 + rnd() * W * .62) : rnd() * W;
    return { x: side, y: first ? rnd() * H : H + 6, r: .5 + rnd() * 1.5, v: .12 + rnd() * .32,
      ph: rnd() * 6.28, sw: .3 + rnd() * .7, a: .25 + rnd() * .55 };
  };
  size();
  const ro = new ResizeObserver(() => size()); ro.observe(sec);
  let last = performance.now();
  const tick = now => {
    const dt = Math.min(48, now - last) / 16.7; last = now;
    x.clearRect(0, 0, W, H);
    for (let i = 0; i < P.length; i++) {
      const p = P[i]; p.y -= p.v * dt; p.ph += .02 * dt; p.x += Math.sin(p.ph) * p.sw * .25 * dt;
      if (p.y < -8) { P[i] = spawn(false); continue; }
      const tw = .55 + .45 * Math.sin(p.ph * 2.3), al = p.a * tw * Math.min(1, (H - p.y) / 60);
      const g = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 4);
      g.addColorStop(0, `rgba(255,226,160,${al})`); g.addColorStop(.35, `rgba(232,190,110,${al * .45})`); g.addColorStop(1, 'rgba(201,154,67,0)');
      x.fillStyle = g; x.beginPath(); x.arc(p.x, p.y, p.r * 4, 0, 6.283); x.fill();
    }
    raf = requestAnimationFrame(tick);
  };
  const run = () => { if (!raf && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(tick); } };
  io = new IntersectionObserver(es => { es[0].isIntersecting ? run() : stop(); }); io.observe(sec);
  onVis = () => { document.hidden ? stop() : (cur && cur.isConnected && run()); };
  document.addEventListener('visibilitychange', onVis);
  // the section is replaced on each render; clean up then
  const mo = new MutationObserver(() => { if (!sec.isConnected) { stop(); ro.disconnect(); io && io.disconnect(); mo.disconnect(); onVis && document.removeEventListener('visibilitychange', onVis); } });
  mo.observe(document.body, { childList: true, subtree: true });
}

/** @param {HTMLElement} sec */
function parallax(sec) {
  if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return;
  let pend = 0, px = 0, py = 0;
  sec.addEventListener('pointermove', e => {
    const r = sec.getBoundingClientRect(); px = (e.clientX - r.left) / r.width - .5; py = (e.clientY - r.top) / r.height - .5;
    if (!pend) pend = requestAnimationFrame(() => { pend = 0; sec.style.setProperty('--px', px.toFixed(3)); sec.style.setProperty('--py', py.toFixed(3)); });
  });
  sec.addEventListener('pointerleave', () => { sec.style.setProperty('--px', '0'); sec.style.setProperty('--py', '0'); });
}

export function start() {
  const sec = /** @type {HTMLElement|null} */ (document.querySelector('.h14'));
  if (!sec || sec === cur) return;
  stop(); if (io) io.disconnect();
  cur = sec;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  sec.classList.add('fx');
  dust(sec); parallax(sec);
}
