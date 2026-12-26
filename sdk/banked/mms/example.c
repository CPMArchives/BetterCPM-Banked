#include "mms.h"
#include <stdio.h>
#define R ((mms_byte *)0xa000)
int main(void) {
    unsigned long freebytes;
    if (mms_discover()) { puts("No MMS"); return 0; }
    mms_begin(R,MMS_INFO_LEN,MMS_INFO);
    if (mms_call(R)) { puts("INFO failed"); return 1; }
    freebytes=mms_get32(R+MMS_INFO_FREE);
    printf("C free %lu\n",freebytes);
    return 0;
}
