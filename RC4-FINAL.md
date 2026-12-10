# RC4 — final candidate (layout-only idle timeout)

RC4 ends this development cycle. RC4 adds only PathMapRef[0].IdleTimeout=5000 to RC3, following ALC256 layouts 48 and 100 at the pinned upstream revision. RC3 remains the fallback with reported Combo Jack support. Actual timeout units, runtime behavior and energy savings on Tahoe remain unverified. No EAPD or D0/D3 overrides, no changes to TGLDmic, WhateverXe, ACPI or EFI are introduced.

## Observed package power

| Run | Samples | Mean W | Median W | Package C2 |
|---|---:|---:|---:|---:|
| Layout 56 | 60 | 13.1275 | 13.36 | 0% |
| RC2 idle on battery | 60 | 5.9005 | 5.73 | 85.9488% |
| RC3 initial | 60 | 5.8512 | 5.57 | 64.2030% |
| RC3 extended | 180 | 5.9855 | 5.46 | 78.0417% |

These are model-derived CPU+GT+SA power, not whole-system battery discharge. Unequal workloads and durations prevent causal attribution.

## Final gate

Use scripts/battery.py RC4 and RC3 with the same 180-second duration, battery-only power, equal brightness, same background applications, and equal post-boot settling time. The sampler reads battery-reported voltage and instantaneous discharge current every five seconds. It aborts on invalid data or external power. Confirm audio output, volume, internal mic, analog input if used, and absence of interruptions. Prefer RC3 if RC4 does not provide a clear repeatable advantage or has audio regressions. Preserve the Combo Jack. Treat differences near measurement noise as inconclusive; do not claim battery-life gain without supporting measurements.

RC3 battery baseline: 14.705 W mean, 14.092 W median, 13.771 W minimum, 18.707 W maximum over 180 seconds (36 polls, only four distinct readings). The telemetry refresh is slow; this is not 36 independent measurements. No further revision is planned. RC4 is a newly compiled candidate, with one resource-level change and no new kernel hooks.
