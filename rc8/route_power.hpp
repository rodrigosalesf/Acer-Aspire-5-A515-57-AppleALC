#pragma once
namespace AcerRC8 {
struct Identity {
    unsigned codec, rev, subsystem, layout, vendor, device, subvendor, subdevice, group;
};
constexpr bool matches(const Identity &i) {
    return i.codec == 0x10ec0256 && i.rev == 0x100002 && i.subsystem == 0x10251616 &&
        i.layout == 58 && i.vendor == 0x8086 && i.device == 0x51c8 &&
        i.subvendor == 0x1025 && i.subdevice == 0x1616 && i.group == 1;
}
// HDA SET_POWER_STATE (0x705), D0. AFG first, then converters, then pins.
// Mixer 0x22 has no independent power control. Command bytes are in pinconfig order.
constexpr uint8_t power[] = {
    0x00,0x17,0x05,0, 0x00,0x27,0x05,0, 0x00,0x37,0x05,0, 0x00,0x97,0x05,0,
    0x01,0x47,0x05,0, 0x01,0x97,0x05,0, 0x02,0x17,0x05,0
};
inline bool valid(const void *afg, unsigned n, const void *wake, unsigned m) {
    const uint8_t d3[] = {3,0,0,0}, eapd[] = {1,0x47,0x0c,2};
    return afg && wake && n==sizeof(d3) && m==sizeof(eapd) &&
        !memcmp(afg,d3,sizeof(d3)) && !memcmp(wake,eapd,sizeof(eapd));
}
}
