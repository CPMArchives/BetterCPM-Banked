// Run the shipped offline installer with file-picker and download test doubles.
// Node 22+, no dependencies. Only use trusted Banked builds.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const [lab, kit, dest] = process.argv.slice(2);
fs.mkdirSync(dest, {recursive:true});
const html = fs.readFileSync(path.join(kit,'Install-Banked.html'),'utf8');
const script = html.split('<script>')[1].split('</script>')[0];
for (const kind of ['hd1k','hd512']) {
  const original = fs.readFileSync(path.join(lab,kind+'_combo.img'));
  const slice = fs.readFileSync(path.join(kit,kind+'_banked.img'));
  const size = kind==='hd1k' ? 8388608 : 8519680;
  assert.equal(slice.length,size);
  assert.equal(original.length,6*size+(kind==='hd1k'?1048576:0));
  let download;
  const slot = {
    replaceChildren(){this.options=[];this.value=null},
    add(o){this.options.push(o);this.value??=o.value},
    get length(){return this.options.length}
  };
  const elements = {slot, file:{}, save:{}, status:{}, boot:{}};
  const document = {
    getElementById:id=>elements[id],
    createElement:()=>({click(){download=this.href}})
  };
  const context = {document,Blob,Response,atob,DecompressionStream,
    URL:{createObjectURL:b=>b}, Option:class{constructor(t,v){this.value=String(v)}}};
  vm.runInNewContext(script,context);
  async function install(parts,n,expected) {
    elements.file.files=[new Blob(parts)];
    await elements.file.onchange();
    assert.equal(slot.value,String(n),elements.status.textContent);
    assert.equal(elements.save.disabled,false);
    download=null;
    await elements.save.onclick();
    assert.ok(download,elements.status.textContent);
    const output=Buffer.from(await download.arrayBuffer());
    assert.ok(output.equals(Buffer.concat(expected)),'Unexpected bytes in '+kind+' slice '+n);
    const file=path.join(dest,kind+(n===6?'-installed':'-second')+'.img');
    fs.writeFileSync(file,output,{flag:'wx'});
    console.log('PASS',kind,'slice',n,output.length,'bytes');
    return output;
  }
  const first=await install([original],6,[original,slice]);
  const sentinel=Buffer.alloc(size,0x58);
  await install([first,Buffer.alloc(size,229),sentinel],7,[first,slice,sentinel]);
  assert.deepEqual(slot.options.map(o=>o.value),['7','9']);
}
