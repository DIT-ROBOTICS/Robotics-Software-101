/* archmap.js: "where are we" architecture maps, drawn as inline SVG. No build step, no dependencies.

   Load it after lang.js and before the end of <body> (worksheet.js may come before or after):
     <script src="../assets/archmap.js"></script>
   Then put an empty figure where the map goes; the script draws into it:
     <figure class="archmap" data-map="series"></figure>                  the whole series, nothing marked
     <figure class="archmap" data-map="series" data-here="c4"></figure>   course 04's layer marked
     <figure class="archmap mini" data-map="series" data-here="c4"></figure>
                                       small version, floated right beside the text (full width on a phone)
     <figure class="archmap" data-map="os" data-here="os1-p4"></figure>   the OS layers, OS-1 Part 4 marked
     <figure class="archmap" data-map="os" data-parts="os-1"></figure>    the OS layers, with OS-1's Part
                                       numbers written on the layers each Part touches
     <figure class="archmap mini" data-map="os" data-here="os1-p4"></figure>
                                       small OS map, floated right beside a Part's text (full width on a phone)
   data-here takes a shortcut (c1 to c7, os1-p1 to os1-p7, os2-p1 to os2-p6) or element ids, separated by
   spaces (see the ids in SERIES and OS below). Marked elements turn violet, the rest fade back.
   Add <figcaption> inside the figure if the page needs one; the drawing goes before it.

   Every text is drawn twice, lang="en" and lang="zh-Hant", so the language switch needs no redraw.
   Colours come from worksheet.css (.archmap): navy ink, violet for "you are here", and the actor
   colours only where they mean the same thing as in the chips (DDS, the kernel, hardware). */
(function () {
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  // a text in both languages; zh may be left out for text that is the same in both (names, code)
  function tx(x, y, en, zh, cls, extra) {
    const a = `x="${x}" y="${y}" class="${cls || ''}"${extra ? ' ' + extra : ''}`;
    if (zh === undefined || zh === null || zh === en) return `<text ${a}>${esc(en)}</text>`;
    return `<text ${a} lang="en">${esc(en)}</text><text ${a} lang="zh-Hant">${esc(zh)}</text>`;
  }
  // a label along a side, centred on (x, y): English turned on its side, Chinese written top to bottom
  function side(x, y, en, zh, deg) {
    return `<text x="${x}" y="${y}" class="am-side" text-anchor="middle" transform="rotate(${deg} ${x} ${y})" lang="en">${esc(en)}</text>` +
      `<text x="${x}" y="${y}" class="am-side" text-anchor="middle" style="writing-mode: vertical-rl" lang="zh-Hant">${esc(zh)}</text>`;
  }
  // a course number chip: "04"; returns [svg, width]
  function chip(x, y, label, h) {
    h = h || 18; const w = 8 + label.length * 8.2;
    return [`<g class="am-c" data-c="${label}"><rect class="am-chip" x="${x}" y="${y}" width="${w}" height="${h}" rx="3"/>` +
            `<text class="am-chipt" x="${x + w / 2}" y="${y + h / 2 + 4}" text-anchor="middle">${label}</text></g>`, w];
  }
  function chips(x, y, labels, h) {
    let s = '', cx = x;
    labels.forEach(l => { const [c, w] = chip(cx, y, l, h); s += c; cx += w + 4; });
    return [s, cx - x];
  }
  function rect(x, y, w, h, cls, extra) { return `<rect class="${cls}" x="${x}" y="${y}" width="${w}" height="${h}" rx="6"${extra ? ' ' + extra : ''}/>`; }
  // an arrow from (x1,y1) to (x2,y2), straight, head at the end
  function arrow(x1, y1, x2, y2, cls) {
    const a = Math.atan2(y2 - y1, x2 - x1), L = 8, W = 4.5;
    const bx = x2 - L * Math.cos(a), by = y2 - L * Math.sin(a);
    const p = [[x2, y2], [bx + W * Math.sin(a), by - W * Math.cos(a)], [bx - W * Math.sin(a), by + W * Math.cos(a)]];
    return `<g class="am-flow ${cls || ''}"><path d="M${x1} ${y1} L${bx} ${by}"/><polygon points="${p.map(q => q.join(',')).join(' ')}"/></g>`;
  }
  const g = (id, body, cls) => `<g class="am-el ${cls || ''}" data-id="${id}">${body}</g>`;

  /* ---------- the series map: the robot stack, and which course teaches which layer ---------- */
  // ids: c07 (the landscape band and bracket), c06 (the learning bracket on the left), world, sensors, perc, est, dpc (the course 05 box),
  // decide, plan, control, act, ros, os, hw
  const SERIES_HERE = {
    c1: 'os hw', c2: 'os hw', c3: 'ros', c4: 'est', c5: 'dpc decide plan control', c6: 'c06 perc decide control', c7: 'c07',
  };
  const SERIES_PARENT = { decide: 'dpc', plan: 'dpc', control: 'dpc' };

  function seriesFull() {
    const W = 802, X0 = 100, X1 = 746, CW = X1 - X0;
    let s = '', y = 12;
    // course 07: a band on top and a bracket down the right side, over every layer
    {
      const [c, cw] = chip(X0 + 14, y + 10, '07');
      s += g('c07', rect(X0, y, CW, 50, 'am-box am-dash') + c +
        tx(X0 + 22 + cw, y + 24, 'Landscape: every layer on one map', '機器人軟體全貌：每一層放在同一張地圖上', 'am-t') +
        tx(X0 + 22 + cw, y + 41, 'one action from sensor to motor · the firmware boundary and safety · simulation · industry',
          '一個動作從感測器走到馬達 · 韌體邊界與安全 · 模擬 · 業界的機器人', 'am-d') +
        `<path class="am-brk" d="M${X1} ${y + 25} H${X1 + 26} V${662} H${X1 + 18}"/>` +
        side(X1 + 40, 360, 'ties the layers together', '把每一層串起來', 90));
    }
    y = 80;
    s += g('world', rect(X0, y, CW, 40, 'am-box am-soft') +
      tx(X0 + 14, y + 25, 'The real world and the robot’s task', '真實世界與機器人的任務', 'am-t') +
      tx(X0 + 320, y + 25, 'the field, the match, the points to score', '場地、比賽、要拿的分數', 'am-d'));
    s += arrow(X0 + CW / 2, 120, X0 + CW / 2, 138);
    y = 140;
    s += g('sensors', rect(X0, y, CW, 40, 'am-box am-hw') +
      tx(X0 + 14, y + 25, 'Sensors', '感測器', 'am-t') +
      tx(X0 + 320, y + 25, 'camera · LiDAR · IMU · wheel encoders', '相機 · LiDAR · IMU · 輪子編碼器', 'am-d'));
    const half = (CW - 12) / 2, xR = X0 + half + 12;
    s += arrow(X0 + half / 2, 180, X0 + half / 2, 198) + arrow(xR + half / 2, 180, xR + half / 2, 198);
    y = 200;
    {
      s += g('perc', rect(X0, y, half, 68, 'am-box') +
        tx(X0 + 14, y + 26, 'Perception', '感知', 'am-t') +
        tx(X0 + 14, y + 52, 'objects and obstacles from camera and LiDAR', '從相機和 LiDAR 找出物件和障礙物', 'am-d'));
      const [c2, w2] = chip(xR + 14, y + 12, '04');
      s += g('est', rect(xR, y, half, 68, 'am-box') + c2 +
        tx(xR + 22 + w2, y + 26, 'State estimation', '狀態估測', 'am-t') +
        tx(xR + 14, y + 52, 'where am I: frames and TF, odometry, Kalman', '我在哪：座標系與 TF、odometry、Kalman', 'am-d'));
    }
    s += arrow(X0 + half / 2, 268, X0 + half / 2, 290) + arrow(xR + half / 2, 268, xR + half / 2, 290);
    y = 292;
    {
      const [c, cw] = chip(X0 + 14, y + 11, '05');
      s += g('dpc', rect(X0, y, CW, 168, 'am-box') + c +
        tx(X0 + 22 + cw, y + 25, 'Decision-making, planning and control', '決策、規劃與控制', 'am-t'));
      const rows = [
        ['decide', 'Decision', '決策', 'what to do next: a behavior tree, a task chosen by score', '下一步做什麼：behavior tree、依分數選任務'],
        ['plan', 'Planning', '規劃', 'where to go: a path with A* on a costmap', '去哪裡：在 costmap 上用 A* 找路徑'],
        ['control', 'Control', '控制', 'how to get there: follow the path, a PI loop on each wheel', '怎麼過去：跟著路徑走、每顆輪子的 PI 迴路'],
      ];
      rows.forEach(([id, en, zh, den, dzh], i) => {
        const ry = y + 40 + i * 42;
        s += g(id, rect(X0 + 14, ry, CW - 28, 32, 'am-box am-in') +
          tx(X0 + 28, ry + 21, en, zh, 'am-t2') + tx(X0 + 140, ry + 21, den, dzh, 'am-d'));
        if (i < 2) s += arrow(X0 + 84, ry + 32, X0 + 84, ry + 41);
      });
    }
    s += arrow(X0 + CW / 2, 460, X0 + CW / 2, 478);
    y = 480;
    s += g('act', rect(X0, y, CW, 40, 'am-box am-hw') +
      tx(X0 + 14, y + 25, 'Actuators', '致動器', 'am-t') +
      tx(X0 + 320, y + 25, 'motors and motor drivers · servos', '馬達與馬達驅動器 · 伺服馬達', 'am-d'));
    // the loop back to the world, up the left side
    s += `<g class="am-flow"><path d="M${X0} 500 H${X0 - 68} V100 H${X0 - 8}"/><polygon points="${X0},100 ${X0 - 9},95.5 ${X0 - 9},104.5"/></g>` +
      side(X0 - 76, 300, 'the robot moves, the world changes', '機器人動了，世界跟著變', -90);
    // course 06: a bracket down the left side, over the boxes a learned model can fill
    {
      const [c, cw] = chip(X0 - 44, 222, '06');
      s += g('c06', `<path class="am-brk" d="M${X0 - 4} 234 H${X0 - 14} V432 H${X0 - 4} M${X0 - 14} 348 H${X0 - 4}"/>` + c +
        side(X0 - 30, 340, 'learned models', '學出來的模型', -90));
    }
    // the foundation
    s += tx(X0, 548, 'Under every layer above', '上面每一層的底下', 'am-k');
    s += `<path class="am-rule" d="M${X0 + 190} 544 H${X1}"/>`;
    const bands = [
      ['ros', 'am-mw', ['03'], 'ROS 2 communication', 'ROS 2 通訊', 'every arrow above is a message: network, DDS, QoS, containers', '上面每個箭頭都是一則 message：網路、DDS、QoS、容器'],
      ['os', 'am-os', ['01', '02'], 'Operating system', '作業系統', 'processes, signals, files · memory, threads, scheduling, devices', 'process、signal、檔案 · 記憶體、執行緒、排程、裝置'],
      ['hw', 'am-hw', [], 'Computer hardware', '電腦硬體', 'CPU · GPU · RAM · SSD · the MCU that drives the motors', 'CPU · GPU · RAM · SSD · 驅動馬達的 MCU'],
    ];
    bands.forEach(([id, cls, ch, en, zh, den, dzh], i) => {
      const by = 560 + i * 36;
      const [c, cw] = chips(X0 + 14, by + 6, ch);
      s += g(id, rect(X0, by, CW, 30, 'am-box ' + cls) + c +
        tx(X0 + 14 + (cw ? cw + 6 : 0), by + 20, en, zh, 'am-t2') + tx(X0 + 230, by + 20, den, dzh, 'am-d'));
    });
    return { W, H: 676, body: s };
  }

  function seriesMini() {
    const W = 424, X0 = 58, X1 = 392, CW = X1 - X0;
    let s = '';
    {
      const [c, cw] = chip(X0 + 8, 10, '07', 16);
      s += g('c07', rect(X0, 6, CW, 24, 'am-box am-dash') + c +
        tx(X0 + 14 + cw, 23, 'Every layer, end to end', '整座 stack，從頭到尾', 'am-t3') +
        `<path class="am-brk" d="M${X1} 18 H${X1 + 16} V${376} H${X1 + 10}"/>`);
    }
    const row = (id, y, h, cls, en, zh) => g(id, rect(X0, y, CW, h, 'am-box ' + cls) + tx(X0 + 10, y + h / 2 + 5, en, zh, 'am-t3'));
    s += row('world', 40, 24, 'am-soft', 'Real world and the task', '真實世界與任務');
    s += arrow(X0 + CW / 2, 64, X0 + CW / 2, 73);
    s += row('sensors', 74, 24, 'am-hw', 'Sensors', '感測器');
    const half = (CW - 8) / 2, xR = X0 + half + 8;
    s += arrow(X0 + half / 2, 98, X0 + half / 2, 107) + arrow(xR + half / 2, 98, xR + half / 2, 107);
    {
      const [c2, w2] = chip(xR + 8, 116, '04', 16);
      s += g('perc', rect(X0, 108, half, 32, 'am-box') + tx(X0 + 10, 129, 'Perception', '感知', 'am-t3'));
      s += g('est', rect(xR, 108, half, 32, 'am-box') + c2 + tx(xR + 14 + w2, 129, 'State estimation', '狀態估測', 'am-t3'));
    }
    s += arrow(X0 + half / 2, 140, X0 + half / 2, 149) + arrow(xR + half / 2, 140, xR + half / 2, 149);
    {
      const [c, cw] = chip(X0 + 8, 158, '05', 16);
      s += g('dpc', rect(X0, 150, CW, 72, 'am-box') + c + tx(X0 + 14 + cw, 171, 'Decide, plan, control', '決策、規劃、控制', 'am-t3'));
      const cells = [['decide', 'Decision', '決策'], ['plan', 'Planning', '規劃'], ['control', 'Control', '控制']];
      const cx0 = X0 + 8, cwid = (CW - 16 - 16) / 3;
      cells.forEach(([id, en, zh], i) => {
        const x = cx0 + i * (cwid + 8);
        s += g(id, rect(x, 182, cwid, 30, 'am-box am-in') + tx(x + cwid / 2, 202, en, zh, 'am-t4', 'text-anchor="middle"'));
      });
    }
    s += arrow(X0 + CW / 2, 222, X0 + CW / 2, 231);
    s += row('act', 232, 24, 'am-hw', 'Actuators', '致動器');
    s += `<g class="am-flow"><path d="M${X0} 244 H${X0 - 44} V52 H${X0 - 7}"/><polygon points="${X0},52 ${X0 - 8},48 ${X0 - 8},56"/></g>`;
    {
      const [c, cw] = chip(X0 - 36, 152, '06', 16);
      s += g('c06', `<path class="am-brk" d="M${X0 - 3} 124 H${X0 - 10} V197 H${X0 - 3}"/>` + c);
    }
    s += `<path class="am-rule" d="M${X0} 266 H${X1}"/>`;
    const bands = [['ros', 'am-mw', ['03'], 'ROS 2 communication', 'ROS 2 通訊'], ['os', 'am-os', ['01', '02'], 'Operating system', '作業系統'], ['hw', 'am-hw', [], 'Hardware', '硬體']];
    bands.forEach(([id, cls, ch, en, zh], i) => {
      const by = 276 + i * 34;
      const [c, cw] = chips(X0 + 8, by + 5, ch, 16);
      s += g(id, rect(X0, by, CW, 26, 'am-box ' + cls) + c + tx(X0 + 8 + (cw ? cw + 6 : 2), by + 18, en, zh, 'am-t3'));
    });
    return { W, H: 382, body: s };
  }

  /* ---------- the OS layers: from your keyboard down to the hardware (OS-1 and OS-2) ---------- */
  // ids: you, user (the user-space box), bash, launch, nodes, container, daemons, inproc (inside one
  // process), threads, exec, libs, syscall, kernel (its box), kproc, ksched, kmem, kfile, kdev,
  // hwbox, cpu, ram, ssd, hdev
  const OS_HERE = {
    'os1-p1': 'you launch nodes kproc', 'os1-p2': 'hwbox cpu ram ssd kernel', 'os1-p3': 'bash launch nodes container syscall kproc',
    'os1-p4': 'you launch nodes syscall kproc', 'os1-p5': 'daemons you', 'os1-p6': 'kfile kdev', 'os1-p7': 'libs ssd',
    'os2-p1': 'nodes threads exec', 'os2-p2': 'kmem ram', 'os2-p3': 'threads ksched cpu', 'os2-p4': 'exec threads',
    'os2-p5': 'threads', 'os2-p6': 'nodes syscall kdev hdev',
  };
  const OS_PARENT = {
    bash: 'user', launch: 'container', nodes: 'container', container: 'user', daemons: 'user', inproc: 'user',
    threads: 'inproc', exec: 'inproc', libs: 'inproc',
    kproc: 'kernel', ksched: 'kernel', kmem: 'kernel', kfile: 'kernel', kdev: 'kernel',
    cpu: 'hwbox', ram: 'hwbox', ssd: 'hwbox', hdev: 'hwbox',
  };
  // which Parts of a course touch which element: the numbers drawn on the layers with data-parts
  const OS_PARTS = { 'os-1': {}, 'os-2': {} };
  Object.entries(OS_HERE).forEach(([k, ids]) => {
    const [c, p] = k.split('-p'); const course = c === 'os1' ? 'os-1' : 'os-2';
    ids.split(' ').forEach(id => { (OS_PARTS[course][id] = OS_PARTS[course][id] || []).push(p); });
  });

  function osFull(parts) {
    const W = 760, X0 = 40, X1 = 720, CW = X1 - X0;
    let s = '';
    const tag = (id, x, y) => {      // Part numbers, top right of an element
      const ps = parts && parts[id]; if (!ps) return '';
      const label = ps.join(' '), w = 10 + label.length * 7;
      return `<g class="am-tag"><rect x="${x - w}" y="${y}" width="${w}" height="16" rx="8"/><text x="${x - w / 2}" y="${y + 12}" text-anchor="middle">${label}</text></g>`;
    };
    const box = (id, x, y, w, h, cls, en, zh, den, dzh, d2en, d2zh) => g(id, rect(x, y, w, h, 'am-box ' + (cls || '')) +
      tx(x + 10, y + 20, en, zh, 'am-t2') + (den ? tx(x + 10, y + 38, den, dzh, 'am-d2') : '') + (d2en ? tx(x + 10, y + 54, d2en, d2zh, 'am-d2') : '') +
      tag(id, x + w - 5, h < 60 ? y + 5 : y + h - 21));

    // you
    s += g('you', rect(X0, 10, CW, 40, 'am-box am-soft') + tx(X0 + 14, 35, 'You, at a keyboard', '你，在鍵盤前', 'am-t') +
      tx(X0 + 230, 35, 'a terminal window · SSH into the robot · Ctrl+C', '終端機視窗 · SSH 連進機器人 · Ctrl+C', 'am-d') + tag('you', X1 - 6, 6 + 10));
    // user space
    s += g('user', rect(X0, 62, CW, 262, 'am-box') + tx(X0 + 14, 84, 'User space: every program runs as a process', '使用者空間：每個程式都以 process 的形式跑', 'am-t'));
    s += box('bash', X0 + 16, 96, 120, 34, '', 'bash', 'bash', null);
    s += arrow(X0 + 76, 130, X0 + 76, 150);
    s += g('container', `<rect class="am-box am-cont" x="${X0 + 40}" y="${142}" width="${410}" height="${168}" rx="8"/>` +
      tx(X0 + 52, 302, 'a container: ordinary processes with their own view', '容器：一般的 process，只是有自己的視野', 'am-d2') + tag('container', X0 + 444, 147));
    s += box('launch', X0 + 56, 152, 150, 34, '', 'ros2 launch', 'ros2 launch', null);
    const nx = X0 + 56, ny = 214;
    let nb = '';
    [['sensor', '感測器'], ['localization', '定位'], ['monitor', '監控']].forEach(([en, zh], i) => {
      const x = nx + i * 128;
      nb += rect(x, ny, 120, 54, 'am-box am-in') + tx(x + 10, ny + 22, 'node', 'node', 'am-t2') + tx(x + 10, ny + 41, en, zh, 'am-d2');
    });
    s += g('nodes', nb + tag('nodes', nx + 376, ny - 18));
    s += `<g class="am-flow"><path d="M${X0 + 130} 186 V200 H${nx + 60 + 256} V${ny}"/><path d="M${nx + 60} 200 V${ny}"/><path d="M${nx + 188} 200 V${ny}"/></g>`;
    s += box('daemons', X0 + 466, 96, 198, 92, '', 'Daemons: no terminal', 'daemon：沒有終端機', 'Docker daemon · ros2 daemon', 'Docker daemon · ros2 daemon', 'tmux server · micro-ROS agent', 'tmux server · micro-ROS agent');
    s += g('inproc', rect(X0 + 466, 200, 198, 110, 'am-box am-in2') + tx(X0 + 476, 219, 'Inside one process', '一個 process 裡面', 'am-t2'));
    s += `<path class="am-zoom" d="M${nx + 376} ${ny + 4} L${X0 + 466} 204 M${nx + 376} ${ny + 50} L${X0 + 466} 306"/>`;
    [['threads', 'threads', '執行緒'], ['exec', 'the executor', 'executor'], ['libs', 'shared libraries (.so)', 'shared library（.so）']].forEach(([id, en, zh], i) => {
      const y = 228 + i * 26;
      s += g(id, rect(X0 + 476, y, 178, 22, 'am-box am-in') + tx(X0 + 484, y + 15, en, zh, 'am-d2 am-ink') + tag(id, X0 + 652, y + 3));
    });
    // the system call boundary
    s += g('syscall', `<path class="am-sys" d="M${X0} 344 H${X1}"/>` +
      `<rect class="am-sysbg" x="${X0 + 160}" y="333" width="360" height="22" rx="4"/>` +
      tx(X0 + 340, 348, 'system calls: fork · exec · kill · open · read · write', 'system call：fork · exec · kill · open · read · write', 'am-k2', 'text-anchor="middle"'));
    s += arrow(X0 + 100, 312, X0 + 100, 372) + arrow(X0 + 580, 372, X0 + 580, 312);
    // kernel
    s += g('kernel', rect(X0, 364, CW, 126, 'am-box am-os') + tx(X0 + 14, 386, 'Linux kernel: shares the hardware between processes', 'Linux kernel：把硬體分給每個 process', 'am-t') + tag('kernel', X1 - 6, 372));
    const kw = (CW - 28 - 32) / 5;
    [['kproc', 'Processes', 'process', 'PID, fork, exec', 'PID、fork、exec', 'signals', 'signal'],
      ['ksched', 'Scheduler', '排程器', 'who runs next', '誰下一個跑', 'priorities', '優先權'],
      ['kmem', 'Memory', '記憶體', 'virtual memory', '虛擬記憶體', 'pages', 'page'],
      ['kfile', 'Files', '檔案', 'owner, r w x', '擁有者、r w x', 'file descriptors', 'file descriptor'],
      ['kdev', 'Devices', '裝置', 'drivers', 'driver', 'interrupts, /dev', '中斷、/dev']].forEach(([id, en, zh, a, az, b, bz], i) => {
      s += box(id, X0 + 14 + i * (kw + 8), 398, kw, 80, 'am-in', en, zh, a, az, b, bz);
    });
    s += arrow(X0 + 340, 490, X0 + 340, 508);
    // hardware
    s += g('hwbox', rect(X0, 510, CW, 96, 'am-box am-hw') + tx(X0 + 14, 532, 'Hardware', '硬體', 'am-t'));
    const hw = (CW - 28 - 24) / 4;
    [['cpu', 'CPU', 'CPU', 'cores, registers, cache', '核心、暫存器、cache'], ['ram', 'RAM', 'RAM', 'fast, lost at power-off', '快，斷電就沒了'],
      ['ssd', 'SSD', 'SSD', 'slow, keeps your files', '慢，保存你的檔案'], ['hdev', 'Devices', '裝置', 'serial port, USB → MCU', 'serial port、USB → MCU']].forEach(([id, en, zh, a, az], i) => {
      s += box(id, X0 + 14 + i * (hw + 8), 544, hw, 50, 'am-in', en, zh, a, az);
    });
    return { W, H: 618, body: s };
  }

  function osMini(parts) {
    const W = 400, X0 = 12, X1 = 388, CW = X1 - X0;
    let s = '';
    const tag = (id, x, y) => {
      const ps = parts && parts[id]; if (!ps) return '';
      const label = ps.join(' '), w = 8 + label.length * 6;
      return `<g class="am-tag am-tag-sm"><rect x="${x - w}" y="${y}" width="${w}" height="14" rx="7"/><text x="${x - w / 2}" y="${y + 10.5}" text-anchor="middle">${label}</text></g>`;
    };
    const cell = (id, x, y, w, h, cls, en, zh, tcls) => {
      const hasTag = !!(parts && parts[id]);
      const txX = hasTag ? x + 7 : x + w / 2;
      const extra = hasTag ? '' : 'text-anchor="middle"';
      return g(id, rect(x, y, w, h, 'am-box ' + (cls || '')) +
        tx(txX, y + h / 2 + 4.5, en, zh, tcls || 'am-t5', extra) +
        tag(id, x + w - 4, y + (h - 14) / 2));
    };

    // you
    s += g('you', rect(X0, 8, CW, 28, 'am-box am-soft') +
      tx(X0 + 10, 27, 'You · terminal / SSH', '鍵盤前的你 · 終端機 / SSH', 'am-t3') +
      tag('you', X1 - 6, 15));
    // user space
    s += g('user', rect(X0, 44, CW, 152, 'am-box') +
      tx(X0 + 10, 62, 'User space', '使用者空間', 'am-t3'));
    s += cell('bash', X0 + 8, 70, 76, 26, '', 'bash', 'bash');
    s += cell('daemons', X0 + 92, 70, 102, 26, '', 'Daemons', 'daemon');
    s += arrow(X0 + 46, 96, X0 + 46, 109);
    s += g('container', `<rect class="am-box am-cont" x="${X0 + 8}" y="104" width="186" height="84" rx="7"/>` +
      tx(X0 + 16, 181, 'container', '容器', 'am-m') +
      tag('container', X0 + 190, 170));
    s += cell('launch', X0 + 16, 110, 170, 24, '', 'ros2 launch', 'ros2 launch');
    s += `<g class="am-flow"><path d="M${X0 + 101} 134 V142"/></g>`;
    s += cell('nodes', X0 + 16, 142, 170, 24, 'am-in', 'ROS nodes', 'ROS node');
    // inside one process
    s += g('inproc', rect(X0 + 204, 70, 164, 118, 'am-box am-in2') +
      tx(X0 + 212, 87, 'Inside a process', 'process 裡面', 'am-t5'));
    s += `<path class="am-zoom" d="M${X0 + 186} 146 L${X0 + 204} 76 M${X0 + 186} 162 L${X0 + 204} 184"/>`;
    s += cell('threads', X0 + 212, 95, 148, 24, 'am-in', 'threads', '執行緒');
    s += cell('exec', X0 + 212, 125, 148, 24, 'am-in', 'executor', 'executor');
    s += cell('libs', X0 + 212, 155, 148, 24, 'am-in', 'shared libs (.so)', 'shared lib（.so）');
    // system call boundary
    s += g('syscall', `<path class="am-sys" d="M${X0} 214 H${X1}"/>` +
      `<rect class="am-sysbg" x="${X0 + 94}" y="203" width="188" height="22" rx="4"/>` +
      tx(X0 + 188, 218, 'system calls', 'system call', 'am-k2', 'text-anchor="middle"'));
    // kernel
    s += g('kernel', rect(X0, 232, CW, 90, 'am-box am-os') +
      tx(X0 + 10, 250, 'Linux kernel', 'Linux kernel', 'am-t3') +
      tag('kernel', X1 - 6, 238));
    s += cell('kproc', X0 + 8, 258, 130, 26, 'am-in', 'Processes', 'process');
    s += cell('ksched', X0 + 144, 258, 114, 26, 'am-in', 'Scheduler', '排程器');
    s += cell('kmem', X0 + 264, 258, 104, 26, 'am-in', 'Memory', '記憶體');
    s += cell('kfile', X0 + 8, 290, 177, 26, 'am-in', 'Files', '檔案');
    s += cell('kdev', X0 + 191, 290, 177, 26, 'am-in', 'Devices', '裝置');
    // hardware
    s += g('hwbox', rect(X0, 330, CW, 62, 'am-box am-hw') +
      tx(X0 + 10, 348, 'Hardware', '硬體', 'am-t3'));
    s += cell('cpu', X0 + 8, 356, 84, 26, 'am-in', 'CPU', 'CPU');
    s += cell('ram', X0 + 98, 356, 84, 26, 'am-in', 'RAM', 'RAM');
    s += cell('ssd', X0 + 188, 356, 84, 26, 'am-in', 'SSD', 'SSD');
    s += cell('hdev', X0 + 278, 356, 90, 26, 'am-in', 'Devices', '裝置');
    return { W, H: 400, body: s };
  }

  /* ---------- drawing and marking ---------- */
  function draw(fig) {
    const map = fig.dataset.map || 'series', mini = fig.classList.contains('mini');
    let d, here = (fig.dataset.here || '').trim(), parent, label;
    if (map === 'os') {
      const parts = OS_PARTS[fig.dataset.parts];
      d = mini ? osMini(parts) : osFull(parts); parent = OS_PARENT;
      here = here.split(/\s+/).map(h => OS_HERE[h] || h).join(' ').trim();
      label = ['The layers of one Linux computer, top to bottom: you at a keyboard; user space, where bash, ros2 launch, the nodes, daemons and containers run as processes, each with threads, an executor and shared libraries; the system call boundary; the Linux kernel with processes and signals, the scheduler, memory, files and devices; and the hardware: CPU, RAM, SSD and devices.',
        '一台 Linux 電腦的分層，由上到下：鍵盤前的你；使用者空間，bash、ros2 launch、node、daemon 和容器都以 process 的形式在這裡跑，每個 process 裡有執行緒、executor 和 shared library；system call 的邊界；Linux kernel，管 process 與 signal、排程、記憶體、檔案和裝置；最後是硬體：CPU、RAM、SSD 和裝置。'];
    } else {
      d = mini ? seriesMini() : seriesFull(); parent = SERIES_PARENT;
      here = here.split(/\s+/).map(h => SERIES_HERE[h] || h).join(' ').trim();
      label = ['The robot software stack, top to bottom: the real world and the task; sensors; perception and state estimation (course 04) side by side; decision, planning and control (course 05); actuators, which act on the world again. Course 06, machine learning, is a bracket beside perception, decision and control: a learned model can fill any of them. Under them: ROS 2 communication (course 03), the operating system (courses 01 and 02) and the computer hardware. Course 07 ties every layer together.',
        '機器人軟體 stack，由上到下：真實世界與任務；感測器；並排的感知和狀態估測（第 4 堂）；決策、規劃與控制（第 5 堂）；致動器，再作用回世界。第 6 堂機器學習是旁邊的括號，涵蓋感知、決策和控制：每一格都可以換成學出來的模型。它們底下是 ROS 2 通訊（第 3 堂）、作業系統（第 1、2 堂）和電腦硬體。第 7 堂把每一層串起來。'];
    }
    const one = (d, cls) => `<svg class="fig am ${cls}" viewBox="0 0 ${d.W} ${d.H}" role="img" aria-label="${esc(L(label[0], label[1]))}">${d.body}</svg>`;
    // a full map also carries its small version: on a phone the full one's text would be too small to read
    const alt = map === 'os' ? osMini(OS_PARTS[fig.dataset.parts]) : seriesMini();
    const svg = mini ? one(d, 'am-mini') : one(d, 'am-wide') + one(alt, 'am-mini am-alt');
    const cap = fig.querySelector('figcaption');
    fig.querySelectorAll('svg.am').forEach(e => e.remove());
    fig.insertAdjacentHTML('afterbegin', svg);
    if (cap) fig.append(cap);
    if (!here) return;
    const on = new Set(here.split(/\s+/));
    const keep = new Set();     // containers of a marked element: not marked, not faded
    on.forEach(id => { let p = parent[id]; while (p) { if (!on.has(p)) keep.add(p); p = parent[p]; } });
    // a course shortcut (c1) marks only that course's chip where a layer has two (01 02)
    const course = /^c(\d)$/.exec((fig.dataset.here || '').trim());
    fig.querySelectorAll('svg.am').forEach(el => {
      el.classList.add('am-here');
      el.querySelectorAll('.am-el').forEach(e => {
        const id = e.dataset.id;
        e.classList.toggle('am-on', on.has(id));
        e.classList.toggle('am-dim', !on.has(id) && !keep.has(id) && !on.has('c07'));   // course 07 spans every layer
      });
      if (course) el.querySelectorAll('.am-on .am-c').forEach(c => c.classList.toggle('am-off', c.dataset.c !== '0' + course[1]));
    });
  }
  const all = () => document.querySelectorAll('figure.archmap').forEach(draw);
  all();
  // the aria-label is in one language: redraw when the reader switches
  document.addEventListener('dit-lang', all);
})();
