/* Native HI-TECH C integration test. R and workspace reserved by this COM. */
#include "mms.h"
#include <stdio.h>
#define R ((mms_byte *)0xa000)
#define W ((mms_byte *)0xb000)
#define T ((mms_byte *)0xa100)
#define REQUIRE(x) if (!(x)) return __LINE__
unsigned mms_visit(mms_byte *,mms_byte *);
static unsigned long id;
static mms_byte sample[4];

static void object(unsigned length, unsigned op) {
    mms_begin(R,length,op);
    mms_put32(R+2,id);
}
static unsigned run(void) {
    unsigned i, count=0;
    unsigned long freebytes;
    unsigned long grow;
    REQUIRE(mms_discover()==0);
    mms_begin(R,MMS_INFO_LEN,MMS_INFO);
    REQUIRE(mms_call(R)==0);
    REQUIRE(mms_get16(R+MMS_INFO_VERSION)==MMS_VERSION);
    freebytes=mms_get32(R+MMS_INFO_FREE);
    grow=((unsigned long)R[MMS_INFO_UNIT] << 9) + 9;
    mms_begin(R,MMS_MAXALLOC_LEN,MMS_MAXALLOC);
    REQUIRE(mms_call(R)==0);
    REQUIRE(mms_get32(R+MMS_MAXALLOC_MAXIMUM)==freebytes-256);
    mms_begin(R,MMS_ALLOC_LEN,MMS_ALLOC);
    mms_put32(R+MMS_ALLOC_SIZE,4096L);
    REQUIRE(mms_call(R)==0);
    id=mms_get32(R+MMS_ALLOC_HANDLE);
    REQUIRE(id!=0);
    object(MMS_RESIZE_LEN,MMS_RESIZE);
    mms_put32(R+MMS_RESIZE_SIZE,grow);
    REQUIRE(mms_call(R)==0);
    object(MMS_QUERY_LEN,MMS_QUERY);
    REQUIRE(mms_call(R)==0);
    REQUIRE(mms_get32(R+MMS_QUERY_LOGICAL)==grow);
    object(MMS_FILL_LEN,MMS_FILL);
    mms_put32(R+MMS_FILL_COUNT,grow);
    R[MMS_FILL_VALUE]=42;
    REQUIRE(mms_call(R)==0);
    sample[0]=11;
    object(MMS_WRITE_LEN,MMS_WRITE);
    mms_put16(R+MMS_WRITE_COUNT,1);
    mms_put16(R+MMS_WRITE_BUFFER,MMS_PTR(sample));
    REQUIRE(mms_call(R)==0);
    object(MMS_COPY_LEN,MMS_COPY);
    mms_put32(R+MMS_COPY_DESTINATION,id);
    mms_put32(R+MMS_COPY_DSTPOS,1);
    mms_put32(R+MMS_COPY_COUNT,3);
    REQUIRE(mms_call(R)==0);
    object(MMS_MAP_LEN,MMS_MAP);
    mms_put16(R+MMS_MAP_COUNT,1);
    REQUIRE(mms_visit(R,W)==0);
    object(MMS_READ_LEN,MMS_READ);
    mms_put16(R+MMS_READ_COUNT,4);
    mms_put16(R+MMS_READ_BUFFER,MMS_PTR(sample));
    REQUIRE(mms_call(R)==0);
    REQUIRE(sample[0]==12 && sample[1]==11 && sample[2]==42 && sample[3]==42);
    object(MMS_TRANSFER_LEN,MMS_TRANSFER);
    R[MMS_TRANSFER_RECIPIENT]=1;
    REQUIRE(mms_call(R)==MMS_DENIED);
    mms_begin(R,MMS_RESERVE_LEN,MMS_RESERVE);
    mms_put32(R+MMS_RESERVE_SIZE,129);
    REQUIRE(mms_call(R)==0);
    MMS_OWNERS(R);
    mms_put16(R+MMS_OWNERS_BUFFER,MMS_PTR(T));
    REQUIRE(mms_call(R)==0);
    for (i=MMS_ROW_LEN;i<MMS_TABLE_LEN;i+=MMS_ROW_LEN)
        count+=mms_get16(T+i)+mms_get16(T+i+MMS_ROW_HOLDS);
    REQUIRE(count==2);
    object(MMS_FREE_LEN,MMS_FREE);
    REQUIRE(mms_call(R)==0);
    REQUIRE(mms_call(R)==MMS_HANDLE);
    mms_begin(R,MMS_FREEALL_LEN,MMS_FREEALL);
    REQUIRE(mms_call(R)==0);
    mms_begin(R,MMS_INFO_LEN,MMS_INFO);
    REQUIRE(mms_call(R)==0);
    REQUIRE(mms_get32(R+MMS_INFO_FREE)==freebytes);
    return 0;
}
int main(void) {
    unsigned line=run();
    if (line) printf("SDK FAIL %u\n",line);
    else puts("C SDK PASS");
    return 0;
}
