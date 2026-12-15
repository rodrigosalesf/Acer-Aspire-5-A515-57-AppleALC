#pragma once
namespace AcerRC7 {
constexpr bool target(unsigned codec, unsigned subsystem, unsigned layout, unsigned pci, unsigned board) {
    return codec == 0x10ec0256 && subsystem == 0x10251616 && layout == 58 &&
           pci == 0x51c88086 && board == 0x16161025;
}
// IOAudioDevicePowerState: Sleep=0, Idle=1, Active=2.
// Only called for a pending wake override. IOAudioFamily owns engine arbitration.
constexpr bool defer(unsigned mode, unsigned from, unsigned to, bool success, bool synchronous) {
    return (mode == 1 || mode == 3) && from == 0 && to == 1 && success && synchronous;
}
}
