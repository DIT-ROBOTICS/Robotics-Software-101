// laser.js: a laser pointer for every worksheet and walkthrough. K toggles a red dot that follows
// the mouse. While it is on, hold the button and drag to draw a red line; it fades about a second
// after you let go. Clicks and text selection are off while the laser is on. Walkthroughs also get
// a "Laser" button. Loaded by worksheet.js and walk.js; no page
// needs to include it. No build step, no dependencies.
(function () {
  if (window.DITLaser) return;
  const me = document.currentScript;
  const ROOT = me ? me.src.replace(/assets\/laser\.js.*$/, '') : location.href.replace(/[^/]*$/, '');
  const T2 = (en, zh) => (typeof T === 'function' ? T(en, zh) : en);                 // HTML, both languages
  const TT = (en, zh) => (window.DIT && DIT.lang && DIT.lang() === 'zh' ? zh : en);  // plain text, for title=""

  const css = document.createElement('link');
  css.rel = 'stylesheet'; css.href = ROOT + 'assets/laser.css';
  document.head.append(css);

  const laser = { on: false, dot: document.createElement('div') };
  laser.dot.className = 'p-dot';
  document.body.append(laser.dot);
  laser.toggle = function () {
    laser.on = !laser.on;
    document.documentElement.classList.toggle('p-lasering', laser.on);
    laser.dot.style.display = 'none';
    if (!laser.on) { release(); strokes.length = 0; redraw(); }
    paint();
  };
  // ---- the trail: a canvas over the page; points are kept in page coordinates, so a line
  // stays on what it marked if the page scrolls
  const FADE = 1000;                       // ms after release until a stroke is gone
  const cv = document.createElement('canvas');
  cv.className = 'p-trail';
  document.body.append(cv);
  const ctx = cv.getContext('2d');
  const strokes = [];                      // { pts: [[x, y], ...], end: release time or null }
  let cur = null, raf = 0;
  function fit() {
    const r = window.devicePixelRatio || 1;
    cv.width = innerWidth * r; cv.height = innerHeight * r;
    ctx.setTransform(r, 0, 0, r, 0, 0);
    draw();
  }
  addEventListener('resize', fit);
  function draw() {
    raf = 0;
    const now = performance.now();
    for (let i = strokes.length - 1; i >= 0; i--)
      if (strokes[i].end !== null && now - strokes[i].end > FADE) strokes.splice(i, 1);
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    ctx.lineCap = ctx.lineJoin = 'round';
    for (const st of strokes) {
      const a = st.end === null ? 1 : 1 - (now - st.end) / FADE;
      ctx.beginPath();
      st.pts.forEach(([x, y], i) => (i ? ctx.lineTo : ctx.moveTo).call(ctx, x - scrollX, y - scrollY));
      if (st.pts.length === 1) ctx.lineTo(st.pts[0][0] - scrollX + .1, st.pts[0][1] - scrollY);
      ctx.shadowColor = `rgba(255, 45, 45, ${.6 * a})`; ctx.shadowBlur = 10;
      ctx.strokeStyle = `rgba(255, 45, 45, ${a})`; ctx.lineWidth = 5;
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = `rgba(255, 225, 225, ${.9 * a})`; ctx.lineWidth = 1.6;  // bright core
      ctx.stroke();
    }
    if (strokes.some(st => st.end !== null)) raf = requestAnimationFrame(draw);
  }
  const redraw = () => { if (!raf) raf = requestAnimationFrame(draw); };
  addEventListener('scroll', redraw, { passive: true });
  fit();

  function moveDot(ev) {
    laser.dot.style.display = 'block';
    laser.dot.style.transform = `translate(${ev.clientX}px, ${ev.clientY}px)`;
  }
  document.addEventListener('pointermove', ev => {
    if (!laser.on) return;
    moveDot(ev);
    if (cur) { cur.pts.push([ev.clientX + scrollX, ev.clientY + scrollY]); redraw(); }
  });
  document.addEventListener('pointerdown', ev => {
    if (!laser.on || ev.button !== 0 || ev.target.closest('.p-pill')) return;
    ev.preventDefault();                   // no text selection, no focus
    moveDot(ev);
    cur = { pts: [[ev.clientX + scrollX, ev.clientY + scrollY]], end: null };
    strokes.push(cur); redraw();
  });
  const release = () => { if (cur) { cur.end = performance.now(); cur = null; redraw(); } };
  document.addEventListener('pointerup', release);
  document.addEventListener('pointercancel', release);
  // while the laser is on, a press is for drawing: don't follow links or press page buttons
  document.addEventListener('click', ev => {
    if (laser.on && !ev.target.closest('.p-pill')) { ev.preventDefault(); ev.stopPropagation(); }
  }, true);
  document.addEventListener('mouseleave', () => { if (laser.on) laser.dot.style.display = 'none'; });
  document.addEventListener('keydown', ev => {
    if (ev.ctrlKey || ev.metaKey || ev.altKey || (ev.target && /^(input|textarea|select)$/i.test(ev.target.tagName))) return;
    if (ev.key === 'k' || ev.key === 'K') laser.toggle();
  });

  // the button: floating on walkthroughs only (on a worksheet, K is enough)
  const isWalk = !!document.querySelector('script[src*="walk.js"]');
  const pill = document.createElement('div');
  pill.className = 'p-pill';
  function paint() {
    if (!isWalk) return;
    pill.innerHTML = `<button type="button" class="p-laser ${laser.on ? 'on' : ''}" title="${TT('Laser pointer', '雷射筆')} (K)">●<span>${T2('Laser', '雷射筆')}</span></button>`;
    pill.querySelector('.p-laser').onclick = () => laser.toggle();
  }
  if (isWalk) { document.body.append(pill); document.addEventListener('dit-lang', paint); paint(); }
  window.DITLaser = laser;
})();
