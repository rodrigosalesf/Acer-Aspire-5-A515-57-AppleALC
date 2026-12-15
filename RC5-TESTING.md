# RC5 — Output-only candidate

Experimental; RC4 is the rollback baseline. Layout ID remains 58 (3A000000).
The transform removes LineIn, its capture path (9/34/25) and microphone peripheral DSP, preserving both playback paths, RC4 IdleTimeout and all pin/wake verbs. Analog headset microphone is intentionally unavailable in this candidate. TGLDmic-Enhanced is unchanged. No claims of runtime compatibility or energy savings until hardware testing.

## Localization / Localização

SimpleHDA upstream already supports `en` and `pt_BR`. Its documented priority is valid `shda-lang` > NVRAM language > build default. For a deterministic English profile, use one `shda-lang=en` boot argument; for Brazilian Portuguese, replace it with `shda-lang=pt_BR`. Do not append both. Do not change other EFI settings for the topology test.

Upstream source at 0748ca787d049bc75ef1e4ea46701ddc92f552b4 has an explicit Xcode build setting `SIMPLEHDA_LOCALE=en` for an English fallback, while retaining automatic NVRAM detection and all existing locales. The project has proprietary Apple payloads and a copyright notice; this repository does not redistribute a modified SimpleHDA binary. The override uses supported upstream behavior and requires no new Portuguese translation. Check installed version and compatibility first: newer SimpleHDA has its own integrated AppleALC configuration; do not silently replace the tested audio stack.

References:
- https://github.com/laobamac/SimpleHDA/blob/main/README.en.md
- https://github.com/laobamac/SimpleHDA/blob/0748ca787d049bc75ef1e4ea46701ddc92f552b4/Tools/prepare_payload.py
- https://github.com/laobamac/SimpleHDA/blob/0748ca787d049bc75ef1e4ea46701ddc92f552b4/Sources/SHDALocalization.cpp

## Hardware acceptance (USB EFI first)

1. Verify SHA256.txt, back up EFI, keep RC4 and current SimpleHDA/TGLDmic available. Replace only AppleALC on the test USB.
2. Check `kmutil showloaded` and `system_profiler SPAudioDataType`. Confirm layout 58 and that the separate digital mic is the only internal input.
3. Test stereo speakers, volume/mute, headphone playback, insertion/removal, switching back to speakers, record with TGLDmic, Dictation, manual Siri.
4. Test sleep/wake, playback and microphone again after resume. Compare equal-duration idle battery-only measurements with RC4. Stop and revert if any regression.
5. Only after topology passes, test English then PT-BR independently using the supported boot argument. Inspect `ioreg -lw0 | grep -E 'SimpleHDALocale|SimpleHDALocaleSource'` if the installed SimpleHDA supports these properties. Do not assume TGLDmic names follow SimpleHDA; the HAL plugin owns its own labels.
6. Keep main/RC4 unchanged until successful hardware qualification.

No hardware testing was executed by the build workflow. The resulting AppleALC artifact is not a SimpleHDA or TGLDmic update.
