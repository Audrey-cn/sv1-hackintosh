# 待决清单（Q 编号）—— 全部收口（2026-11-18 到货点检）

> 状态：Q1–Q5 已全部回答，无待决项。后续新问题按 Q6 起编号。

## Q1 · 一线通便携屏分辨率 → ✅ **≤1080p 级**（用户：肯定不是 2K，1.5K 也够呛）
**结论**：落在 WhateverXe 实测范围（1080p60）内，HiDPI 风险最低档，EFI 不需为高分屏预排
缩放补丁。安装日仍用 HDMI（无驱动阶段 USB-C 输出未验证）。

## Q2 · 512G 盘布局 → ✅ **纯 macOS 起步**；Linux（Omarchy）以后分区加
**结论**：卖家预装的"纪念版 Win10"不留（用户：要留也重装，且多半装 Linux 不装 Windows）。
顺序 = 先 macOS、后 Linux（Linux 装完挂 OC chainload，BIOS 启动顺序 OC 优先）。

## Q3 · 供电 → ✅ **DC 圆口**（5.5×2.5，16V 3A+）
**结论**：好处理；一线通屏不与主机抢 USB-C 供电。

## Q4 · 板载 RJ45 → ✅ **有**
**结论**：SSH 首通道 = 有线网口，早期迭代不依赖 Wi-Fi 驱动就绪。

## Q5 · 内存实测 → ✅ **16GB DDR4，实测 ~2666 MT/s**
CPU-Z：DRAM 1330.2MHz ×2，CL24-24-24-56 / tRFC 374 / CR 1T，Memory Controller 1331.5MHz；
Channel # 显示 "4 x 64-bit"（待交叉验证）；SPD 页报 LPDDR4 / Samsung / 每模块 2GB。
**结论**：卖家宣传"三星 LPDDR4 4267MHz"为宣传口径，**实测 2666**。
带宽预期从"约 60+ GB/s"修正为"约 42.6 GB/s（按 128-bit 计），仍比 SV9 的 LPDDR3-2133 高约 25%"。
**不改变任何装机决策**，仅修正性能预期（Xe 80EU 吃带宽）。

## 附：BIOS/启动键（更正）
**松下 Let's note = F2**（官方 FAQ：Panasonic 画面期间按住 F2 进 Setup Utility；
Boot 设备在 BIOS 的 Boot 菜单里选）。此前记录的"F7"作废。
