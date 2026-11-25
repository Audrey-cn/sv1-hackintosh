# Upstream PR/Issue draft — b00t0x/WhateverXe

> Ready to paste. Suggested title below; body follows verbatim.

**Suggested title:**
`TGL: fix ~50% reboot link loss on 2-lane HBR Type-C (DKL PLL 4-register GOP match, 0x39/0x3A/0x3C/0x3E)`

---

## Summary

On Tiger Lake, when a Type-C DP-alt link trains at HBR on 2 lanes (154 MHz link clock,
~85.6% bandwidth utilization — the typical 1920x1200@60 portable-monitor case), roughly
**50% of warm/cold reboots end in link loss and a black screen**, with the sink reporting
`DPCD 0x210 = 0xfffff489` (32,767 symbol errors) and `Link loss occurred` on the DDI.

Root cause: `AppleIntelTGLGraphicsFramebuffer` overwrites the EFI GOP's TGL DKL PLL
parameters at modeset with Ice Lake generation loop-filter / feed-forward values
(e.g. `feedfwdgain = 0x52` where the GOP programs `0x23`). The GOP-matched combination
trains reliably on every boot; the overwritten combination does not — it is marginal at
HBR and fails stochastically after reboot.

Fix: preserve the GOP-matched 4-register DKL PLL combination for HBR only
(`rate == 10`), inside the existing `tglDekelAccess` path. ~8 lines; every other link
rate and register keeps the native behavior.

## Registers (per DKL PHY group)

| Register | Value | Note |
|---|---|---|
| `0x39` | `0x70272269` | GOP-matched loop filter |
| `0x3A` | `0x0cdcc422` | GOP-matched |
| `0x3C` | `0x401320ff` | GOP-matched |
| `0x3E` | `0x00000f23` | GOP-matched feed-forward gain (native overwrite uses `0x52` here) |

These are written only when the link is HBR (`rate == 10`); HBR2/HBR3/RBR paths are
untouched.

## Test hardware

- Panasonic CF-SV1 board-mod mini PC (no internal eDP panel), i5-1135G7 (TGL-U, 80 EU, `8086:9a49`)
- Type-C DP-alt portable monitor, 2-lane HBR, 1920x1200@60 (measured 59.00 Hz), 154 MHz link clock
- macOS Tahoe 26.7.3, WhateverXe 0.8.5

## Reproduction (before the fix)

1. Boot with the Type-C monitor attached; link trains and desktop is stable.
2. Soft or cold reboot. ~50% of cycles end with a black screen after the Apple logo / picker.
3. On failure, the sink shows the corrupted link state
   (`DPCD 0x210 = fffff489`, 32,767 symbol errors) and the framebuffer logs a link-loss
   event on the Type-C DDI (same path as the known `Link loss occurred on DDI3` message).

## Result (after the fix)

- 3/3 consecutive soft reboots: zero link loss, `DPCD 0x202 = 77 00 01` steady, desktop stable.
- Pre-fix failures reproduced on the same machine and workload before applying the change.

## Notes

- The change only pins the 4 DKL PLL registers for HBR; it does not alter training,
  AUX, hot-plug or power sequencing paths.
- Single-machine validation so far — confirmation from other TGL Type-C users welcome.
- Related observation on the same machine: the framebuffer's Ice Lake PLL overwrite is
  also implicated in the DDI5/TC3 TMDS discussion (see separate issue dossier).
