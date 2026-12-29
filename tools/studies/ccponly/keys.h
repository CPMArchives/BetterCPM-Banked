/* Host only. Measure from accepted nonzero key through the next input poll.
 * Excludes idle keyboard polls. A command includes the next prompt redraw. */
#include <stdio.h>
#include <stdlib.h>
static void bc_before(void) {
    static FILE *out;
    static unsigned key, previous, transitions, edit, mon;
    static unsigned long long start;
    if (key) {
        transitions += previous != selbnk;
        previous = selbnk;
        if (selbnk == 2 && PC == 0x3600) ++edit;
        if (selbnk == 2 && PC == 0x4600) ++mon;
        if (selbnk == 0 && PC == 0x20ce) {
            if (T <= start) exit(90);
            if (fprintf(out, "%u %llu %u %u %u\n",key,(unsigned long long)T-start,
                        transitions,edit,mon)<0 || fflush(out)) exit(91);
            key=0;
        }
    }
    if (selbnk==0 && PC==0x20d8 && A) {
        if (!out) out=fopen("keys.trace","w");
        if (!out || key) exit(92);
        start=T; key=A; previous=transitions=edit=mon=0;
    }
}
static void bc_after(void) {}
