// Node 22+. Run actual guest programs with the website's console and local media.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const read=name=>readFileSync(new URL('../website/'+name,import.meta.url));
const version=process.argv[2] || '1.5.1';
assert.match(version,/^\d+\.\d+\.\d+$/);
const versionPattern=version.replaceAll('.', '\\.');
const html=read('index.html').toString();
const examples=[...html.matchAll(/<article class="card feature" data-live="(\w+)">([\s\S]*?)<\/article>/g)]
  .map(([,target,body])=>({target,commands:[...body.matchAll(/<pre>([^<]*)<\/pre>/g)]
    .map(([,code])=>code.replaceAll('&gt;','>').split('\n'))}));
assert.equal(examples.length,15);
const total=examples.reduce((n,c)=>n+c.commands.length,0);
for(const [compressed,fresh] of [[true,false],[false,true]]) {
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
  const cards=examples.map(({target,commands})=>{
    const c=element(),pages=element();
    c.dataset.live=target;
    for(let n=0;n<=commands.length;n++){
      const panel=element(),heading=element();
      heading.textContent='Panel '+n;
      panel.append(heading);pages.append(panel);
    }
    c.append(pages);return c;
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
  runInNewContext(html.slice(html.lastIndexOf('(() => {',html.indexOf('const live = document')),html.indexOf('</script><dialog')),context);
  runInNewContext(read('live/console.js').toString(),context);
  await ready();assert.equal(active,undefined);check('TPA available: 63K');check('BetterCP/M Banked '+version);
  const ctrl=key=>keys.onkeydown({key,ctrlKey:true,preventDefault(){}});
  const cmd=s=>send(s+'\r');
  // The introductory VER demo clears startup. Test unfiltered boots separately.
  if (process.argv[2]) {
    for(const profile of ['mms','63','62','rom']){
      toggle.value=profile;toggle.onchange();await ready();
      get('live-reset').click();await ready();
      check('BetterCP/M Banked '+version+' '+(profile==='rom'?'RomWBW':'cpmsim'));
      check('Banked '+version+'   A0: system');
      assert.ok(!text().includes('HBIOS study'));
      for(const line of ['VER','VER /V','TYPE BANKED.TXT','STAT MEM']){
        cmd(line);
        const reply=text().split('> '+line).at(-1);
        assert.ok(reply.includes('BetterCP/M Banked '+version),line+' '+reply.slice(-500));
        if(line==='STAT MEM')check('Banked '+version+' Memory map');
      }
      console.log('PASS startup',profile,compressed?'gzip':'raw');
    }
    toggle.value='mms';toggle.onchange();await ready();
    get('live-reset').click();await ready();
  }
  let tested=0,loaded=false;
  for(const [index,card] of cards.entries()){
    const {target,commands}=examples[index];
    const [pages,pager]=card.children;
    const [launch,prev]=pager.children, next=pager.children.at(-1);
    const dots=pager.children.find(e=>e.className==='page-dots');
    function nav(n){
      assert.equal(launch.hidden,n===0);
      assert.equal(prev.disabled,n===0);
      assert.equal(next.disabled,n===commands.length);
      assert.deepEqual(pages.children.map(e=>e['aria-hidden']),pages.children.map((_,i)=>String(i!==n)));
      if(commands.length>1){
        assert.equal(dots.children.length,commands.length+1);
        assert.deepEqual(dots.children.map(e=>e.className),pages.children.map((_,i)=>i===n?'current':''));
      }else assert.equal(dots,undefined);
    }
    nav(0);
    for(const [j,lines] of commands.entries()){
      const id=(index+1)+'.'+(j+1);
      next.click();nav(j+1);active=null;launch.click();await ready();
      assert.equal(active,keys);assert.equal(toggle.value,target);
      if(fresh){get('live-reset').click();await ready();loaded=false;}
      if(index===10){
        if(!loaded){cmd('RSX LOAD SHELL');loaded=true;}
        cmd('MENU');send(j===0?'P':'1P');
      }
      if(index===12&&j>0)get('expand-console').click();
      const start=text().length;
      const out=()=>text().slice(Math.max(0,start-5));
      const expect=pattern=>assert.match(out(),pattern,id+' '+out().slice(-500));
      for(const line of lines){
        if(line==='RSX LOAD SHELL'&&loaded)continue;
        if(id==='8.2'){send(line);ctrl('a');ctrl('t');cmd('THREE');}
        else cmd(line);
        if(line==='RSX LOAD SHELL')loaded=true;
        if(line==='RSX UNLOAD SHLL')loaded=false;
      }
      assert.doesNotMatch(out(),/RSX rejected|Invalid STAT command|Monitor request rejected|Assignment unchanged|Mount refused|VAR invalid|BDOS Err|Bad command/,id);
      switch(id){
        case '1.1':expect(/cpmsim[\s\S]*TPA available: 63K/);break;
        case '1.2':expect(/PASS 64512 through FCFFh/);break;
        case '2.1':expect(/IDE0:0-0  HBIOS unit 2/);break;
        case '2.2':expect(/A:=IDE0:0/);cmd('ASSIGN');expect(/B:=HOST/);break;
        case '3.1':expect(/A7 \[NOTES\]> ROOT:[\s\S]*A0 \[ROOT\]>/);break;
        case '3.2':expect(new RegExp(String.raw`PATH: A0:[\s\S]*A7[^\n]*> VER \/V *\nBetterCP\/M Banked ${versionPattern}`));break;
        case '4.1':expect(/mounted read\/write[\s\S]*BANKED   TXT  1K[\s\S]*Image offline/);break;
        case '4.2':expect(/Image offline[\s\S]*mounted read\/write[\s\S]*241K FREE[\s\S]*Image offline/);break;
        case '4.3':expect(/mounted read-only[\s\S]*Bytes Remaining On B:[\s\S]*Image offline/);break;
        case '4.4':expect(/Drive changed[\s\S]*PASS 64512/);break;
        case '5.1':expect(/SD0:\/[\s\S]*WORK.DSK +256256/);break;
        case '5.2':expect(/SD0 FAT12 image mounted read\/write[\s\S]*241K FREE[\s\S]*Image offline/);break;
        case '5.3':expect(new RegExp(String.raw`BetterCP\/M Banked ${versionPattern} +- RomWBW HBIOS[\s\S]*Image offline`));
          cmd('MOUNT K: SD0:/WORK.DSK');cmd('DIR K:');expect(/BANKED   TXT/);cmd('MOUNT K: /U');break;
        case '6.1':expect(/NDR  2.0[\s\S]*ROOT +A0:/);break;
        case '6.2':expect(/SHLL 1.0[\s\S]*PASS 64512[\s\S]*RSX updated/);break;
        case '7.1':expect(/LAB A0>[\s\S]*LAB A7>[\s\S]*A0 \[ROOT\]>/);break;
        case '7.2':expect(/GAMES A0>[\s\S]*TOOLS A0>[\s\S]*A0 \[ROOT\]>/);break;
        case '7.3':expect(/README +TXT/);break;
        case '7.4':expect(/A0:\[ROOT\] \| A7:[\s\S]*PATH: A0:\[ROOT\]/);break;
        case '7.5':expect(/\nPROJECT=TOOLS\n/);break;
        case '7.6':expect(/A0:PATH A0:[\s\S]*Enter: boot/);press('Enter');check('LAB A0>');
          cmd('CONFIG /PROMPT');cmd('PROMPT');assert.match(text(),/A0 \[ROOT\]> *$/);break;
        case '8.1':
          ctrl('k');assert.match(text(),/ECHO SECOND *$/);
          ctrl('k');assert.match(text(),/ECHO FIRST *$/);
          ctrl('j');assert.match(text(),/ECHO SECOND *$/);
          press('ArrowUp');assert.match(text(),/ECHO FIRST *$/);
          press('ArrowDown');assert.match(text(),/ECHO SECOND *$/);
          press('Enter');expect(/\nSECOND\n[\s\S]*\nSECOND\n/);
          send('ECHO LF\nECHO CRLF\r\n');
          expect(/\nLF\n[\s\S]*\nCRLF\n/);
          break;
        case '8.2':expect(/\nONE THREE\n/);break;
        case '8.3':expect(/README +TXT[\s\S]*At A0: run SUBMIT ASK/);break;
        case '8.4':expect(/\nHELLO WORLD\n/);break;
        case '8.5':expect(/README +TXT[\s\S]*A: R\/W, Space:/);break;
        case '9.1':expect(/Association saved[\s\S]*TED>/);cmd('F');check('A0:README.TXT');cmd('EX');break;
        case '9.2':expect(/Association saved[\s\S]*Both lines returned/);break;
        case '10.1':send('11ECHO\r');expect(/\*1 ADMTST.COM/);send('XX');break;
        case '10.2':send('1');send(out().match(/(\d) BANKED.TXT/)[1]);cmd('TYPE');expect(new RegExp(String.raw`BetterCP\/M Banked ${versionPattern} +- cpmsim[\s\S]*\*\d BANKED.TXT`));send('XX');break;
        case '11.1':expect(/Space:[\s\S]*WAKE[\s\S]*Menu \(number/);send('X');break;
        case '11.2':expect(/RSX updated[\s\S]*NDR  2.0/);assert.ok(!out().includes('SHLL 1.0'));break;
        case '12.1':
          expect(/576 KiB banked \+ 28 KiB shared = 604 KiB total/);
          expect(/Managed +128 KiB \(131,072 bytes\)[\s\S]*Free +119\.375 KiB \(122,240 bytes\)/);
          break;
        case '12.2':expect(/Free +119\.375 KiB[\s\S]*MAXALLOC +119\.125 KiB \(121,984 bytes\)/);break;
        case '13.1':check('ANSI console, TCAP 2.0');check('Basic console');break;
        case '13.2':check('T Tools');press('T');check('System status');press('Escape');press('Q');assert.match(text(),/A0 \[ROOT\]> *$/);break;
        case '13.3':check('T Tools');press('T');check('System status');press('Enter');check('System information');
          press('D');check('Popup layers: 2');press('Escape');assert.ok(!text().includes('Popup layers: 2'));
          press('Escape');press('Escape');assert.match(text(),/A0 \[ROOT\]> *$/);break;
        case '3.3':expect(/A7[^\n]*> POP *\nA0 \[ROOT\]>/);break;
        case '7.7':expect(/\nSOURCE\n/);break;
        case '14.1':expect(/A7[^\n]*> ECHO %JOB% *\nEDIT\n[\s\S]*A7[^\n]*> POP *\nA0 \[ROOT\]>/);break;
        case '15.1':expect(/RCP\.CPX[\s\S]*TPA available: 63K/);break;
        case '15.2':expect(/BANKED +TXT[\s\S]*A0:DIR[\s\S]*BANKED +TXT +4K[\s\S]*K FREE/);break;
        default:assert.fail('Untested example '+id);
      }
      if(index===12&&j>0)get('live-close').click();
      tested++;
      console.log('PASS',id);
    }
    for(let i=commands.length-1;i>=0;i--){prev.click();nav(i)}
  }
  assert.equal(total,tested);
  console.log('PASS',tested,'Explore examples',compressed?'gzip, sequential':'raw, fresh sessions');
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
    run('A0:DIR B:\r','241K FREE');
    run('PIP B:=A:BANKED.TXT\r','[ROOT]>');
    run('MOUNT B: /U\r','Image offline');
    run('MOUNT B: WORK.DSK /RO\r','mounted read-only');
    run('PIP B:COPY.TXT=A:BANKED.TXT\r','R/O');
    run('TYPE B:BANKED.TXT\r','BetterCP/M Banked '+version);
    run('DUP /VERIFY B:\r','All sectors readable');
    run('CONFIG /SET M RAM\r','Drive changed');
    run('PIP M:=A:BIG.COM[OV]\r','[ROOT]>');
    run('M:BIG\r',big);
    get('live-recovery').onclick();
    check('[V]erify');
    run('V','Checks passed');
    run('B','[ROOT]>');
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('A0:DIR B:\r','BANKED   TXT');
    run('EXIT\r');
    assert.match(get('live-state').textContent,/Halted/);
    get('live-reset').click();await ready();
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('A0:DIR B:\r','241K FREE');
    console.log('PASS',profile,compressed?'gzip':'E5 padding');
  }
}
