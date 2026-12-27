// BetterCP/M Banked 1.3 · minimal in-memory HBIOS environment for the storage examples.
// SPDX-License-Identifier: GPL-2.0-or-later
function RomMachine(images,emit) {
  const memory=new Uint8Array(64*16384), pages=[60,61,62,63], queue=[];
  const addr=a=>pages[(a&65535)>>14]*16384+(a&16383);
  const read=a=>memory[addr(a)], write=(a,v)=>{memory[addr(a)]=v};
  const proc=cpu({read,write,input:()=>255,output}), r=proc.r;
  const pair=i=>r[i]*256+r[i+1], set=(i,x)=>{r[i]=x>>8;r[i+1]=x};
  const [ide,sd]=images, disks=[null,null,ide,sd], position=[0,0,0,0];
  let idle=0;
  function select(bank) {
    pages[0]=32+2*(bank&15);
    pages[1]=pages[0]+1;
    write(0xffe0,bank);
  }
  function output(port,value) {
    if (port>=0x78 && port<=0x7b) pages[port-0x78]=value&63;
    if (port===0xf3) select(value);
    if (port!==0xf0) return;
    const fn=r[0], unit=r[1], disk=disks[unit];
    let rc=0;
    switch(fn) {
      case 0: idle=0; r[3]=queue.shift()??0;break;
      case 1: idle=0; emit(r[3]); break;
      case 2: if(queue.length)rc=1;else idle++;break;
      case 0xf3:r[1]=read(0xffe0);break;
      case 0xf8:
        switch(unit) {
          case 0x10:r[3]=4;break;
          case 0xe0:set(2,0x0200);break;
          case 0xf2:set(2,0x888e);break;
          case 0xf5:set(4,0x8903);r[3]=128;break;
          default:rc=255;
        }
        break;
      case 0x17:
        if(!disk){rc=255;break}
        r[1]=unit===2?0x30:0x32;
        set(2,unit===2?0x0300:0x0400);break;
      case 0x1a:
        if(!disk){rc=255;break}
        set(0,512);set(2,disk.length>>>25);set(4,disk.length/512);break;
      case 0x12:{
        const lba=(pair(2)&32767)*65536+pair(4);
        if(!disk || lba>=disk.length/512)rc=255;
        else position[unit]=lba*512;
        break;
      }
      case 0x13:case 0x14:{
        const n=r[3]*512, dma=pair(4), start=position[unit];
        if(!disk||start+n>disk.length||dma+n>65536){rc=255;break}
        for(let i=0;i<n;i++) {
          if(fn===0x13)write(dma+i,disk[start+i]);
          else disk[start+i]=read(dma+i);
        }
        position[unit]+=n;
        set(4,dma+n);break;
      }
      default:rc=255;
    }
    r[7]=rc;r[6]=rc?0:64;
  }
  // Load the HD512 bootstrap and install the two common firmware call gates.
  select(0x8e);
  memory.set([0xc3,0,0x10],addr(0));
  memory.set(ide.subarray(1536,2048),addr(0x1000));
  memory.set([0xd3,0xf0,0xc9,0xd3,0xf3,0xc9],addr(0xfff0));
  function run(n) {
    if(queue.length)idle=0;
    while(n-- && !proc.halted && idle<180)proc.step();
    return idle>=180;
  }
  return {run,proc,queue};
}

// One 2 MiB FAT12 partition on a 4 MiB SD card. WORK.DSK contains
// 77 tracks x 26 records x 128 bytes, initially blank CP/M media.
function exampleSD() {
  const sd = new Uint8Array(8192*512);
  const view = new DataView(sd.buffer);
  const word = (at,n) => view.setUint16(at,n,true);
  const long = (at,n) => view.setUint32(at,n,true);
  const text = (at,s) => sd.set(Array.from(s,c=>c.charCodeAt(0)),at);
  sd[450]=1;
  long(454,2048); long(458,4096); word(510,0xaa55);
  const b=2048*512;
  sd.set([0xeb,0x3c,0x90],b);
  text(b+3,'BANKED13');
  word(b+11,512); sd[b+13]=1; word(b+14,1); sd[b+16]=2;
  word(b+17,512); word(b+19,4096); sd[b+21]=248; word(b+22,12);
  word(b+24,16); word(b+26,4); long(b+28,2048); sd[b+38]=41;
  text(b+43,'NO NAME    FAT12   '); word(b+510,0xaa55);
  const fat=b+512;
  sd.set([248,255,255],fat);
  for(let i=2;i<=502;i++) {
    const pos=fat+Math.floor(i*3/2), next=i===502 ? 0xfff : i+1;
    word(pos,view.getUint16(pos,true)|(next<<((i&1)*4)));
  }
  sd.copyWithin(b+13*512,fat,b+13*512);
  const entry=b+25*512, data=b+57*512;
  text(entry,'WORK    DSK'); sd[entry+11]=32;
  word(entry+26,2); long(entry+28,256256);
  sd.fill(229,data,data+256256);
  return sd;
}
