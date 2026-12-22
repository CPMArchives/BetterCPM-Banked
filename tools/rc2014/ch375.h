/* CH375 parallel host-mode subset used by RomWBW 3.6 ch.asm/chusb.asm.
 * One file-backed USB mass-storage device. No FAT or CP/M knowledge. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>

static struct {
    int fd;
    uint32_t blocks, lba;
    unsigned command, pos, packet, writing, active, status, length;
    uint8_t sector[512], reply[65];
} ch = { .fd = -1 };

static int ch_trace = -1;

static void ch_open(void)
{
    const char *path = getenv("RC2014_USB0");
    struct stat st;
    if (!path) return;
    ch.fd = open(path, O_RDWR | O_NOFOLLOW);
    if (ch.fd < 0 || fstat(ch.fd, &st) || !S_ISREG(st.st_mode) ||
        st.st_size <= 0 || st.st_size % 512 || st.st_size/512 > INT32_MAX) {
        fprintf(stderr, "USB0 requires a writable whole-sector disk image\n");
        exit(1);
    }
    ch.blocks = st.st_size / 512;
    /* Optional one line per accepted sector request, outside the UART. */
    const char *trace = getenv("RC2014_USB_TRACE");
    if (trace && *trace) {
        ch_trace = open(trace, O_WRONLY | O_CREAT | O_EXCL, 0600);
        if (ch_trace < 0) { perror("USB trace"); exit(1); }
    }
}

static void ch_error(void)
{
    ch.active = 0;
    ch.status = 0x1f;
}

static void ch_command(unsigned cmd)
{
    unsigned previous = ch.command, count = ch.pos;
    ch.command = cmd;
    ch.pos = 0;
    ch.length = 0;
    switch (cmd) {
    case 0x01: ch.reply[0] = 0x82; ch.length = 1; break;
    case 0x05: ch.active = 0; ch.status = 0; break;
    case 0x06: case 0x15: break;
    case 0x22: ch.reply[0] = ch.status; ch.length = 1; break;
    case 0x51: ch.active = 0; ch.status = 0x14; break;
    case 0x53:
        ch.active = 0;
        ch.status = 0x14;
        for (int i=0; i<4; i++) {
            ch.sector[i] = ch.blocks >> (24-8*i);
            ch.sector[i+4] = 512U >> (24-8*i);
        }
        break;
    case 0x28:
        if (ch.active && ch.writing) { ch_error(); break; }
        ch.reply[0] = ch.active ? 64 : 8;
        ch.length = ch.reply[0]+1;
        memcpy(ch.reply+1, ch.sector+(ch.active ? 64*ch.packet : 0), ch.reply[0]);
        break;
    case 0x54: case 0x56:
        ch.active = 0;
        ch.lba = ch.packet = 0;
        ch.writing = cmd == 0x56;
        break;
    case 0x2b:
        if (!ch.active || !ch.writing) ch_error();
        break;
    case 0x55: case 0x57:
        if (!ch.active || count != 65 ||
            (ch.writing ? cmd != 0x57 || previous != 0x2b :
                          cmd != 0x55 || previous != 0x28)) {
            ch_error();
            break;
        }
        if (++ch.packet == 8) {
            ch.active = 0;
            if (ch.writing && pwrite(ch.fd, ch.sector, 512, (off_t)ch.lba*512) != 512)
                ch_error();
            else ch.status = 0x14;
        }
        break;
    default: ch_error();
    }
}

static void ch_data(uint8_t v)
{
    unsigned n = ch.pos++;
    switch (ch.command) {
    case 0x06: case 0x15:
        ch.reply[0] = ch.command == 6 ? (uint8_t)~v : 0x51;
        ch.length = 1;
        ch.pos = 0;
        break;
    case 0x54: case 0x56:
        if (n < 4) ch.lba |= (uint32_t)v << (8*n);
        else if (n != 4 || v != 1 || ch.lba >= ch.blocks ||
                 (!ch.writing && pread(ch.fd,ch.sector,512,(off_t)ch.lba*512) != 512))
            ch_error();
        else {
            if (ch_trace >= 0)
                dprintf(ch_trace, "%c %u\n", ch.writing ? 'W' : 'R', ch.lba);
            ch.active = 1;
            ch.status = ch.writing ? 0x1e : 0x1d;
        }
        break;
    case 0x2b:
        if (!ch.active || !ch.writing || n > 64 || (!n && v != 64)) ch_error();
        else if (n) ch.sector[64*ch.packet+n-1] = v;
        break;
    default: ch_error();
    }
}
