from pathlib import Path
def edit(f,a,b):
 p=Path(f);s=p.read_text();assert s.count(a)==1,a;p.write_text(s.replace(a,b))
edit('rc2014.c','return sio_read(sio, sio_port[addr & 3]);','''{
        uint8_t v=sio_read(sio,sio_port[addr & 3]);
        if(addr==0x82 && !access("stall",0)) {
            if(access("blocked",0)) {
                fclose(fopen("blocked","a"));
                while(!access("holdpoll",0)) usleep(1000);
            }
            return !access("mismatch",0) ? 4 : v & ~4;
        }
        return v;
    }''')
edit('z80sio.c','chan->data[2] = c;', '''FILE *fp=fopen("overrun","a");
        fprintf(fp,"SIO %02x WR1=%02x\\n", c,chan->wr[1]); fclose(fp);
        chan->data[2] = c;''')
edit('acia.c','acia->status |= 0x20;', '''{ FILE *fp=fopen("overrun","a"); fprintf(fp,"ACIA %02x\\n",acia->rxchar); fclose(fp); acia->status |= 0x20; }''')
edit('z80sio.c','chan->intbits &= ~m;', '''uint8_t prior = chan->intbits;
    chan->intbits &= ~m;
    if ((prior & INT_ERR) && !(chan->intbits & INT_ERR)) {
        FILE *log = fopen("ack","a");
        if (!log) abort();
        fprintf(log,"mask=%02x before=%02x after=%02x\\n",m,prior,chan->intbits);
        fclose(log);
    }''')
