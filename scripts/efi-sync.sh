#!/usr/bin/env bash
# efi-sync.sh —— Mac 侧迭代：把本仓 efi/ 目录推到 SV1 的 ESP 并重启
# 用法: bash scripts/efi-sync.sh <user@sv1-host> [ESP 路径，默认 /Volumes/ESP]
# 前置: SV1 已装 macOS 且 SSH 通；ESP 挂载方式见 SV1 侧 mount-esp 说明
set -euo pipefail

REMOTE="${1:?用法: efi-sync.sh <user@sv1-host> [esp路径]}"
ESP="${2:-/Volumes/ESP}"
SRC="$(dirname "$0")/../efi"

[ -d "$SRC/EFI" ] || { echo "[!] 未找到 $SRC/EFI（先构建 EFI）"; exit 1; }

# 1. 远端备份现有 EFI（救援层纪律）
STAMP="$(date +%Y%m%d-%H%M%S)"
ssh "$REMOTE" "mkdir -p '$ESP/EFI/OC-BACKUP-$STAMP' && cp -R '$ESP/EFI'/* '$ESP/EFI/OC-BACKUP-$STAMP/' 2>/dev/null || true"

# 2. 推送新 EFI
rsync -av --delete "$SRC/EFI/" "$REMOTE:$ESP/EFI/"

# 3. 校验关键文件存在
ssh "$REMOTE" "test -f '$ESP/EFI/OC/config.plist' && test -f '$ESP/EFI/BOOT/BOOTx64.efi' && echo '[OK] ESP 更新完成'"

# 4. 可选重启（默认不自动重启，人工确认后手动）
echo "确认无误后手动执行: ssh $REMOTE 'sudo reboot'"
