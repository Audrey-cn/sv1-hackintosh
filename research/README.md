# 调研任务清单

| # | 任务 | 优先级 | 状态 | 交付形态 |
|---|---|---|---|---|
| R1 | GPD MicroPC 2 / CHUWI MiniBook X 的睡眠 ACPI 补丁考古（WEX issue 区、机型 fork、作者留痕） | 高 | 待启动 | research/参照系-睡眠ACPI.md |
| R2 | 松下 CF-SV1 BIOS IFR 解读（CFG Lock/DVMT/隐藏菜单项），结合取证包 | 高 | 等取证 | evidence/ + 短报告 |
| R3 | WEX 上游动态跟踪（0.5.0 / WEX-Graphics 0.2.0 发布即测） | 中 | 持续 | research/上游动态.md |
| R4 | AX201 在 macOS 26 的现状：itlwm vs AirportItlwm vs 2026 Intel 网卡原生 AirDrop 方案 | 中 | ✅ 已收口（2026-11-18） | research/AX201-无线方案-R4.md |
| R5 | 机型 fork 参照系补全（X1Carbon-G11 / RaptorLakeP / XPS13Plus 的补丁结构与提交节奏） | 中 | 部分 | research/参照系-机型fork.md |
| R6 | 松下 Let's note EC 已知文档/社区逆向（日文圈有没有人整理过 EC 查询表） | 中 | 待启动 | 短报告 |
| R7 | macOS 27-on-x86 动向：NullMoth Liberator（v3-kit "macOS 27 package"）、Stela 引导器（arm→x86）真伪与成熟度 | 中 | 待启动 | 一页结论（若成立则重估"天花板 macOS 26"） |
| R8 | OpCore-Simplify 对 Tiger Lake + WhateverXe 的支持度实测（规则库含否 WEX/TGL；输出的显卡层是什么） | 高 | 待启动（机器到手后） | 结论进 research/工具生态.md |

规则：每项调研产出一页结论 + 来源清单；结论标证据分级（实测/上游文档/社区口述）。
