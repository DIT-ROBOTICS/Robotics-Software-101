// laser.js: a laser pointer for every worksheet and walkthrough. K toggles a red dot that follows
// the mouse; walkthroughs also get a "Laser" button. Loaded by worksheet.js and walk.js; no page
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
    paint();
  };
  document.addEventListener('mousemove', ev => {
    if (!laser.on) return;
    laser.dot.style.display = 'block';
    laser.dot.style.transform = `translate(${ev.clientX}px, ${ev.clientY}px)`;
  });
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
