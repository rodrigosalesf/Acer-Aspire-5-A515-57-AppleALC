# RC6 combo jack recovery

15 December 2026: maintainer reports loss of headphone output after RC5 and requires headset microphone detection. RC5 output-only is not recommended for this hardware. RC4 had a working combo jack according to maintainer reports; independent headset capture was not qualified.

RC6 restores exactly the RC4 layout/platform/pin configuration (no new energy optimization). It keeps the LineIn path 9/34/25, output paths 20/2 and 33/3, HeadsetMic_dBV, MuteGPIO, headphone and microphone peripheral declarations, IdleTimeout=5000 and the RC3 removal of inherited input DSP. No IntMic route is added. TGLDmic continues to provide the digital internal mic. The LineIn device may appear even unplugged; conditional publication and electrical power gating require hardware evidence and further work.

CI reproduces RC5 resource removal on a disposable fixture and requires the new combo jack contract to reject it. The production RC4 topology must pass. This does not reproduce the physical failure or prove that external microphone detection works.

Hardware acceptance: boot test USB, test speakers, TRS headphones, TRRS CTIA headset playback and capture, insert/remove and automatic switching, verify the TGLDmic separately, check sleep/wake and battery-only idle. Collect system_profiler SPAudioDataType with jack unplugged and plugged and an actual recording from each microphone. Keep known RC4 backup. Preserve SimpleHDA and boot arguments. Do not merge until hardware qualification.
