#!/usr/bin/env bash
# SV1 取证脚本 —— 在 Linux Live USB 上以 root 运行
# 用法: sudo bash collect-evidence.sh <输出目录，默认 ./evidence-时间戳>
set -euo pipefail

OUT="${1:-./evidence-$(date +%Y%m%d-%H%M%S)}"
mkdir -p "$OUT/acpi" "$OUT/logs"
echo "取证输出目录: $OUT"

# 1. ACPI 全表（Phase 1 SSDT 攻坚的原料）
if command -v acpidump >/dev/null 2>&1; then
  acpidump -b -o "$OUT/acpi/" || echo "[!] acpidump 失败，退回 /sys 直拷"
  ( cd "$OUT/acpi" && for f in *.dat; do iasl -d "$f"; done ) 2>/dev/null || true
elif [ -d /sys/firmware/acpi/tables ]; then
  # 无 acpidump 也可取：Linux 直接暴露 ACPI 表，纯拷贝（Live 无网时的保底路径）
  cp -r /sys/firmware/acpi/tables "$OUT/acpi/tables" 2>/dev/null || true
  cp -r /sys/firmware/acpi/tables/dynamic "$OUT/acpi/tables-dynamic" 2>/dev/null || true
  echo "[i] 未装 acpidump，已从 /sys/firmware/acpi/tables 直拷原始表"
else
  echo "[!] 无法获取 ACPI 表，请换 Ubuntu Live 或安装 acpica-tools"
fi

# 2. 硬件清点
for cmd in "lspci -nn" "lsusb" "dmidecode" "lscpu" "lsblk -o NAME,SIZE,TYPE,MODEL"; do
  name=$(echo "$cmd" | awk '{print $1}')
  $cmd > "$OUT/logs/${name}.txt" 2>&1 || true
done

# 3. 内存通道与频率（答 Q5）
if command -v dmidecode >/dev/null 2>&1; then
  dmidecode -t memory > "$OUT/logs/memory-dmidecode.txt" 2>&1 || true
fi

# 4. 内核与固件信息
uname -a > "$OUT/logs/uname.txt" 2>&1 || true
dmesg > "$OUT/logs/dmesg.txt" 2>&1 || true

# 5. ACPI 原始表清单快照
ls -la "$OUT/acpi" > "$OUT/acpi/INDEX.txt" 2>&1 || true

echo "完成。请将 $OUT 整体拷回 Mac 并放入本仓 evidence/ 目录。"

# 6. 可选：把输出目录挂成 HTTP 服务，供 M1 Max 远程拉取（省去 U 盘带回）
# 用法: sudo bash collect-evidence.sh <输出目录> --serve
if [ "${2:-}" = "--serve" ] || [ "${1:-}" = "--serve" ]; then
  echo "[i] 本机网络地址（把这个 IP 告诉 Mac 那边）："
  ip -4 -o addr show scope global 2>/dev/null | awk '{print "    ", $2, $4}' || true
  echo "[i] 启动 http.server 于 $OUT:8000 —— 在 M1 Max 上执行:"
  echo "    curl -O http://<SV1-IP>:8000/<文件名>   或整目录拷贝"
  cd "$OUT" && python3 -m http.server 8000
fi
