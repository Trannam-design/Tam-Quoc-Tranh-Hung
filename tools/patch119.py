# v1.12 (Nam 04:26): blazing fire effect on the Vô song difficulty button (key 'veryhard')
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:60], c); s = s.replace(a, b)
rep("""if (UIP2['d_' + k]) return `<button class="cc-dbt d2${k === cur ? ' on' : ''}" data-a="diff" data-v="${k}" aria-pressed="${k === cur}" aria-label="${esc(l.name)}"><img""",
    """if (UIP2['d_' + k]) return `<button class="cc-dbt d2${k === 'veryhard' ? ' fire' : ''}${k === cur ? ' on' : ''}" data-a="diff" data-v="${k}" aria-pressed="${k === cur}" aria-label="${esc(l.name)}">${k === 'veryhard' ? '<canvas class="fx" aria-hidden="true"></canvas>' : ''}<img""")
CSS = """
/* v1.12 (Nam): Vô song burns */
.cc-dbt.d2.fire { position: relative; isolation: isolate; filter: none; }
.cc-dbt.d2.fire img { position: relative; z-index: 1; filter: brightness(.86) saturate(.9); animation: vsGlow 1.6s ease-in-out infinite alternate; }
.cc-dbt.d2.fire.on img { filter: none; }
.cc-dbt.d2.fire .fx { position: absolute; left: -4%; right: -4%; top: -34%; bottom: -12%; width: 108%; height: 146%; z-index: 0; pointer-events: none; }
@keyframes vsGlow { from { filter: brightness(.86) saturate(.9) drop-shadow(0 0 3px #ff6a00aa); } to { filter: brightness(.95) saturate(1) drop-shadow(0 0 9px #ff8a1ccc); } }
.cc-dbt.d2.fire.on img { animation-name: vsGlowOn; }
@keyframes vsGlowOn { from { filter: drop-shadow(0 0 5px #ff7a10) drop-shadow(0 0 2px #fff3c4); } to { filter: drop-shadow(0 0 12px #ff5a00) drop-shadow(0 0 3px #ffe9a8); } }
@media (prefers-reduced-motion: reduce) { .cc-dbt.d2.fire img { animation: none; } }
</style>"""
rep('</style>', CSS)
JS = r"""
// v1.12 (Nam): fire around the Vô song button; runs only while that canvas is on screen
function fireFx(cv) {
  if (cv.dataset.on) return; cv.dataset.on = 1;
  const g = cv.getContext('2d'), dpr = Math.min(2, window.devicePixelRatio || 1);
  let W = 0, H = 0, P = [], last = performance.now(), on = cv.closest('.on');
  const size = () => { const r = cv.getBoundingClientRect(); W = Math.max(1, Math.round(r.width * dpr)); H = Math.max(1, Math.round(r.height * dpr)); if (cv.width !== W) cv.width = W; if (cv.height !== H) cv.height = H; };
  // the button sits from x .037..963 and y .233..918 of the canvas (see CSS insets)
  const bx0 = .037, bx1 = .963, by0 = .233, by1 = .918;
  const spawn = () => {
    const u = Math.random(), hot = cv.closest('.on') ? 1.35 : 1;
    let x, y, side;
    // flames burn behind the frame: they show around its edges and lick up past the top
    if (u < .55) { x = bx0 + .03 + (bx1 - bx0 - .06) * Math.random(); y = by0 + .07 + Math.random() * .06; side = 0; }
    else { x = Math.random() < .5 ? bx0 + .015 : bx1 - .015; y = by0 + (by1 - by0) * (.2 + .8 * Math.random()); side = x < .5 ? -1 : 1; }
    const s = (u < .55 ? 1.25 : 1) * hot;
    P.push({ x: x * W, y: y * H, vx: (side * .5 + (Math.random() - .5) * .25) * H * .02, vy: -(.6 + Math.random() * .8) * H * .02 * s,
      r: (.05 + Math.random() * .06) * H * s, life: 0, max: .4 + Math.random() * .45, spark: Math.random() < .1 });
  };
  const col = (t, a) => t < .15 ? `rgba(255,236,150,${a})` : t < .4 ? `rgba(255,150,20,${a})` : t < .7 ? `rgba(230,60,0,${a * .85})` : `rgba(120,20,5,${a * .5})`;
  const tick = now => {
    if (!cv.isConnected) return;
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    size();
    const hot = cv.closest('.on') ? 1.6 : 1;
    for (let i = 0, n = Math.round(90 * hot * dt * 10); i < n; i++) spawn();
    g.clearRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
    P = P.filter(p => (p.life += dt) < p.max);
    for (const p of P) {
      const t = p.life / p.max;
      p.x += p.vx * dt * 30 + Math.sin(now / 160 + p.y * .05) * .4 * dpr; p.y += p.vy * dt * 30; p.vy *= .995;
      if (p.spark) { g.fillStyle = `rgba(255,220,140,${1 - t})`; g.fillRect(p.x, p.y, 1.6 * dpr, 1.6 * dpr); continue; }
      const r = p.r * (1 - t * .6);
      g.save(); g.translate(p.x, p.y); g.scale(.75, 1.5);
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, r);
      gr.addColorStop(0, col(t, .75 * (1 - t * .8))); gr.addColorStop(.55, col(Math.min(1, t + .25), .35 * (1 - t))); gr.addColorStop(1, col(1, 0));
      g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r, 0, 6.283); g.fill(); g.restore();
    }
    // soften the canvas borders so no straight cut shows
    g.globalCompositeOperation = 'destination-in';
    const m = g.createLinearGradient(0, 0, W, 0); m.addColorStop(0, 'rgba(0,0,0,0)'); m.addColorStop(.035, '#000'); m.addColorStop(.965, '#000'); m.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = m; g.fillRect(0, 0, W, H);
    const m2 = g.createLinearGradient(0, 0, 0, H); m2.addColorStop(0, 'rgba(0,0,0,0)'); m2.addColorStop(.12, '#000'); m2.addColorStop(.94, '#000'); m2.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = m2; g.fillRect(0, 0, W, H);
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) new MutationObserver(() => document.querySelectorAll('canvas.fx:not([data-on])').forEach(fireFx)).observe(document.documentElement, { childList: true, subtree: true });
function boot("""
rep('\nasync function boot(', '\n' + JS.replace('function boot(', 'async function boot('))
rep("const GAME_VER = '1.11'", "const GAME_VER = '1.12'")
open(p, 'w', encoding='utf-8').write(s)
