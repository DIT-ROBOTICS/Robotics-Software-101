// worksheet.js: shared behavior for every DIT worksheet page. No build step, no dependencies.
//  - Language: lang.js (loaded in <head>) does the work; this adds the switch button, and the L key.
//  - Session map: <nav class="map" data-home="../index.html"></nav> is filled from the h2s that have
//    an id, with each Part's h3s under it. On a wide screen it is a rail on the left: it lists every
//    Part's sections, and marks the Part and section the reader is in (h3s without an id get one).
//    The number comes from the h2's <small>Part 2</small>. No times on the page: the timetable is
//    for the presenter only, in the course's SESSION.md. An h2 with class "deeper" is marked Go
//    deeper; an h2 with data-map="no" (credits) is left out.
//  - "Think first" cards: <div class="quiz"><button>question<span class="ans">answer</span></button></div>
//  - Take home: <ul class="goals"><li>I can ...</li></ul>; ticks are saved in this browser only.
//  - Code: <pre data-lang="py|cpp|sh"> gets light syntax colouring; <span class="hl" data-note="...">
//    lines light up on hover and show their note.
//  - Copy: every <pre> gets a Copy button. Code copies as it is; a terminal (<pre class="term">)
//    copies only its commands (lines whose <span class="ok"> starts with "$ " or "# "), without
//    the prompt, the output or the trailing "# comment".
(function () {
  const store = {
    get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  };

  /* ---------- the language switch (lang.js) ---------- */
  if (window.DIT && DIT.langButton) document.body.append(DIT.langButton('float'));
  document.addEventListener('keydown', ev => {
    if ((ev.key === 'l' || ev.key === 'L') && !ev.ctrlKey && !ev.metaKey && !ev.altKey && !/^(input|textarea|select)$/i.test(ev.target.tagName) && window.DIT) DIT.toggleLang();
  });
  const T2 = (en, zh) => (typeof T === 'function' ? T(en, zh) : en);

  /* ---------- session map ---------- */
  // No times on the page: the timetable is the presenter's (SESSION.md in the course folder).
  document.querySelectorAll('nav.map').forEach(nav => {
    // Parts (h2 with an id) and, under each, its sections (the h3s that sit directly in the page).
    const parts = []; let part = null;
    document.querySelectorAll('.ws > h2[id], .ws > h3').forEach(h => {
      if (h.tagName === 'H2') { part = h.dataset.map === 'no' ? null : { h, subs: [] }; if (part) parts.push(part); return; }
      if (!part) return;
      if (!h.id) h.id = `${part.h.id}-${part.subs.length + 1}`;
      part.subs.push(h);
    });
    const rows = parts.map(({ h, subs }) => {
      const c = h.cloneNode(true); const sm = c.querySelector('small'); if (sm) sm.remove();
      const kick = h.querySelector('small') ? h.querySelector('small').textContent : '';
      const m = /(?:Part|Course)\s+(\d+)/i.exec(kick);
      const no = m ? m[1].padStart(2, '0') : '–';
      const deeper = h.classList.contains('deeper');
      const sub = subs.length ? `<ol class="sub">${subs.map(s => `<li><a href="#${s.id}">${s.innerHTML.trim()}</a></li>`).join('')}</ol>` : '';
      return `<li class="${deeper ? 'deeper' : ''}"><a href="#${h.id}"><span class="mk">${no}</span><span>${c.innerHTML.trim()}</span><span class="tm">${deeper ? T2('Go deeper', '延伸') : ''}</span></a>${sub}</li>`;
    });
    const home = nav.dataset.home ? `<a class="brand" href="${nav.dataset.home}"><b>DIT</b><span>Robotics<br><span lang="en">Robotics Software 101</span><span lang="zh-Hant">軟體加深加廣</span></span></a>` : '';
    const label = nav.dataset.label ? T2(nav.dataset.label, nav.dataset.labelZh || nav.dataset.label) : T2('Session map', '課程地圖');
    nav.innerHTML = `${home}<div class="mt">${label}</div><ol>${rows.join('')}</ol>`;
    document.body.classList.add('has-rail');
    // mark the Part the reader is in, and the section inside it
    const items = [...nav.querySelectorAll(':scope > ol > li')];
    const subItems = items.map(li => [...li.querySelectorAll('.sub li')]);
    const above = el => el.getBoundingClientRect().top < window.innerHeight * 0.35;
    let last = null;
    const spy = () => {
      let cur = -1, mark = null;
      parts.forEach((p, i) => { if (above(p.h)) cur = i; });
      items.forEach((li, i) => li.classList.toggle('cur', i === cur));
      subItems.forEach((list, i) => {
        let sc = -1;
        if (i === cur) parts[i].subs.forEach((s, k) => { if (above(s)) sc = k; });
        list.forEach((li, k) => li.classList.toggle('cur', k === sc));
        if (i === cur) mark = sc >= 0 ? list[sc] : items[cur].firstElementChild;
      });
      // a long rail scrolls by itself, so the place the reader is at stays in sight
      if (mark && mark !== last) { last = mark; if (nav.scrollHeight > nav.clientHeight) mark.scrollIntoView({ block: 'nearest' }); }
    };
    window.addEventListener('scroll', spy, { passive: true });
    window.addEventListener('resize', spy);
    spy();
  });

  /* ---------- think-first cards ---------- */
  document.querySelectorAll('.quiz button').forEach(b => b.addEventListener('click', () => b.classList.toggle('open')));

  /* ---------- take home ---------- */
  document.querySelectorAll('ul.goals').forEach((list, n) => {
    const key = 'dit-goals:' + location.pathname + ':' + n;
    let saved = store.get(key) || {};
    const bar = document.createElement('div');
    bar.className = 'goalbar'; bar.innerHTML = '<i></i>';
    list.before(bar);
    const boxes = [];
    list.querySelectorAll('li').forEach((li, i) => {
      const box = document.createElement('input');
      box.type = 'checkbox'; box.id = `goal-${n}-${i}`; box.checked = !!saved[i];
      const label = document.createElement('label');
      label.htmlFor = box.id; label.append(...li.childNodes);
      li.append(box, label);
      box.addEventListener('change', () => { saved[i] = box.checked; store.set(key, saved); paint(); });
      boxes.push(box);
    });
    function paint() {
      let on = 0;
      boxes.forEach(b => { b.parentElement.classList.toggle('on', b.checked); if (b.checked) on++; });
      bar.firstChild.style.width = (100 * on / boxes.length) + '%';
    }
    const p = document.createElement('p');
    p.innerHTML = `<button type="button" class="goalreset">${T2('Reset checklist', '清除勾選')}</button> <span class="muted" style="font-size:.88rem">${T2('Ticks are saved only in this browser.', '勾選只存在這個瀏覽器裡。')}</span>`;
    p.querySelector('button').addEventListener('click', () => { saved = {}; store.set(key, saved); boxes.forEach(b => { b.checked = false; }); paint(); });
    list.after(p);
    paint();
  });

  /* ---------- code: a .hl is a block, so drop the newline right after it (authors write one line per row) ---------- */
  document.querySelectorAll('pre .hl').forEach(hl => {
    // drop exactly one newline: the one at the end of the .hl, or else the one right after it
    const lt = hl.lastChild, nx = hl.nextSibling;
    if (lt && lt.nodeType === 3 && lt.textContent.endsWith('\n')) lt.textContent = lt.textContent.slice(0, -1);
    else if (nx && nx.nodeType === 3 && nx.textContent.startsWith('\n')) nx.textContent = nx.textContent.slice(1);
  });

  /* ---------- code: syntax colours ---------- */
  const KW = {
    py: 'and as assert async await break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield self',
    cpp: 'auto bool break case catch char class const constexpr continue default delete do double else enum explicit false float for if include int long namespace new nullptr private protected public return shared_ptr short static struct switch template this throw true try typename unsigned using virtual void while',
    sh: 'cd export source sudo docker ros2 colcon python3 then fi do done for in if',
  };
  const RULES = {
    py: /(#.*$)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_]\w*)(?=\()|\b([A-Za-z_]\w*)\b/gm,
    cpp: /(\/\/.*$)|("(?:[^"\\]|\\.)*")|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_]\w*)(?=\()|\b([A-Za-z_]\w*)\b/gm,
    sh: /(#.*$)|("(?:[^"\\]|\\.)*"|'[^']*')|\b(\d+(?:\.\d+)?)\b|()\b([A-Za-z_][\w-]*)\b/gm,
  };
  function colour(text, lang) {
    const kw = new Set(KW[lang].split(' '));
    const frag = document.createDocumentFragment();
    let last = 0;
    text.replace(RULES[lang], (m, cm, str, num, fn, word, off) => {
      let cls = cm ? 'cm' : str ? 'str' : num ? 'num' : fn ? (kw.has(fn) ? 'kw' : 'fn') : (word && kw.has(word)) ? 'kw' : '';
      if (!cls) return m;
      if (off > last) frag.append(text.slice(last, off));
      const s = document.createElement('span'); s.className = cls; s.textContent = m; frag.append(s);
      last = off + m.length;
      return m;
    });
    if (last < text.length) frag.append(text.slice(last));
    return frag;
  }
  document.querySelectorAll('pre[data-lang]').forEach(pre => {
    const lang = pre.dataset.lang; if (!RULES[lang]) return;
    const walker = document.createTreeWalker(pre, NodeFilter.SHOW_TEXT);
    const nodes = []; while (walker.nextNode()) if (!walker.currentNode.parentElement.closest('.m')) nodes.push(walker.currentNode);
    nodes.forEach(t => t.replaceWith(colour(t.textContent, lang)));
  });

  /* ---------- code: hover notes ---------- */
  document.querySelectorAll('pre').forEach(pre => {
    if (!pre.querySelector('.hl')) return;
    pre.classList.add('notes');
    let cur = null;
    const set = el => { if (el === cur) return; if (cur) cur.classList.remove('on'); cur = el; if (cur) cur.classList.add('on'); };
    pre.addEventListener('mouseover', ev => { const el = ev.target.closest('.hl'); set(el && pre.contains(el) ? el : null); });
    pre.addEventListener('mouseleave', () => set(null));
    pre.addEventListener('click', ev => { const el = ev.target.closest('.hl'); set(el === cur ? null : el); }); // touch screens
  });

  /* ---------- code: copy buttons ---------- */
  function copyText(pre) {
    if (!pre.classList.contains('term')) return pre.textContent.replace(/\n+$/, '');
    const cmds = [];
    pre.querySelectorAll('.ok').forEach(sp => {
      const m = /^[$#] ([\s\S]*)$/.exec(sp.textContent.trim());   // a command may span lines (\)
      if (m) cmds.push(m[1]);
    });
    return cmds.join('\n');
  }
  function toClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise((ok, fail) => {                 // file:// and old browsers
      const ta = document.createElement('textarea');
      ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.append(ta); ta.select();
      try { document.execCommand('copy') ? ok() : fail(); } catch (e) { fail(e); }
      ta.remove();
    });
  }
  document.querySelectorAll('.ws pre').forEach(pre => {
    const text = copyText(pre);
    if (!text.trim()) return;                           // a terminal with output only
    const wrap = document.createElement('div');
    wrap.className = 'pre-wrap';
    pre.replaceWith(wrap); wrap.append(pre);
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'copy';
    const label = () => pre.classList.contains('term') ? T2('Copy commands', '複製指令') : T2('Copy', '複製');
    b.innerHTML = label();
    b.addEventListener('click', () => {
      toClipboard(copyText(pre)).then(
        () => { b.innerHTML = T2('Copied', '已複製'); b.classList.add('done'); },
        () => { b.innerHTML = T2('Select and copy', '請手動選取複製'); });
      setTimeout(() => { b.innerHTML = label(); b.classList.remove('done'); }, 1500);
    });
    wrap.append(b);
  });
})();

/* the laser pointer: laser.js, next to this file */
(function () {
  const me = document.currentScript; if (!me) return;
  const s = document.createElement('script'); s.src = me.src.replace(/[^/]*$/, 'laser.js'); document.body.append(s);
})();
