# 参照系：机型 fork 解剖（初稿，标注证据分级）

> 作用：我们的"照图施工"图纸就是这几个项目。已知信息来自 WEX README 的 credits
> 与公开页，**内部结构未考古（假设·未验证）**，考古任务见 research/README.md 的 R5。

## 已知的机型 fork 地图

| 项目 | 机型/芯片 | 已知贡献 | 对我们的意义 |
|---|---|---|---|
| JulioNectar/Hackintosh-XPS13Plus-IrisXe-Tahoe | Dell XPS 13 Plus 9320（Raptor Lake-P Xe） | 公开 EFI、setup guide、修复清单与 open issues；compiler adapter 与 LLVM bridge 供 WEX Graphics 采用 | **完整工作样板**：机型 EFI + 文档 + issue 治理，照它建我们的交付物 |
| dssoftx/Hackintosh-X1Carbon-G11-IrisXe-Tahoe | ThinkPad X1 Carbon G11（RPL-P） | 内部屏（eDP）工作被 WEX 引用 | eDP/面板适配思路；SV1 是外接屏场景，参考价值中 |
| samranahmad09/WhateverXe-RaptorLakeP | RPL-P 通用 | 内部屏相关工作被 WEX 引用 | RPL-P 与 TGL 显示路径差异对照 |
| zep245/IrisXe-macos-driver | Tiger Lake 8086:9A49（实验） | 自研式驱动路线：显示 + Metal，Sequoia/Tahoe | **Plan B**：若 WEX 路线受阻，存在独立实现可评估 |
| steve12311（NootedRed fork）/TK讲科技 | AMD 5800H Vega | 花屏/背光/视频硬解修复，AI 辅助排查先例 | 证明"机型级修复 + AI 辅助"的工程模式可行（社区口述，未交叉核实） |

## 待考古问题（R5）

1. XPS13Plus 的修复清单结构：他们怎么组织 per-issue 的补丁与验证记录？
2. 他们的 ACPI 层做了什么（EC/睡眠相关）？和 WEX 驱动层的分工边界？
3. 提交节奏：上游 WEX 更新后 fork 如何 rebase，有没有失控分叉的教训？
4. 显示重连/热插拔：这些 fork 里有没有机型级 workaround（如强制 modeset、HPD 轮询）？

## 结论（当前）

- 我们的交付物形态照 XPS13Plus 组织：EFI + 修复清单 + open issues + 复现日志；
- 我们的独有增量是**松下 EC/ACPI 暗号表**（谁都不会替我们做）；
- 热插拔以 issue 贡献 + 机型验证为主，不单开炉灶。
