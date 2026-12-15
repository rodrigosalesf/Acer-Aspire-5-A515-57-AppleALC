#pragma once
#include "route_power.hpp"
namespace AcerRC8 {
// Only local creation/copy references are owned. IOKit owns entries and borrowed values.
template<class T> struct Local {
    T *p;
    explicit Local(T *value) : p(value) {}
    ~Local() { if (p) p->release(); }
    Local(const Local &) = delete;
    Local &operator=(const Local &) = delete;
};

static OSData *prepend(OSData *data) {
    OSData *result = OSData::withBytes(power, sizeof(power));
    if (result && !result->appendBytes(data->getBytesNoCopy(), data->getLength())) {
        result->release();
        return nullptr;
    }
    return result;
}

// Build the two complete overrides off-registry. Retain no codec or controller.
static bool publish(IOService *codec, IORegistryEntry *provider, OSDictionary *original,
                    unsigned appleLayout) {
    using AcerRC7::number;
    using AcerRC7::word;
    auto function = codec->getParentEntry(gIOServicePlane);
    auto driver = function ? function->getParentEntry(gIOServicePlane) : nullptr;
    auto device = driver ? driver->getParentEntry(gIOServicePlane) : nullptr;
    auto controller = device ? device->getParentEntry(gIOServicePlane) : nullptr;
    auto pci = controller ? controller->getParentEntry(gIOServicePlane) : nullptr;
    if (!pci || !matches({number(device,"IOHDACodecVendorID"),number(device,"IOHDACodecRevisionID"),
            number(function,"IOHDACodecFunctionSubsystemID"),word(pci,"alc-layout-id"),
            word(pci,"vendor-id"),word(pci,"device-id"),word(pci,"subsystem-vendor-id"),
            word(pci,"subsystem-id"),number(function,"IOHDACodecFunctionGroupType")}))
        return false;

    auto raw = OSDynamicCast(OSData, original->getObject("ConfigData"));
    auto wake = OSDynamicCast(OSData, original->getObject("WakeConfigData"));
    auto afg = OSDynamicCast(OSData, original->getObject("AFGLowPowerState"));
    auto group = OSDynamicCast(OSNumber, original->getObject("FuncGroup"));
    if (!raw || !wake || !afg || !group || group->unsigned64BitValue()!=1 ||
        original->getObject("WakeVerbReinit") != kOSBooleanTrue ||
        raw->getLength()!=168 || !raw->getBytesNoCopy() ||
        !valid(afg->getBytesNoCopy(),afg->getLength(),wake->getBytesNoCopy(),wake->getLength()))
        return false;

    const uint8_t zero[] = {0,0,0,0};
    Local<OSData> low(OSData::withBytes(zero,sizeof(zero)));
    Local<OSData> bootData(prepend(raw)), wakeData(prepend(wake));
    Local<OSNumber> layout(OSNumber::withNumber(appleLayout,32));
    Local<OSDictionary> boot(OSDictionary::withDictionary(original));
    if (!low.p || !bootData.p || !wakeData.p || !layout.p || !boot.p ||
        !boot.p->setObject("AFGLowPowerState",low.p) ||
        !boot.p->setObject("ConfigData",bootData.p) ||
        !boot.p->setObject("WakeConfigData",wakeData.p) ||
        !boot.p->setObject("LayoutID",layout.p)) return false;
    Local<OSDictionary> resume(OSDictionary::withDictionary(boot.p));
    if (!resume.p || !resume.p->setObject("BootConfigData",bootData.p) ||
        !resume.p->setObject("ConfigData",wakeData.p)) return false;
    resume.p->removeObject("WakeConfigData");
    Local<OSArray> initial(OSArray::withCapacity(1)), replay(OSArray::withCapacity(1));
    if (!initial.p || !replay.p || !initial.p->setObject(boot.p) ||
        !replay.p->setObject(resume.p)) return false;

    // Preserve the two original AppleALC publication sites and their ordering.
    const char *key = "HDAConfigDefault";
    Local<OSObject> previous(provider->copyProperty(key));
    Local<OSObject> priorCodec(codec->copyProperty(key));
    if (!provider->setProperty(key,initial.p)) return false;
    if (!codec->setProperty(key,replay.p) ||
        !codec->setProperty("alc-pinconfig-status",kOSBooleanTrue)) {
        if (priorCodec.p) codec->setProperty(key,priorCodec.p);
        else codec->removeProperty(key);
        if (previous.p) provider->setProperty(key,previous.p);
        else provider->removeProperty(key);
        return false;
    }
    codec->setProperty("AcerRC8Policy","afg-d0-route-restore");
    return true;
}
}
