# SV1 Hackintosh · Tiger Lake + macOS 26 Tahoe + WhateverXe 工程展示与工具箱

松下 CF-SV1 主板改小主机（**i5-1135G7 / Iris Xe G7 80EU `8086:9a49` / 16G LPDDR4X-4267**）
的黑苹果工程仓。不是"装上系统"的教程仓，而是一份 **Tiger Lake 核显跑 macOS 26 Tahoe**
的工程展示（engineering showcase）+ 可复用工具箱（toolkit）：

- 路线：OpenCore + Lilu + **WhateverXe**（唤醒苹果封存的 `AppleIntelTGLCompat` 存量驱动）；
- 系统：macOS Tahoe **26.7.3**（25G342）+ OpenCore 1.0.8 + Lilu 1.7.2 + WhateverXe 0.8.5 + WhateverXe-Graphics 0.4.5；
- 成果：Type-C 60Hz Metal 2 满血亮屏、原生 Wi-Fi/蓝牙/声卡全通、16 秒快速启动、
  Display Sleep 稳态 + Phase 1 硬件 S3 实测定性，并向 [b00t0x/WhateverXe](https://github.com/b00t0x/WhateverXe)
  上游输出补丁与硬件档案（见 [`docs/upstream/`](docs/upstream/)）。

> 英文版：[README.en.md](README.en.md)

## 硬件与验证状态（实测）

| 部件 | 规格 | 状态 |
|---|---|---|
| CPU | Intel i5-1135G7（卖家标称 1145G7，实测降一档，路线不变） | ✅ XCPM 变频正常 |
| GPU | Iris Xe G7 80 EU，1536 MB 动态显存 | ✅ **Metal 2 满血** |
| Type-C 显示 | 一线通便携屏 `1920x1200 @ 59Hz`（60Hz 级） | ✅ 清晰稳定无丢链；**4 寄存器 DKL PLL 修复**根治 ~50% 概率重启掉链（`DPCD 0x210=fffff489`）；热插拔可用 |
| Wi-Fi | Intel AX201 | ✅ **原生**：laobamac/itlwm `AirportItlwm-Tahoe v2.4.0-alpha`，免 HeliPort、免 OCLP 破根 |
| 蓝牙 | Intel AX201 BT `8087:0026` | ✅ 自编 **IntelBTPatcher v2.5.0**（`scripts/build-intelbtpatcher.py`）+ IntelBluetoothFirmware 2.4.0 + BlueToolFixup 2.7.2 |
| 声卡 | Realtek ALC295 3.5mm（HDA 控制器 `8086:a0c8`） | ✅ **VoodooHDA_BL v3.7.1**（Tahoe 已移除 AppleHDA）；耳机输出 + 麦克风输入实测正常 |
| 有线网 | Intel I219-V | ✅ IntelMausi 1.0.8 |
| 存储 | Lexar 500GB NVMe | ✅ TRIM 开启（NVMeFix 与该盘冲突 panic，已禁用） |
| 启动 | OpenCore + OpenCanopy **GoldenGate** 主题 | ✅ **16s 快速启动**：DDI0 AUX 快速失败补丁消除 630 次内屏幽灵探测（省 15–20s，38s→16s） |
| 电源 | Display Sleep 稳态 | ✅ 熄屏 100% 秒亮、零崩溃、不断网；**Phase 1 硬件 S3 实机定性**：固件 S0ix-only（`FACP` Bit 21=1、DSDT 无 `_S3`），外挂 SSDT-S3 可进 S3 但唤醒报 `Sleep Wake failure in EFI 0x1f`，结论=固件/EC 不支持可靠 S3 |
| 板载 HDMI | DDI5 / TC3（VBT `0x60d2`） | 🚧 硬件档案已提交上游（[issue-03](docs/upstream/issue-03-sv1-ddi5-tc3-hdmi.md)），本地 Stage 1（GMBUS pin 11 读 EDID）推进中 |

已知平台限制（上游固有）：FairPlay/流媒体 DRM 永久无解（与 10 代核显同病）；
x86 黑苹果天花板 = macOS 26.x（27 起仅 Apple Silicon）。

## 可复用工具

| 脚本 | 用途 |
|---|---|
| [`scripts/extract-panasonic-bios-ifr.py`](scripts/extract-panasonic-bios-ifr.py) | 松下 AMI BIOS 逆向：官方 `BIOS_xxx.exe` → CAB → PE `.rsrc` → MS-XCA **LZNT1** 解压出 ROM → UEFI **LZMA** 定位 AMI Setup FFS（GUID `899407D7-…`）→ IFRExtractor-RS 出人读 IFR。已用于定位 `Low Power S0 Idle` = `Setup(0x1):0x3B`、`CFG Lock` = `CpuSetup:0x43` |
| [`scripts/build-intelbtpatcher.py`](scripts/build-intelbtpatcher.py) | Tahoe 版 **IntelBTPatcher v2.5.0** 一键构建器：MacKernelSDK + Lilu SDK 编译 x86_64 kext，自带 Info.plist 变量展开、生命周期符号与 userspace ABI 泄漏校验（构建后即验证） |

## 使用 efi/v0.9-template/

`efi/v0.9-template/` 是可直接套用的 EFI 稳态模板（config.plist + 4 张 SSDT 源码），
对应上表全部验证项：

1. **必须自行生成 SMBIOS**——模板中三码为占位符
   （`CHANGE_ME_SERIAL_VIA_GENSMBIOS` / `CHANGE_ME_MLB_VIA_GENSMBIOS` / 全零 UUID）。
   用 [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) 生成 `MacBookPro16,2`
   的 Serial/MLB/UUID 填入 `PlatformInfo -> Generic` 后再启动；
   **严禁**照抄他人三码或本仓任何历史值。
2. 按 `Kernel -> Add` 顺序放入 kext（Lilu 必须在前；WhateverXe 之后是
   VirtualSMC / AMFIAnchor / 网络 / 蓝牙 / VoodooHDA_BL 全家桶）。
3. SSDT 源码在 `ACPI/`（SSDT-AWAC / SSDT-EC / SSDT-PLUG-ALT / SSDT-USBX），
   `iasl` 编译为 `.aml` 放入 `EFI/OC/ACPI/`。
4. **WhateverGreen 与 WhateverXe 严禁同时启用**（最常见的翻车点）。
5. 关键 quirk 速查：`DisableSecurityPolicy=true` + `ProtectUefiServices=true`
   （松下 Aptio V 固件 `LoadImage` 会砸 `GetMemoryMap`）、Comet Lake CPUID 伪装、
   `AppleXcpmExtraMsrs/ForceExitBootServices/ProtectMemoryRegions/LapicKernelPanic`、
   `AAPL,GfxYTile`（Tile-X/Y 错配修复）、`framebuffer-stolenmem` + `-igfxdvmt`（DVMT 60MB）。
6. 睡眠稳态：`pmset -a sleep 0 displaysleep 10 womp 0 powernap 0 standby 0 hibernatemode 0 tcpkeepalive 0`。

## 上游贡献草稿（docs/upstream/）

| 文件 | 提交目标 | 内容 |
|---|---|---|
| [pr-01-tgl-dkl-pll-hbr-4reg.md](docs/upstream/pr-01-tgl-dkl-pll-hbr-4reg.md) | b00t0x/WhateverXe PR | TGL 2-lane HBR 154MHz Type-C 4 寄存器 DKL PLL 修复（`0x39/0x3A/0x3C/0x3E`） |
| [pr-02-tgl-ddi0-aux-fast-fail.md](docs/upstream/pr-02-tgl-ddi0-aux-fast-fail.md) | b00t0x/WhateverXe PR | 12 行 `wrapTGLRunAUX` DDI0 AUX 快速失败，消 630 次超时 / ~20s 启动延迟 |
| [issue-03-sv1-ddi5-tc3-hdmi.md](docs/upstream/issue-03-sv1-ddi5-tc3-hdmi.md) | b00t0x/WhateverXe Issue | CF-SV1 DDI5/TC3 板载 HDMI 硬件档案（VBT/门禁/现象全量） |

## 目录与纪律

`docs/` 人读文档（[00-讨论日志](docs/00-讨论日志.md) · [02-研究汇总](docs/02-研究汇总.md) · [03-攻坚路线](docs/03-攻坚路线.md)）·
`evidence/` 实机取证 · `research/` 调研产出 · `scripts/` 工具 · `build/` 构建与验证记录。

- 证据分级：**实测 > 上游文档 > 社区口述**；推测一律标注"假设·未验证"。
- SSDT/ACPI 层适配属社区常规灰线；**FairPlay 类信任链破解不碰**。
- 变更 EFI 前先备份（`efi-sync.sh` 自动备份到 `OC-BACKUP-<日期>`）。
