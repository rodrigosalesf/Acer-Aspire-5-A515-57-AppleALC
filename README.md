# Acer Aspire 5 A515-57 — AppleALC

![Acer Aspire 5 A515-57 — Realtek ALC256, Layout 58 and RC4](banner.png)

[🇧🇷 Português](README.pt-BR.md) · [Test results](TESTS.md) · [License](LICENSE.txt)

![Acer](https://img.shields.io/badge/Acer-A515--57-83b81a)
![Codec](https://img.shields.io/badge/Realtek-ALC256-blue)
![Layout](https://img.shields.io/badge/layout--id-58-blue)
![RC4](https://img.shields.io/badge/RC4-tested-green)
![License](https://img.shields.io/badge/license-BSD--3--Clause-lightgrey)

An unofficial, hardware-specific AppleALC patch set for the Hackintosh community. Developed to improve analog audio, the combined headset jack and idle energy efficiency on the Acer Aspire 5 A515-57.

## Hardware tested

| Hardware | Tested configuration |
| --- | --- |
| Laptop | Acer Aspire 5 A515-57 |
| CPU | Intel Core i5-12450H (Alder Lake) |
| Codec | Realtek ALC256 (10EC:0256, rev. 0x100002) |
| Controller / subsystem | 8086:51C8 / 1025:1616 |
| macOS | Tahoe 26.7.3 (25G342), Intel |
| Bootloader | OpenCore |
| Custom layout | 58 (Data: 3A000000) |

## Features and status

- Internal speakers and volume control.
- Combo Jack (3.5 mm headset connector): operation reported by the maintainer on RC3 and RC4.
- Internal digital microphone with the separate [TGLDmic-Enhanced](https://github.com/rodrigosalesf/TGLDmic-Enhanced) driver.
- Custom layout 58 based on upstream ALC256 layout 56: separate digital input route, remove inherited analog input DSP, add IdleTimeout=5000 in RC4.

RC4 was tested on one laptop and installed on internal EFI. Other configurations, macOS releases, HDMI audio, sleep/wake and every headset are not qualified.

## Companion project — TGLDmic-Enhanced

[![TGLDmic-Enhanced](https://img.shields.io/badge/TGLDmic--Enhanced-v1.0.0-238636)](https://github.com/rodrigosalesf/TGLDmic-Enhanced/releases/tag/v1.0.0)

For this Acer's built-in digital microphone, we also developed **[TGLDmic-Enhanced](https://github.com/rodrigosalesf/TGLDmic-Enhanced)**, a separate kernel extension and CoreAudio HAL plug-in for Intel Smart Sound Technology (SST), using Sound Open Firmware (SOF).

| Project | Responsibility |
| --- | --- |
| AppleALC Layout 58 (this repository) | Speakers, headphone output and analog Combo Jack route |
| TGLDmic-Enhanced | Internal digital microphone capture via Intel SST |

The companion project provides 48 kHz stereo capture, manual Siri and Dictation on the reference configuration. Hands-free "Hey Siri" is not qualified. Its v1.0.0 documentation records original validation with layout 56; coexistence with layout 58 was observed later on this laptop. It is not required for analog output alone.

**[Download TGLDmic-Enhanced v1.0.0](https://github.com/rodrigosalesf/TGLDmic-Enhanced/releases/tag/v1.0.0)** · [Installation guide](https://github.com/rodrigosalesf/TGLDmic-Enhanced/blob/main/docs/INSTALL-ACER.md) · [Project documentation](https://github.com/rodrigosalesf/TGLDmic-Enhanced)

## Download and install

**[Download tested RC4 build](https://github.com/rodrigosalesf/Acer-Aspire-5-A515-57-AppleALC/actions/runs/48584149046/artifacts/16423673444)** (temporary GitHub Actions artifact; login may be required). Extract outer archive, verify inner ZIP with SHA256.txt and extract AppleALC.kext.

1. Back up your EFI and keep a recovery USB.
2. Replace AppleALC.kext in EFI/OC/Kexts. Keep one enabled Kernel/Add entry and a compatible Lilu loaded before it.
3. Set DeviceProperties/Add/PciRoot(0x0)/Pci(0x1f,0x3)/layout-id (Data) to 3A000000. Remove conflicting alcid=; if using alc-layout-id, ensure it agrees. Verify the controller path on your hardware.
4. Test external EFI before migrating to internal EFI. Check speakers, headset, microphone and volume.
5. Verify with `kmutil showloaded | grep -i AppleALC` and `ioreg -lw0 | grep '"alc-layout-id"'`. Expected value: 3a000000. Bundle version remains 1.9.9, not an RC identifier.

Tahoe requires appropriate AppleHDA support: upstream notes AppleHDA was removed in DP2. This repository does not distribute Apple proprietary kexts, a complete EFI or TGLDmic binaries. Read the [official wiki](https://github.com/acidanthera/AppleALC/wiki). This patch alone does not restore AppleHDA.

## Energy results

| Battery discharge / Descarga (180 s) | RC3 | RC4 |
| --- | ---: | ---: |
| Mean / Média | 14.705 W | 14.339 W |
| Median / Mediana | 14.092 W | 13.915 W |
| Minimum / Mínimo | 13.771 W | 13.795 W |
| Maximum / Máximo | 18.707 W | 16.062 W |

Observed mean reduction: 2.49%. One comparison, differing battery voltage and four distinct readings per run. This does not prove causal or repeatable savings. The 12–13 W target was not reached. See [TESTS.md](TESTS.md) for package power measurements, CI and limitations.

## Build

This is a patch set, not an independent driver. The [RC4 workflow](.github/workflows/build-rc4.yml) fetches pinned upstream AppleALC, Lilu and MacKernelSDK revisions, applies RC2 → RC3 → RC4, validates resource changes and compiles x86_64 with Xcode on macOS. RC4 adds only an existing layout property, IdleTimeout=5000; runtime effect is not independently verified.

## Credits

[Acidanthera / AppleALC](https://github.com/acidanthera/AppleALC), vit9696 (original developer), toleda, Mirone and the layout authors, Andrey1970AppleLife and vandroiy2013 (codec database), and [all upstream contributors](https://github.com/acidanthera/AppleALC#credits). Dependencies: [Lilu](https://github.com/acidanthera/Lilu), [MacKernelSDK](https://github.com/acidanthera/MacKernelSDK), [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg).

Acer-specific adaptation and testing: [rodrigosalesf](https://github.com/rodrigosalesf). Original BSD-3-Clause license preserved in [LICENSE.txt](LICENSE.txt). Unofficial project; no endorsement by Acer, Apple or Acidanthera. Community reports and contributions welcome; redact serial numbers, UUIDs, MAC addresses and credentials. No further RC cycle planned.
