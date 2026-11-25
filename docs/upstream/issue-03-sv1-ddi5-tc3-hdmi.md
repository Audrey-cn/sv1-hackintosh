# Upstream Issue draft — b00t0x/WhateverXe

> Ready to paste. Suggested title below; body follows verbatim.

**Suggested title:**
`Hardware dossier: Panasonic CF-SV1 DDI5/TC3 native HDMI (VBT 0x60d2, ddc_pin 6 → GMBUS pin 11) blocked by two native gates`

---

## Summary

Filing a full hardware dossier for the onboard HDMI port of a Panasonic CF-SV1
(board-mod mini PC, no internal eDP panel), which sits on **DDI5 (TC3) as native HDMI**
but is currently unusable: the native Tahoe framebuffer probes it as DP, times out,
and two native gates reject the pieces a TC-HDMI modeset would need. This complements
the TC3 Legacy TMDS discussion in #196 with concrete VBT/registry/DDC data.
No fix proposed yet — we are sequencing local work (Stage 1 below) and would like
upstream guidance on where a TC-HDMI path should live.

## Machine

- Panasonic CF-SV1 board-mod (no internal eDP), i5-1135G7 (TGL-U, 80 EU, `8086:9a49`)
- macOS Tahoe 26.7.3, WhateverXe 0.8.5, OpenCore 1.0.8
- Display path in daily use: DDI3 Type-C DP-alt (works, see separate PRs). The onboard
  HDMI connector is the target of this dossier.

## VBT / wiring facts

| Item | Value |
|---|---|
| VBT DDI5 port entry | `type = 0x60d2` (HDMI), `dvo = 0xe`, `ddc_pin = 6` |
| DDC route | VBT `ddc_pin 6` → TGL hardware **GMBUS pin 11** |
| Native binding | per-DDI native binding for ddi=5 published as `TGLTCNativeBinding5` in IORegistry |
| Applied connector (local experiment) | `[5, 11, 2, 1, 0x800, 0x202]` — slot 5 of the platform port copy, DKL field 1, all unrelated bytes intact |

## Observed behavior (before any driver change)

1. Plugging the HDMI cable raises **DDI5 HPD** correctly — the physical route is alive.
2. The native framebuffer probes the port **as DP**: AUX transactions on ddi=5 run into
   the ground and report **`ddi=5 AUX timeout`** (no DPCD answers — it is a TMDS sink).
3. On TC3 Legacy TMDS attempts the log shows
   `[IGFB][ERROR][PORT] Unsupported DDI` — consistent with #196.

## Two native gates blocking TC HDMI

1. **GMBUS range rejection**: the native GMBUS admission range does not include
   **pin 11**, so even DDC/EDID reads over the correct hardware bus are refused.
2. **`enableDklPhyClocks` connector-type rejection**: the native
   `enableDklPhyClocks` path rejects **connector type 2** (HDMI), so DKL PHY clocks
   never come up for this connector — no TMDS light-up regardless of DDC.

Both gates are in the Apple payload; a working TC-HDMI path needs them addressed
(ours or upstream's) in addition to DKL PLL TMDS start/stop sequencing.

## Local work split (for coordination, not asking upstream to absorb it yet)

- **Stage 1 — GMBUS pin 11 + EDID** (detection/DDC only, no TMDS modeset): admit
  hardware GMBUS pin 11 for this qualified route, complete 128-byte EDID reads with a
  diagnostic counter (`gmbusCalls` / `edidReads`), fail closed on donor-identity
  mismatch. CPU-side verification harness passing locally; not yet deployed.
- **Stage 2 — DKL PLL TMDS bring-up** (start/stop + light-up): not started.

DDI3 Type-C native arguments, return values, topology and DP-alt FIA consumers are
preserved untouched by both stages.

## Asks

1. Is a TC-HDMI (connector type 2) path on the upstream roadmap for TGL, and would the
   GMBUS pin 11 admission + `enableDklPhyClocks` type-2 handling be accepted as a
   contribution in this shape?
2. Any guidance on where TMDS modeset (DKL PLL start/stop) should sit relative to the
   existing TC-Cold / AUX / FIA flow would help us avoid diverging in a fork.

Happy to provide raw VBT extracts, IORegistry dumps (`TGLTCNativeBinding5`,
`WhateverXeDPCD*` traces) and test cycles on real hardware.
