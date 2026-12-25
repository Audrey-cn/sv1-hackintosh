> [!IMPORTANT]
> **This repository has been merged into [Audrey-cn/beyond-intel-mac](https://github.com/Audrey-cn/beyond-intel-mac)** (see [`machines/cf-sv1-tgl`](https://github.com/Audrey-cn/beyond-intel-mac/tree/main/machines/cf-sv1-tgl)).
> This repository is now archived (read-only). Please follow the unified repository for future updates and issues.

<div align="center">

# 🍎 SV1 Hackintosh · Tiger Lake × macOS 26 Tahoe

**Panasonic CF-SV1 (i5-1135G7 / Iris Xe 80EU) × WhateverXe Engineering Showcase &amp; Reusable Toolkit**

`macOS Tahoe 26.7.3` · `OpenCore 1.0.8` · `WhateverXe 0.8.5` · `Metal 2 Dual-Port Type-C + HDMI` · `v1.0.2`

<p><a href="README.md"><strong>简体中文</strong></a> | <strong>English</strong></p>
<p>
  <a href="#hardware--verified-status-measured-on-real-hardware">Hardware Matrix</a> ·
  <a href="#reusable-tools">Reusable Tools</a> ·
  <a href="#using-efiv10-template-v09-template-kept-for-reference">EFI v1.0 Template</a> ·
  <a href="#upstream-contribution-drafts-docsupstream">Upstream Drafts</a>
</p>

</div>

---

A Hackintosh engineering repository for a Panasonic CF-SV1 board-mod mini PC
(**i5-1135G7 / Iris Xe G7 80EU `8086:9a49` / 16 GB LPDDR4X-4267**).
Not an "install guide" — an **engineering showcase** for running macOS 26 Tahoe on
Tiger Lake integrated graphics, plus a **reusable toolkit**:

- Stack: OpenCore + Lilu + **WhateverXe** (reviving Apple's dormant `AppleIntelTGLCompat` driver stack);
- System: macOS Tahoe **26.7.3** (25G342) + OpenCore 1.0.8 + Lilu 1.7.2 + WhateverXe 0.8.5 + WhateverXe-Graphics 0.4.5;
- Results: **Dual-port Type-C + onboard native HDMI `1920×1200@59Hz` pure RGB 4:4:4 Metal 2**, native Wi-Fi / Bluetooth / audio,
  16 s (Type-C) / 25.2 s (HDMI) auto-lit fast boot, Display Sleep steady state + real-hardware Phase 1 S3 verdict —
  and upstream patches & hardware dossiers submitted to [b00t0x/WhateverXe](https://github.com/b00t0x/WhateverXe)
  ([#217](https://github.com/b00t0x/WhateverXe/issues/217) / [#218](https://github.com/b00t0x/WhateverXe/issues/218) / [#219](https://github.com/b00t0x/WhateverXe/issues/219)).

## Hardware & verified status (measured on real hardware)

| Component | Spec | Status |
|---|---|---|
| CPU | Intel i5-1135G7 (seller advertised i5-1145G7; measured one tier lower, same route) | ✅ XCPM power management working |
| GPU | Iris Xe G7 80 EU, 1536 MB dynamic VRAM | ✅ **Full Metal 2 acceleration** |
| Type-C display | USB-C one-cable portable monitor `1920x1200 @ 59 Hz` (60 Hz class) | ✅ Sharp & stable, no link drops; **4-register DKL PLL fix** ends ~50%-of-reboots link loss (`DPCD 0x210=fffff489`); hot-plug works |
| Wi-Fi | Intel AX201 | ✅ **Native**: laobamac/itlwm `AirportItlwm-Tahoe v2.4.0-alpha` — no HeliPort, no OCLP root patches |
| Bluetooth | Intel AX201 BT `8087:0026` | ✅ Self-built **IntelBTPatcher v2.5.0** (`scripts/build-intelbtpatcher.py`) + IntelBluetoothFirmware 2.4.0 + BlueToolFixup 2.7.2 |
| Audio | Realtek ALC295 3.5 mm (HDA controller `8086:a0c8`) | ✅ **VoodooHDA_BL v3.7.1** (Tahoe removed AppleHDA); headphone out + mic in verified |
| Ethernet | Intel I219-V | ✅ IntelMausi 1.0.8 |
| Storage | Lexar 500 GB NVMe | ✅ TRIM enabled (NVMeFix conflicts with this drive — disabled) |
| Boot | OpenCore + OpenCanopy **GoldenGate** theme | ✅ **16 s fast boot**: DDI0 AUX fast-fail patch removes 630 phantom internal-panel probes per boot (saves 15–20 s, 38 s → 16 s) |
| Power | Display Sleep steady state | ✅ 100% instant screen-on wake, zero crashes, stays online; **Phase 1 hardware S3 verdict**: firmware is S0ix-only (`FACP` Bit 21=1, no `_S3` in DSDT); injected SSDT-S3 reaches real S3 but wake fails with `Sleep Wake failure in EFI 0x1f` — firmware/EC cannot do reliable S3 |
| Onboard HDMI | DDI5 / TC3 (VBT `0x60d2`, GMBUS pin 11) | ✅ **v1.0.2 live-verified**: `1920x1200 @ 59 Hz` pure RGB 4:4:4 Metal 2; Stage 1 (GMBUS pin 11 256 B EDID) + Stage 2 (TGL TC3 `PHY=0x16A000 / PLL=0x46038` TMDS) + kernel EDID RGB-only sanitizer + `v1.0.2` shutdown/FIA drain + `install-hdmi-boot-kick.sh` dual-port LaunchDaemon (25.2 s auto-lit boot, clean Restart; known limit: GUI S5 Shutdown with HDMI attached latches Panasonic EC — use Display Sleep or Restart → brief power press at OpenCore menu, [WhateverXe#219](https://github.com/b00t0x/WhateverXe/issues/219)) |

Known platform limits (inherent upstream): FairPlay / streaming DRM is permanently unsolvable
(same as 10th-gen Intel graphics); x86 Hackintosh ceiling = macOS 26.x (27 is Apple Silicon only).

## Reusable tools

| Script | Purpose |
|---|---|
| [`scripts/extract-panasonic-bios-ifr.py`](scripts/extract-panasonic-bios-ifr.py) | Panasonic AMI BIOS reverse pipeline: official `BIOS_xxx.exe` → CAB → PE `.rsrc` → MS-XCA **LZNT1** decompression to ROM → UEFI **LZMA** section → AMI Setup FFS (GUID `899407D7-…`) → human-readable IFR via IFRExtractor-RS. Used to locate `Low Power S0 Idle` = `Setup(0x1):0x3B` and `CFG Lock` = `CpuSetup:0x43` |
| [`scripts/build-intelbtpatcher.py`](scripts/build-intelbtpatcher.py) | One-shot **IntelBTPatcher v2.5.0** builder for Tahoe: compiles an x86_64 kext against MacKernelSDK + the Lilu SDK, with Info.plist variable expansion and post-build verification of lifecycle symbols and userspace ABI leaks |
| [`scripts/install-hdmi-boot-kick.sh`](scripts/install-hdmi-boot-kick.sh) | Installs system-level `/Library/LaunchDaemons/com.sv1.hdmi-kick.plist` to kick HDMI `FB1` once when macOS adopts GOP without calling `LightUpTMDS`, cutting cold HDMI boot from 58.7 s to **25.2 s** |
| [`patches/whateverxe-sv1-v1.0.patch`](patches/whateverxe-sv1-v1.0.patch) | Clean unified diff against `WhateverXe 0.8.5` (`git apply -p1`): 4-register DKL PLL HBR fix, `-sv1-no-edp` + DDI0 AUX fast-fail, `-sv1-ddi5-hdmi` Stage 1 + Stage 2 (TGL TC3 HDMI TMDS), and kernel EDID RGB-only sanitizer |

## Using efi/v1.0-template/ (v0.9-template kept for reference)

`efi/v1.0-template/` is the **v1.0 dual-port steady-state EFI template** (Type-C + onboard native HDMI, `config.plist` + 4 SSDT sources; the Type-C-only baseline remains in `efi/v0.9-template/`):

1. **You MUST generate your own SMBIOS.** The template ships placeholders
   (`CHANGE_ME_SERIAL_VIA_GENSMBIOS` / `CHANGE_ME_MLB_VIA_GENSMBIOS` / all-zero UUID).
   Run [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) for `MacBookPro16,2`,
   fill Serial/MLB/UUID into `PlatformInfo -> Generic`, then boot.
   **Never** copy anyone's existing serials — including anything from this repo's history.
2. Install kexts in the `Kernel -> Add` order (Lilu first; WhateverXe followed by
   VirtualSMC / AMFIAnchor / networking / Bluetooth / VoodooHDA_BL).
3. SSDT sources live in `ACPI/` (SSDT-AWAC / SSDT-EC / SSDT-PLUG-ALT / SSDT-USBX);
   compile with `iasl` into `.aml` files under `EFI/OC/ACPI/`.
4. **WhateverGreen and WhateverXe must never be enabled together** (the classic crash).
5. Key quirks: `DisableSecurityPolicy=true` + `ProtectUefiServices=true`
   (Panasonic Aptio V firmware trashes `GetMemoryMap` during `LoadImage`),
   Comet Lake CPUID spoof, `AppleXcpmExtraMsrs/ForceExitBootServices/ProtectMemoryRegions/LapicKernelPanic`,
   `AAPL,GfxYTile` (Tile-X/Y mismatch fix), `framebuffer-stolenmem` + `-igfxdvmt` (60 MB DVMT).
6. Sleep steady state: `pmset -a sleep 0 displaysleep 10 womp 0 powernap 0 standby 0 hibernatemode 0 tcpkeepalive 0`.

## Upstream contribution drafts (docs/upstream/)

| File | Target | Content |
|---|---|---|
| [pr-01-tgl-dkl-pll-hbr-4reg.md](docs/upstream/pr-01-tgl-dkl-pll-hbr-4reg.md) | b00t0x/WhateverXe PR | TGL 2-lane HBR 154 MHz Type-C 4-register DKL PLL fix (`0x39/0x3A/0x3C/0x3E`) |
| [pr-02-tgl-ddi0-aux-fast-fail.md](docs/upstream/pr-02-tgl-ddi0-aux-fast-fail.md) | b00t0x/WhateverXe PR | 12-line `wrapTGLRunAUX` DDI0 AUX fast-fail cutting 630 timeouts / ~20 s boot delay |
| [issue-03-sv1-ddi5-tc3-hdmi.md](docs/upstream/issue-03-sv1-ddi5-tc3-hdmi.md) | b00t0x/WhateverXe Issue | CF-SV1 DDI5/TC3 onboard HDMI hardware dossier (VBT / gates / symptoms) |

## Layout & discipline

`docs/` human docs (Chinese: [00-discussion log](docs/00-讨论日志.md) · [02-research](docs/02-研究汇总.md) · [03-roadmap](docs/03-攻坚路线.md)) ·
`evidence/` on-hardware evidence · `research/` research output · `scripts/` tools · `build/` build & validation records.

- Evidence grading: **measured > upstream docs > community hearsay**; speculation is always
  labeled "hypothesis · unverified".
- SSDT/ACPI-level adaptation is normal community gray-area work; **FairPlay-style
  trust-chain circumvention is off-limits**.
- Always back up the EFI before changing it (`efi-sync.sh` auto-backs-up to `OC-BACKUP-<date>`).

---

## 🤝 Open Collaboration — Fork, Issues & PRs Welcome

This engineering repo openly welcomes **Forks, Issues, and Pull Requests** from fellow Hackintosh and Panasonic Let's Note tinkerers! Whether you own a CF-SV1, another 11th-Gen Tiger Lake laptop, or are hacking on WhateverXe / AMI BIOS IFR:

- **Fork & build on it** — reuse scripts, patches, and EFI templates freely (just remember to generate your own SMBIOS).
- **Open an [Issue](https://github.com/Audrey-cn/sv1-hackintosh/issues)** — hardware logs, BIOS version diffs, and real-machine test reports are always appreciated.
- **Submit a [Pull Request](https://github.com/Audrey-cn/sv1-hackintosh/pulls)** — patch refinements, script fixes, and measured evidence additions are all welcome.

## Maintainer’s note on open research

I oppose [Anthropic’s different rules for public and internal models in LLM pretraining research](https://www.anthropic.com/news/expanding-safeguards-ai-research). I ask Anthropic and those acting on its behalf to refrain from using this project for training, evaluation, or improving Claude and Claude Code.

This is a voluntary request from the maintainer. It changes no license, grants no additional rights, and does not restrict independent developers’ choice of tools.
