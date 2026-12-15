"""Compile the patched callback against a stand-in for IOKit. No codec access."""
from pathlib import Path
import subprocess
import sys
import tempfile

source=Path(sys.argv[1]).read_text()
body=source[source.index('IOReturn AlcEnabler::performPowerChange'):source.index('void AlcEnabler::patchPinConfig')]
prefix=r'''
#include "policy.hpp"
#include <cassert>
#include <cstdint>
#include <cstring>
#define SYSLOG(...)
#define SYSLOG_COND(...)
#define DBGLOG(...)
#define FunctionCast(f,ptr) (ptr)
#define OSDynamicCast(type,value) (value)
using IOReturn=int;
enum {kIOReturnSuccess=0,ALCAudioDeviceSleep=0,ALCAudioDeviceIdle=1,ALCAudioDeviceActive=2};
struct OSBoolean { bool value; bool getValue(){return value;} };
OSBoolean yes{true}, no{false};
auto kOSBooleanTrue=&yes;
auto kOSBooleanFalse=&no;
int gIOServicePlane;
struct IOService {
    OSBoolean *sleep=&no;
    IOService *getParentEntry(int){return this;}
    OSBoolean *getProperty(const char *key){return strcmp(key,"alc-pinconfig-status")==0 ? &yes : sleep;}
    void setProperty(const char *,OSBoolean *v){sleep=v;}
};
unsigned acerPowerMode=3;
int calls,rc,fail;
namespace AcerRC7 {
enum Event { IdleDeferred, Replay, ReplayError, TransitionError, EventCount };
int counters[EventCount];
bool match=true;
bool eligible(IOService*){return match;}
void record(Event e){++counters[e];}
}
struct AlcEnabler {
    int (*orgPerformPowerChange)(IOService*,unsigned,unsigned,unsigned*)=
        [](IOService*,unsigned,unsigned,unsigned*){return rc;};
    int (*orgInitializePinConfig)(IOService*,IOService*)=
        [](IOService*,IOService*){++calls;return fail;};
    int performPowerChange(IOService*,unsigned,unsigned,unsigned*);
} instance,*callbackAlc=&instance;
'''
main=r'''
int main(){
    IOService dev;
    unsigned delay=0;
    auto step=[&](unsigned a,unsigned b) {
        assert(instance.performPowerChange(&dev,a,b,&delay)==rc);
    };
    step(2,0); step(0,1);
    assert(calls==0 && dev.sleep==&yes);
    step(1,2); step(2,2); step(2,1);
    assert(calls==1 && dev.sleep==&no);
    step(1,0); step(0,2); assert(calls==2);
    step(2,0); delay=100; step(0,1); assert(calls==3);
    delay=0; step(1,0); rc=-1; step(0,1); assert(calls==4);
    rc=0; step(1,0); fail=1; step(0,2);
    assert(calls==5 && AcerRC7::counters[AcerRC7::ReplayError]==1);
    fail=0; step(2,0); step(0,1); step(1,0); step(0,1);
    assert(calls==5); step(1,2); assert(calls==6);
    AcerRC7::match=false; step(2,0); step(0,1); assert(calls==7);
    AcerRC7::match=true; acerPowerMode=0; step(1,0); step(0,1); assert(calls==8);
    acerPowerMode=2; step(1,0); step(0,1); assert(calls==9);
}
'''
with tempfile.TemporaryDirectory() as d:
    cpp=Path(d)/'callback.cpp'
    cpp.write_text(prefix+body+main)
    exe=Path(d)/'check'
    subprocess.run(['clang++','-std=c++14','-I',str(Path(__file__).resolve().parents[1]/'rc7'),str(cpp),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True,timeout=10)
