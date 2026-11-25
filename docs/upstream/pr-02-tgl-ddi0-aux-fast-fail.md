# Upstream PR/Issue draft — b00t0x/WhateverXe

> Ready to paste. Suggested title below; body follows verbatim.

**Suggested title:**
`TGL: skip AUX polling on absent DDI0 (12-line fast-fail in wrapTGLRunAUX — 630 timeouts / ~20 s boot delay gone)`

---

## Summary

Headless / motherboard-mod Tiger Lake machines (no internal eDP panel, DDI0 physically
absent) still pay the full internal-display AUX probe on every boot: the framebuffer
polls the nonexistent DDI0 until each request times out — **630 AUX timeout rounds per
boot** (`kIOReturn` `0xe00002d6`), burning **15–20 s** before the boot even gets going.

Fix: **12 lines prepended to `XE::wrapTGLRunAUX`** that return `kIOReturnNoDevice`
early, before packet access, observers and native hardware polling, only when *all* of
the following hold:

- explicit opt-in boot-arg (`-sv1-no-edp`),
- active TGL generation,
- Display13 framebuffer not requested,
- physical `PortConfig[0] == 0` (DDI0 port genuinely absent).

Every other DDI — including the DDI3 Type-C path — takes the original code path with
identical arguments, return values and observers. Native upper-layer AUX power
ownership is retained.

## Measured result (Panasonic CF-SV1 board-mod, i5-1135G7, no internal panel)

- Root IORegistry counter `SV1DDI0FastFailCount` (published atomically per interception)
  reads **630** after one boot — exactly the number of timeout rounds eliminated.
- Boot time **38 s → 16 s** (same machine, same disk, before/after; verbose vs. Apple
  logo held constant across each pair of runs).
- DDI3 Type-C display output, hot-plug and link training unchanged.

## Diagnostics hook

`ioreg -lw0 -d 1 | grep SV1DDI0FastFailCount` — property first appears on the first
intercepted DDI0 call; absent when no interception happened. Increment is atomic
(concurrent registry publications may be out of order).

## Validation performed

- Release x86_64 build; manifest source/binary hashes match.
- 17 targeted regression jobs pass; 4,514 production wrapper CPU cases pass.
- 5 semantic mutants (wrong DDI, lost gate, lost native path, missing counter, wrong
  failure code) all detected under ASan/UBSan.
- Existing S3 HPD experiment regression: 15 gates, 18 helper scenarios, 3 mutants — pass.
- Pre-change red failure retained; no production/test source changed to make tests pass.
- Hardware timing (38 s → 16 s, counter = 630) measured on the CF-SV1 itself.

## Notes

- Gated behind an opt-in boot-arg so machines with real internal panels are unaffected
  unless they explicitly ask for it; happy to flip the default or rename the flag to
  house style.
- The 12 lines are prepended to the existing wrapper; original `kern_xe.cpp` bytes
  (including the DKL HBR fixes and prior SV1 options) are preserved byte-for-byte.
- Relevant beyond this one machine: any TGL laptop board-mod / dead-eDP-panel machine
  hits the same 630-timeout stall.
