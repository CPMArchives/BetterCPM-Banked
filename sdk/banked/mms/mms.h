#ifndef BETTERCPM_MMS_H
#define BETTERCPM_MMS_H
#include <limits.h>
#include "mmsdef.h"
extern char mms_octet_check[CHAR_BIT];
extern char mms_octet_check[8];
typedef unsigned char mms_byte;
typedef mms_byte mms_handle[4];
extern char mms_long_check[sizeof(unsigned long)];
#ifdef HI_TECH_C
extern char mms_long_check[4];
#endif
/* The core accepts byte blocks. No alignment, bit fields or struct ABI. */
static void mms_put16(mms_byte *p, unsigned v) {
    p[0]=(mms_byte)v; p[1]=(mms_byte)(v >> 8);
}
static unsigned mms_get16(mms_byte *p) {
    return p[0] | ((unsigned)p[1] << 8);
}
static void mms_put32(mms_byte *p, unsigned long v) {
    mms_put16(p,(unsigned)v); mms_put16(p+2,(unsigned)(v >> 16));
}
static unsigned long mms_get32(mms_byte *p) {
    return mms_get16(p) | ((unsigned long)mms_get16(p+2) << 16);
}
/* Supply an array with at least the named size. UNMAP has no block. */
static void mms_begin(mms_byte *p, unsigned len, unsigned op) {
    unsigned i;
    for (i=0; i<len; ++i) p[i]=0;
    p[0]=(mms_byte)len; p[1]=(mms_byte)op;
}

#define MMS_OWNERS(p) mms_begin((p),MMS_OWNERS_LEN,MMS_INFO)
#ifndef MMS_PACK_ONLY
extern char mms_tpa_pointer_check[sizeof(void *)];
extern char mms_tpa_pointer_check[2];
extern char mms_uint_check[sizeof(unsigned)];
extern char mms_uint_check[2];
#define MMS_PTR(p) ((unsigned)(p))
/* HI-TECH C 3.09 stack convention. Calls return status in HL. */
unsigned mms_discover(void);
unsigned mms_call(mms_byte *request);
unsigned mms_release(void);
#endif
#endif
