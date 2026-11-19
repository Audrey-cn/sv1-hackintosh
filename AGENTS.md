# AGENTS.md —— 给编码宿主（Claude Code）的协作说明

## 项目是什么

松下 CF-SV1 小主机（i5-1145G7 / Iris Xe 80EU / 16G LPDDR4x）的黑苹果工程仓。
黑苹果路线：OpenCore + Lilu + **WhateverXe**（Tiger Lake 核显驱动，2026-10 新路线）。
不是"装上系统"的教程仓，而是三件攻坚的工程仓：
A) ACPI 睡眠（主攻，SSDT 层）；B) DP/USB-C 热插拔（参与上游）；C) 驱动完成度（蹲迭代）。

## 先读什么

1. `docs/00-讨论日志.md` —— 已定/待定/断点
2. `docs/03-攻坚路线.md` —— 当前 Phase 与 DoD
3. `docs/02-研究汇总.md` —— WhateverXe 安装要点（顺序敏感）与 known issues

## 目录约定

- `docs/` 人读文档；改动设计时同步更新 03-攻坚路线的进度
- `evidence/` 实机取证产物（acpidump、日志、截图），按日期建子目录
- `efi/` 构建产物（EFI/ 目录树），由脚本组装，勿手改散件不记录
- `scripts/` 取证与迭代脚本（collect-evidence.sh、efi-sync.sh 已就位）
- `research/` 调研产出（一页结论 + 来源 + 证据分级）
- `archive/` 废弃方案，勿删只移

## 工程纪律

- **WhateverGreen 与 WhateverXe 严禁同时启用**；AMFIPass 用 b00t0x 的 1.4.1 Mod 版；
  `csr-active-config=0x803`；Tahoe 需 26.7+。
- SSDT 改动 = 改 ACPI 层，不碰驱动；每次改动记录：改了什么、为什么、验证结果。
- 睡眠测试按 100 次循环计数，失败留存 darkwake/唤醒源日志到 evidence/。
- 变更 EFI 前先备份旧 EFI（efi-sync.sh 自动备份到 OC-BACKUP-<日期>）。
- 数字与事实分级：实测 > 上游文档 > 社区口述；推测标注"假设·未验证"。
- 不碰 FairPlay 类信任链破解（灰线红线纪律见 README）。

## 硬件事实速查

- GPU: Intel Xe G7 80 EU（WhateverXe 已测档）；显示器：HDMI / VGA / 雷电4（DP alt）
- 一线通便携屏（分辨率待定，Q1）常驻；安装期建议 HDMI
- 网络：AX201（itlwm）；板载 RJ45 待点检（Q4）；早期 SSH 需有线兜底
- 供电：DC 5.5×2.5 16V3A 或 PD 加装口（Q3）
- 板级：松下 OEM EC/ACPI，BIOS 卖家称无锁（待实测验证）
