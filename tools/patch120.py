# v1.14 (Nam 06:04): the Vô song fire burns INSIDE the button (over the picture, under the frame), text stays clear
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:60], c); s = s.replace(a, b)
rep(".cc-dbt.d2.fire .fx { position: absolute; left: -4%; right: -4%; top: -34%; bottom: -12%; width: 108%; height: 146%; z-index: 0; pointer-events: none; }",
    ".cc-dbt.d2.fire .fx { position: absolute; left: 5.5%; top: 13%; width: 89%; height: 70%; z-index: 2; pointer-events: none; mix-blend-mode: screen; border-radius: 4px; }")
i = s.index('function fireFx(cv) {'); j = s.index("if (!matchMedia('(prefers-reduced-motion: reduce)').matches) new MutationObserver(")
FX = r"""function fireFx(cv) {
  // v1.14: flames rise from the bottom of the panel inside the frame; the text band in the middle is kept clearer
  if (cv.dataset.on) return; cv.dataset.on = 1;
  const g = cv.getContext('2d'), dpr = Math.min(2, window.devicePixelRatio || 1);
  let W = 0, H = 0, P = [], last = performance.now();
  const size = () => { const r = cv.getBoundingClientRect(); W = Math.max(1, Math.round(r.width * dpr)); H = Math.max(1, Math.round(r.height * dpr)); if (cv.width !== W) cv.width = W; if (cv.height !== H) cv.height = H; };
  const spawn = hot => {
    const big = Math.random() < .75;
    P.push({ x: Math.random() * W, y: H * (1.02 + Math.random() * .06), vx: (Math.random() - .5) * H * .006,
      vy: -(.4 + Math.random() * .5) * H * .018 * (big ? 1 : 1.5) * (hot > 1 ? 1.15 : 1),
      r: (big ? .16 + Math.random() * .14 : .05) * H, life: 0, max: big ? .55 + Math.random() * .5 : .9 + Math.random() * .6, spark: !big });
  };
  const col = (t, a) => t < .18 ? `rgba(255,210,110,${a})` : t < .42 ? `rgba(255,140,20,${a})` : t < .72 ? `rgba(220,50,0,${a * .8})` : `rgba(110,15,0,${a * .4})`;
  const tick = now => {
    if (!cv.isConnected) return;
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    size();
    const hot = cv.closest('.on') ? 1.25 : 1;
    for (let i = 0, n = Math.round(40 * hot * dt * 10); i < n; i++) spawn(hot);
    g.clearRect(0, 0, W, H); g.globalCompositeOperation = 'lighter';
    P = P.filter(p => (p.life += dt) < p.max && p.y > -p.r);
    for (const p of P) {
      const t = p.life / p.max;
      p.x += p.vx * dt * 30 + Math.sin(now / 140 + p.y * .06 + p.r) * .5 * dpr; p.y += p.vy * dt * 30;
      if (p.spark) { g.fillStyle = `rgba(255,214,120,${.9 * (1 - t)})`; g.fillRect(p.x, p.y, 1.5 * dpr, 1.5 * dpr); continue; }
      const r = p.r * (1 - t * .65);
      g.save(); g.translate(p.x, p.y); g.scale(.7, 1.45);
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, r);
      gr.addColorStop(0, col(t, .2 * (1 - t * .7) * hot)); gr.addColorStop(.6, col(Math.min(1, t + .25), .18 * (1 - t))); gr.addColorStop(1, col(1, 0));
      g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r, 0, 6.283); g.fill(); g.restore();
    }
    // keep the name readable: fade the fire where the text sits, and towards the top
    g.globalCompositeOperation = 'destination-out';
    g.save(); g.translate(W * .52, H * .42); g.scale(1, .42);
    const tx = g.createRadialGradient(0, 0, 0, 0, 0, W * .24); tx.addColorStop(0, 'rgba(0,0,0,.8)'); tx.addColorStop(.7, 'rgba(0,0,0,.45)'); tx.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = tx; g.beginPath(); g.arc(0, 0, W * .24, 0, 6.283); g.fill(); g.restore();
    const top = g.createLinearGradient(0, 0, 0, H); top.addColorStop(0, 'rgba(0,0,0,.85)'); top.addColorStop(.45, 'rgba(0,0,0,.25)'); top.addColorStop(.7, 'rgba(0,0,0,0)');
    g.fillStyle = top; g.fillRect(0, 0, W, H);
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
"""
s = s[:i] + FX + s[j:]
rep("const GAME_VER = '1.13'", "const GAME_VER = '1.14'")
open(p, 'w', encoding='utf-8').write(s)
