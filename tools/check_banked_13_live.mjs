// Node 22+. Run actual guest programs with the website's console and local media.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const read=name=>readFileSync(new URL('../website/'+name,import.meta.url));
const html=read('index.html').toString();
const examples=[...html.matchAll(/<article class="card feature" data-live="(\w+)">[\s\S]*?<pre>([^<]*)<\/pre>/g)];
assert.equal(examples.length,13);
for (const compressed of [true,false]) {
  let active, ticks=0;
  class Element {
    children=[]; events={}; dataset={}; hidden=false;
    append(...parts){this.children.push(...parts);for(const p of parts)if(typeof p==='object')p.parentElement=this}
    replaceChildren(...parts){this.children=[];this.append(...parts)}
    get textContent(){return this.children.map(p=>p.textContent??p).join('')}
    set textContent(s){this.replaceChildren(s)}
    querySelectorAll(){return []}
    querySelector(){return this.children[0]}
    setAttribute(name,val){this[name]=val}
    hasAttribute(name){return name==='data-live'}
    focus(){active=this}
    contains(el){return this.children.includes(el)}
    showModal(){this.open=true}
    close(){this.open=false;this.onclose()}
    addEventListener(name,fn){this.events[name]=fn}
    dispatchEvent(e){this.events[e.name](e)}
    click(){assert.ok(!this.disabled&&!this.hidden);(this.onclick??this.events.click)()}
    getBoundingClientRect(){return {bottom:600}}
    scrollIntoView(){}
  }
  const elements=new Map([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],new Element()]));
  const get=id=>elements.get(id), element=()=>new Element();
  const keys=get('live-keys'),screen=get('live-screen'),toggle=get('live-switch');
  const glass=element();glass.append(screen,keys);get('inline-console').append(glass);
  element().append(get('inline-console'));
  const cards=examples.map(([,target])=>{
    const c=element(),pages=element(),front=element();
    c.dataset.live=target;front.append(element());pages.append(front,element());c.append(pages);return c;
  });
  const context={
    Response, crypto, DecompressionStream:compressed ? DecompressionStream : undefined,
    performance:{now:()=>{if (++ticks>6000)throw Error('CPU timeout');return 0}},
    clearTimeout,setTimeout,confirm:()=>true,scrollY:1000,innerHeight:800,
    CustomEvent:class {constructor(name,args){this.name=name;this.detail=args.detail}},
    fetch:path=>new Response(read(path)),
    document:{getElementById:get,createElement:element,createDocumentFragment:element,
      addEventListener(){},querySelectorAll:()=>cards,head:{append(script){
        runInNewContext(read(script.src.split('?')[0]).toString(),context);script.onload();
      }}}
  };
  context.window=context;
  const text=()=>screen.textContent;
  const check=s=>assert.ok(text().includes(s),s+' missing in '+text().slice(-700));
  function send(line){
    ticks=0;
    keys.onpaste({preventDefault(){},clipboardData:{getData:()=>line}});
  }
  const press=key=>keys.onkeydown({key,preventDefault(){}});
  async function ready() {
    for(let i=0;i<1000 && !/^(Ready|Stopped|Halted)/.test(get('live-state').textContent);i++)
      await new Promise(resolve=>setTimeout(resolve,5));
    assert.match(get('live-state').textContent,/^Ready/,text().slice(-500));
  }
  async function example(n) {
    const [launch,,,next]=cards[n-1].children[1].children;
    next.click();active=null;launch.click();await ready();
    assert.equal(active,keys);
    assert.equal(toggle.value,examples[n-1][1]);
    if(n===13)get('expand-console').click();
    for(const cmd of examples[n-1][2].replaceAll('&gt;','>').split('\n')){
      if(n===10 && cmd==='RSX LOAD SHELL' && text().includes('SHLL 1.0'))continue;
      send(cmd+'\r');
    }
    assert.doesNotMatch(text(),/RSX rejected|Invalid STAT command|Monitor request rejected|Assignment unchanged/);
  }
  runInNewContext(html.slice(html.lastIndexOf('(() => {',html.indexOf('const live = document')),html.indexOf('</script><dialog')),context);
  runInNewContext(read('live/console.js').toString(),context);
  await ready();assert.equal(active,undefined);check('TPA available: 63K');
  await example(1);check('PASS 64512 through FCFFh');
  await example(2);check('IDE0:0-0  HBIOS unit 2');
  await example(3);check('A7 [NOTES]> ROOT:');check('PASS 64512');
  send('NOTES:\r');send('VER\r');assert.match(text(),/A7 \[NOTES\]> VER *\nBetterCP\/M Banked 1.3/);send('ROOT:\r');
  await example(4);check('BANKED   TXT  1K');
  await example(5);check('SD0:/');check('WORK.DSK          256256');check('IDE0:0-0');
  await example(6);check('SHLL 1.0');assert.match(text(),/SHLL 1.0[\s\S]*PASS 64512/);
  await example(7);check('GAMES A0>');send('PROMPT\r');
  await example(8);check('README   TXT');check('A: R/W, Space:');keys.onkeydown({key:'k',ctrlKey:true,preventDefault(){}});
  assert.match(text(),/D \*\.TXT;STAT\s*$/);press('Enter');
  await example(9);check('Association saved');check('TED>');send('F\r');check('A0:README.TXT');send('EX\r');
  await example(10);check('Menu (number');send('11ECHO\r');check('*1 ADMTST.COM');send('XX');send('MENU\r');
  send('P');await example(11);assert.match(text(),/Space:[\s\S]*WAKE[\s\S]*Menu \(number/);send('X');
  await example(12);check('Free bytes');check('MAXALLOC');
  await example(13);check('T Tools');press('T');check('System status');press('Enter');check('System information');
  press('D');check('Popup layers: 2');press('Escape');assert.ok(!text().includes('Popup layers: 2'));
  press('Escape');press('Escape');check('A0 [ROOT]>');send('VER\r');check('BetterCP/M Banked 1.3');
  get('live-close').click();assert.equal(glass.parentElement,get('inline-console'));
  get('live-reset').click();await ready();
  send('RSX LOAD SHELL\r');send('MENU\r');send('11ECHO\r');check('*1 ADMTST.COM');
  send('XX');send('RSX UNLOAD SHLL\r');send('RSX LIST\r');
  assert.doesNotMatch(text(),/RSX rejected/);
  console.log('PASS all Explore examples',compressed?'gzip':'raw');
  for(const profile of [63,62]){
    toggle.value=String(profile);toggle.onchange();await ready();
    function run(line,expected) {
      const before=text().length;
      send(line);
      if(expected)assert.ok(text().slice(text().length<before?0:before-3).includes(expected),line+' expected '+expected+' in '+text().slice(-380));
    }
    const big=profile===63?'PASS 64512 through FCFFh':'62 KiB COM passed';
    run('BIG\r',big);
    run('RSX LIST\r','TPA available: '+profile+'K');
    run('STAT MEM /PAUSE\r','-- More --');
    run(' ',profile*1024+' bytes');
    run('HELP STAT\r','Choice');
    run('Q','[ROOT]>');
    run('SUBMIT ASK\r','Both lines returned');
    run('MOUNT B: WORK\r','Mount refused');
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('DIR B:\r','241K FREE');
    run('PIP B:=A:BANKED.TXT\r','[ROOT]>');
    run('MOUNT B: /U\r','Image offline');
    run('MOUNT B: WORK.DSK /RO\r','mounted read-only');
    run('PIP B:COPY.TXT=A:BANKED.TXT\r','R/O');
    run('TYPE B:BANKED.TXT\r','BetterCP/M Banked 1.3');
    run('DUP /VERIFY B:\r','All sectors readable');
    run('CONFIG /SET M RAM\r','Drive changed');
    run('PIP M:=A:BIG.COM[OV]\r','[ROOT]>');
    run('M:BIG\r',big);
    get('live-recovery').onclick();
    check('[V]erify');
    run('V','Checks passed');
    run('B','[ROOT]>');
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('DIR B:\r','BANKED   TXT');
    run('EXIT\r');
    assert.match(get('live-state').textContent,/Halted/);
    get('live-reset').click();await ready();
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('DIR B:\r','241K FREE');
    console.log('PASS',profile,compressed?'gzip':'E5 padding');
  }
}

