// Host-only ownership and publication tests of the production override.
#include <cassert>
#include <cstdint>
#include <cstring>
#include <map>
#include <string>
#include <vector>
static int live, call, fail;
static bool fault() { return ++call==fail; }
struct OSObject {
    int refs=1;
    OSObject(){ ++live; }
    virtual ~OSObject(){ --live; }
    void retain(){ ++refs; }
    void release(){ assert(refs>0); if(!--refs) delete this; }
};
OSObject yes;
auto kOSBooleanTrue=&yes;
#define OSDynamicCast(T,x) dynamic_cast<T*>(x)
struct OSNumber: OSObject {
    unsigned v;
    explicit OSNumber(unsigned n):v(n){}
    unsigned unsigned64BitValue(){return v;}
    static OSNumber *withNumber(unsigned n,unsigned){return fault()?nullptr:new OSNumber(n);}
};
struct OSData: OSObject {
    std::vector<uint8_t> data;
    OSData(const uint8_t *p,unsigned n):data(p,p+n){}
    static OSData *withBytes(const uint8_t *p,unsigned n){return fault()?nullptr:new OSData(p,n);}
    unsigned getLength(){return data.size();}
    const void *getBytesNoCopy(){return data.data();}
    bool appendBytes(const void *p,unsigned n){
        if(fault())return false;
        auto b=static_cast<const uint8_t*>(p);
        data.insert(data.end(),b,b+n);
        return true;
    }
};
struct OSDictionary: OSObject {
    std::map<std::string,OSObject*> m;
    ~OSDictionary(){for(auto &p:m)p.second->release();}
    OSObject *getObject(const char *k){return m.count(k)?m.at(k):nullptr;}
    void removeObject(const char *k){if(auto p=getObject(k)){m.erase(k);p->release();}}
    void put(const char *k,OSObject *v){v->retain();removeObject(k);m[k]=v;}
    bool setObject(const char *k,OSObject *v){if(fault())return false;put(k,v);return true;}
    static OSDictionary *withDictionary(OSDictionary *src){
        if(fault())return nullptr;
        auto d=new OSDictionary;
        for(auto &p:src->m)d->put(p.first.c_str(),p.second);
        return d;
    }
};
struct OSArray: OSObject {
    OSDictionary *item=nullptr;
    ~OSArray(){if(item)item->release();}
    static OSArray *withCapacity(unsigned){return fault()?nullptr:new OSArray;}
    bool setObject(OSDictionary *d){if(fault())return false;item=d;d->retain();return true;}
};
int gIOServicePlane;
struct IORegistryEntry: OSDictionary {
    IORegistryEntry *parent=nullptr;
    IORegistryEntry *getParentEntry(int){return parent;}
    OSObject *copyProperty(const char *k){auto p=getObject(k);if(p)p->retain();return p;}
    void removeProperty(const char *k){removeObject(k);}
    bool setProperty(const char *k,OSObject *o){return setObject(k,o);}
    bool setProperty(const char *k,const char *){put(k,&yes);return true;}
    void num(const char *k,unsigned n){auto p=new OSNumber(n);put(k,p);p->release();}
};
using IOService=IORegistryEntry;
namespace AcerRC7 {
unsigned number(IOService *e,const char *k){auto n=dynamic_cast<OSNumber*>(e->getObject(k));return n?n->v:0;}
unsigned word(IOService *e,const char *k){return number(e,k);}
}
#include "../rc8/override.hpp"
static int scenario(int failure,bool existing,bool alias) {
    uint8_t pins[168], e[]={1,0x47,12,2}, d[]={3,0,0,0};
    for(unsigned i=0;i<168;i++)pins[i]=i;
    OSData raw(pins,168),wake(e,4),low(d,4);
    OSNumber group(1);
    OSDictionary cfg;
    cfg.put("ConfigData",&raw);cfg.put("WakeConfigData",&wake);
    cfg.put("AFGLowPowerState",&low);cfg.put("FuncGroup",&group);cfg.put("WakeVerbReinit",&yes);
    IOService pci,ctl,dev,drv,fn,codec;
    codec.parent=&fn;fn.parent=&drv;drv.parent=&dev;dev.parent=&ctl;ctl.parent=&pci;
    auto provider=alias?&codec:&pci;
    pci.num("alc-layout-id",58);pci.num("vendor-id",0x8086);pci.num("device-id",0x51c8);
    pci.num("subsystem-vendor-id",0x1025);pci.num("subsystem-id",0x1616);
    fn.num("IOHDACodecFunctionSubsystemID",0x10251616);fn.num("IOHDACodecFunctionGroupType",1);
    dev.num("IOHDACodecVendorID",0x10ec0256);dev.num("IOHDACodecRevisionID",0x100002);
    const char *key="HDAConfigDefault";
    if(existing){provider->put(key,&cfg);codec.put(key,&cfg);}
    call=0;fail=failure;
    bool ok=AcerRC8::publish(&codec,provider,&cfg,7);
    assert(ok==(failure==0));
    assert(dev.refs==1 && codec.refs==1 && cfg.getObject("ConfigData")==&raw && low.data[0]==3);
    if(!ok){
        assert(codec.getObject(key)==(existing?&cfg:nullptr));
        assert(provider->getObject(key)==(existing?&cfg:nullptr));
        assert(!codec.getObject("AcerRC8Policy") && !codec.getObject("alc-pinconfig-status"));
    }else{
        assert(codec.getObject("AcerRC8Policy") && codec.getObject("alc-pinconfig-status"));
        auto resume=dynamic_cast<OSArray*>(codec.getObject(key))->item;
        assert(!resume->getObject("WakeConfigData"));
        auto boot=dynamic_cast<OSData*>(resume->getObject("BootConfigData"));
        auto replay=dynamic_cast<OSData*>(resume->getObject("ConfigData"));
        assert(boot->getLength()==196 && replay->getLength()==32);
        assert(!memcmp(boot->data.data(),AcerRC8::power,28));
        assert(!memcmp(replay->data.data(),AcerRC8::power,28));
        assert(!memcmp(boot->data.data()+28,pins,168) && !memcmp(replay->data.data()+28,e,4));
        assert(dynamic_cast<OSData*>(resume->getObject("AFGLowPowerState"))->data==std::vector<uint8_t>(4));
        if(!alias){
            auto initial=dynamic_cast<OSArray*>(provider->getObject(key))->item;
            assert(initial->getObject("ConfigData")==boot && initial->getObject("WakeConfigData")==replay);
        }
    }
    return call;
}
int main(){
    for(bool existing:{false,true})for(bool alias:{false,true}){
        int n=scenario(0,existing,alias);
        assert(live==1 && yes.refs==1);
        for(int i=1;i<=n;i++){
            scenario(i,existing,alias);
            assert(live==1 && yes.refs==1);
        }
    }
}
