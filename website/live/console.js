// BetterJOUR/NAL session adapter for the Banked website. GPL-2.0-or-later.
(() => {
  const byId = id => document.getElementById(id);
  const dialog = byId('live'), screen = byId('live-screen');
  const keys = byId('live-keys'), state = byId('live-state'), reset = byId('live-reset');
  const recover = byId('live-recovery');
  const buttons = [...dialog.querySelectorAll('[data-run]')];
  const toggle = byId("live-switch");
  const inline = byId('inline-console'), expanded = byId('expanded-console');
  const glass = screen.parentElement, hint = byId('inline-state');
  let intro = ['A0:VER', 'RSX LIST'];
  const sessions = new Map();
  const names = {mms:'63K MMS', 63:'63K', 62:'62K', rom:'RomWBW · SD0:'};
  let profile = 'mms';
  let requested = profile;
  let vm, terminal, timer, factory, loading = false, running = false, failed = false;

  async function loadFactory(profile) {
    for (const file of ['journal', ...(profile==='rom' ? ['romwbw'] : [])]) {
      if (file==='journal' ? window.Machine : window.RomMachine) continue;
      await new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = 'live/'+file+'.js?v=examples2';
        script.onload = resolve;
        script.onerror = () => reject(Error('Could not load '+file+'.'));
        document.head.append(script);
      });
    }
    const compressed = !!window.DecompressionStream;
    const name = 'live/banked-1.5.1-' + profile;
    const path = name + (compressed ? '.bin' : '.raw');
    const embedded = byId(path);
    const reply = await fetch(embedded ? embedded.textContent : path);
    if (!reply.ok) throw Error('Disk download failed.');
    const disk = new Uint8Array(8519680);
    if (compressed) {
      const stream = reply.body.pipeThrough(new DecompressionStream('gzip'));
      disk.set(new Uint8Array(await new Response(stream).arrayBuffer()));
    } else {
      disk.fill(0xe5);
      disk.set(new Uint8Array(await reply.arrayBuffer()));
    }
    const expected = {
      mms:'119782c6e47cbcdc0e94e0b935d72b05263f05913d844f0a49402aa015eb165a',
      rom:'1cb112e1e9ec6b2cdba0db0258b1f21cc564b2885a1dce301a594bd412029337',
      63:'a7be0cc3bcc55b43b62659a13056956693dad45cf6c7e02f421dc9de81078e26',
      62:'52c3a76d527d5d506d50927517f2ed316d0904ba9c5d1e2b6672c2e4c3fbc95b'
    };
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', disk));
    const hex = Array.from(digest, b => b.toString(16).padStart(2,'0')).join('');
    if (hex !== expected[profile]) throw Error('Disk verification failed.');
    const blank = () => new Uint8Array(256256).fill(0xe5);
    return profile === 'rom' ? [disk,exampleSD()] : [disk,blank(),blank()];
  }

  // Keep BASIC scrollback and handle the cursor and erase sequences used by TED.
  function display() {
    let lines = [''], row = 0, col = 0, escape = '', dirty = true, visible = true;
    let inverse = false, ansi = false;
    function down() {
      if (++row === lines.length) lines.push('');
      if (lines.length > 1200) { lines.shift(); row--; }
    }
    function emit(byte) {
      const c = byte & 127, ch = String.fromCharCode(c);
      dirty = true;
      if (c === 27) { escape = ch; return; }
      if (escape) {
        escape += ch;
        if (escape === '\x1b[' || (escape.length < 24 && /[0-9;?]/.test(ch))) return;
        const code = escape;
        escape = '';
        if (code === '\x1bD') down();
        if (code === '\x1b[E') { col=0; down(); }
        if (code === '\x1b[0;7m') inverse=true;
        if (code === '\x1b[0m') inverse=false;
        if (code === '\x1b[1;24r') ansi=true;
        if (code === '\x1b[2J') { lines = ['']; row = col = 0; }
        if (code === '\x1b[K') lines[row] = lines[row].slice(0,col);
        if (code === '\x1b[?25l') visible = false;
        if (code === '\x1b[?25h') visible = true;
        const position = /^\x1b\[(\d*)(?:;(\d*))?H$/.exec(code);
        if (position) {
          row = Math.max(0,lines.length-24) + Math.min(24,Number(position[1])||1)-1;
          col = Math.min(80,Number(position[2])||1)-1;
          while (lines.length <= row) lines.push('');
        }
        return;
      }
      if (c === 13) col = 0;
      else if (c === 10) {
        col = 0;
        down();
      } else if (c === 8) col = Math.max(0,col-1);
      else if (c === 9) col = Math.min(4096,col+8-col%8);
      else if (c === 12 || c === 28) { lines = ['']; row = col = 0; }
      else if (c >= 32 && c < 127 && col < 4096) {
        const line = lines[row];
        lines[row] = line.slice(0,col).padEnd(col) + (inverse ? String.fromCharCode(0xe000+c) : ch) + line.slice(col+1);
        col++;
      }
    }
    // Keep the guest's real output. Only space out the initial transcript.
    function opening() {
      if (!lines[row].startsWith('A0 [ROOT]>')) return false;
      if (intro.length === 2) {
        lines = [lines[row]];
        row = 0;
      } else {
        lines.splice(row++,0,'');
      }
      return true;
    }
    // Private-use characters retain reverse video until the next repaint.
    function styled(fragment,text) {
      for (const part of text.split(/([\ue020-\ue07e]+)/)) {
        if (!part) continue;
        if (part.charCodeAt(0)<0xe000) fragment.append(part);
        else {
          const span=document.createElement('span');
          span.className='inverse';
          span.textContent=Array.from(part,c=>String.fromCharCode(c.charCodeAt(0)-0xe000)).join('');
          fragment.append(span);
        }
      }
    }
    function paint(halted,force=false) {
      if (!dirty && !halted && !force) return;
      dirty = false;
      const line = lines[row].padEnd(col), cursor = document.createElement('mark');
      cursor.textContent = String.fromCharCode((line.charCodeAt(col) || 32)&127);
      const before = lines.slice(0,row).concat(line.slice(0,col)).join('\n');
      const after = [line.slice(col+1), ...lines.slice(row+1)].join('\n');
      if (!visible || halted) {
        const all=document.createDocumentFragment();
        styled(all,lines.join('\n'));
        screen.replaceChildren(all);
      }
      else {
        const fragment = document.createDocumentFragment();
        // Keep older scrollback in one text node during long sessions.
        const cut = before.lastIndexOf('\n', Math.max(0,before.length-2400)) + 1;
        if (cut) styled(fragment,before.slice(0,cut));
        for (const part of before.slice(cut).split(/(^A\d+ \[[^\n\]]+\]> |^BetterCP\/M Banked [^\n]+|^TPA available:[^\n]+)/gm)) {
          if (/^(A\d+ \[|BetterCP\/M Banked |TPA available:)/.test(part)) {
            const span = document.createElement('span');
            span.className = part.startsWith('A') ? 'dim' : 'amber';
            span.textContent = part;
            fragment.append(span);
          } else styled(fragment,part);
        }
        fragment.append(cursor);
        styled(fragment,after);
        screen.replaceChildren(fragment);
      }
      screen.scrollTop = screen.scrollHeight;
      if (cursor.isConnected && cursor.offsetLeft > screen.scrollLeft + screen.clientWidth - 25)
        screen.scrollLeft = cursor.offsetLeft - screen.clientWidth + 40;
      if (col < 10) screen.scrollLeft = 0;
      else if (cursor.isConnected && cursor.offsetLeft < screen.scrollLeft)
        screen.scrollLeft = Math.max(0,cursor.offsetLeft - 24);
    }
    return {emit,paint,opening,get ansi(){return ansi}};
  }

  function status(label) {
    if (state.textContent !== label) state.textContent = label;
    const starting = loading || !!intro;
    const message = failed ? 'Boot failed. Expand to retry.' : starting ? 'Starting Banked…' :
      vm?.proc.halted ? 'Halted. Expand to reset.' : 'Click to type · ' + names[profile];
    if (hint.textContent !== message) hint.textContent = message;
    reset.disabled = toggle.disabled = starting;
    toggle.value = profile;
    const rom=profile==='rom';
    byId('storage-note').hidden=!rom;
    byId('cpmsim-note').hidden=rom;
    for (const button of buttons)
      button.hidden = !['DIR','RSX LIST','ctrl'].includes(button.dataset.run) && button.hasAttribute('data-rom')!==rom;
    recover.disabled = !vm || starting || failed;
    for (const button of buttons)
      button.disabled = starting || !vm || failed || vm.proc.halted || (running && button.dataset.run !== 'ctrl');
  }
  function fail(error) {
    intro = null;
    failed = true;
    running = false;
    status('Stopped');
    screen.textContent += '\n' + error.message + '\nUse Reset disks to retry.';
    screen.scrollTop = screen.scrollHeight;
  }
  function tick() {
    clearTimeout(timer);
    if (document.hidden || !vm || failed) return;
    try {
      const until = performance.now()+12;
      while (running && performance.now() < until) {
        const waiting = vm.run(24000);
        running = !vm.proc.halted && (!waiting || vm.queue.length > 0);
      }
      // Wait for each guest prompt. Early keystrokes interrupt STARTUP.SUB.
      if (intro && !running) {
        if (!vm.proc.halted && terminal.opening() && intro.length) {
          for (const c of intro.shift()+'\r') vm.queue.push(c.charCodeAt(0));
          running = true;
        } else intro = null;
      }
      if (!intro) terminal.paint(vm.proc.halted);
      status(vm.proc.halted ? 'Halted · Reset disks to boot' : running ? 'Running…' : 'Ready · '+names[profile]);
      if (running) timer = setTimeout(tick,0);
    } catch (error) { fail(error); }
  }
  function focus() { keys.focus({preventScroll:true}); }
  function send(text) {
    if (!vm || vm.proc.halted || failed || intro) return;
    for (const c of text.slice(0,4096))
      if (c.charCodeAt(0)<128 && vm.queue.length<4096) vm.queue.push(c.charCodeAt(0));
    running = true;
    tick();
  }
  let disks;
  function start(recovery) {
    clearTimeout(timer);
    terminal = display();
    vm = (profile==='rom' ? RomMachine : Machine)(disks,terminal.emit);
    vm.queue.push(recovery ? 82 : 13);
    running = true;
    tick();
  }
  async function boot() {
    if (loading) return;
    loading = true;
    failed = false;
    vm = null;
    screen.textContent = 'BetterCP/M Banked 1.5.1\nLoading '+names[profile]+'…';
    status('Loading…');
    try {
      factory ??= await loadFactory(profile);
      disks = factory.map(d => d.slice());
      loading = false;
      start(false);
    } catch (error) { loading = false; fail(error); }
    if (requested!==profile) selectSession(requested);
  }
  // Switching cards never discards the other machine's disks or input.
  async function selectSession(target) {
    if (!Object.hasOwn(names,target)) return;
    requested=target;
    if (loading || profile===target) return;
    clearTimeout(timer);
    if (vm && !failed) sessions.set(profile,{vm,terminal,disks,factory,running,intro});
    profile=target;
    failed=false;
    if (sessions.has(target)) {
      ({vm,terminal,disks,factory,running,intro}=sessions.get(target));
      sessions.delete(target);
      terminal.paint(vm.proc.halted,true);
      tick();
    } else {
      intro=null;
      factory=null;
      await boot();
    }
  }
  byId('try-live').addEventListener('example', event => {
    selectSession(event.detail);
    byId('try-live').click();
  });
  byId('try-live').onclick = () => {
    focus();
    // Return to the top unless the stacked layout would hide the console.
    const frame = inline.parentElement;
    if (frame.getBoundingClientRect().bottom + window.scrollY <= window.innerHeight)
      window.scrollTo({top:0});
    else frame.scrollIntoView({block:'center'});
  };
  byId('expand-console').onclick = () => {
    expanded.append(glass);
    dialog.showModal();
    screen.scrollTop = screen.scrollHeight;
    focus();
    if (!vm && !failed) boot();
    else tick();
  };
  byId('live-close').onclick = () => dialog.close();
  dialog.onclose = () => {
    if (dialog.open) return;
    inline.append(glass);
    screen.scrollTop = screen.scrollHeight;
  };
  document.addEventListener('visibilitychange', tick);
  recover.onclick = () => {
    if (confirm('Restart in recovery with the current disks? Unsaved work will be lost.')) start(true);
    focus();
  };
  toggle.onchange = () => {
    selectSession(toggle.value);
    focus();
  };
  reset.onclick = () => {
    if (!vm || confirm('Discard this session’s disk changes and restart Banked?')) boot();
    focus();
  };
  screen.onfocus = focus;
  inline.onclick = focus;
  screen.onclick = focus;
  for (const button of buttons) button.onclick = () => {
    focus();
    send(button.dataset.run === 'ctrl' ? '\x03' : button.dataset.run+'\r');
  };
  keys.onkeydown = e => {
    if (e.altKey || e.metaKey || e.isComposing || e.key === 'Tab') return;
    if (e.key==='Escape' && terminal?.ansi) {
      e.preventDefault();
      send('\x1b');
      return;
    }
    const special = {Enter:13,Backspace:8,Delete:127,ArrowLeft:19,ArrowRight:4,ArrowUp:11,ArrowDown:10};
    const code = special[e.key] ?? (e.key.length===1 ?
      (e.ctrlKey ? e.key.toUpperCase().charCodeAt(0)&31 : e.key.charCodeAt(0)) : null);
    if (code == null || code>127) return;
    e.preventDefault();
    send(String.fromCharCode(code));
  };
  keys.onbeforeinput = e => {
    if (e.inputType === 'deleteContentBackward') { e.preventDefault(); send('\b'); }
  };
  // Ctrl+J and ArrowDown send byte 10. Only pasted or typed text needs CR conversion.
  const sendText = text => send(text.replace(/\r?\n/g,'\r'));
  keys.oninput = () => { const text = keys.value; keys.value = ''; if (text) sendText(text); };
  keys.onpaste = e => { e.preventDefault(); sendText(e.clipboardData.getData('text')); };
  boot();
})();
