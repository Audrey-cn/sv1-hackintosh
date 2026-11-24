#!/bin/bash
# SV1 装好 macOS 后运行：bash sv1-postinstall-ssh.sh
# 作用：设主机名 sv1 → 开 SSH/屏幕共享 → 装 Mac 公钥 → 禁睡眠 → 打印网络状态
set -u

echo "== 1) 主机名设为 sv1（之后同网段可用 sv1.local，不用记 IP）"
sudo scutil --set HostName sv1
sudo scutil --set LocalHostName sv1
sudo scutil --set ComputerName SV1

echo "== 2) 开启远程登录 SSH"
sudo systemsetup -setremotelogin on 2>/dev/null \
  || sudo launchctl load -w /System/Library/LaunchDaemons/ssh.plist 2>/dev/null \
  || echo "  [!] 需手动：系统设置 → 通用 → 共享 → 远程登录"

echo "== 3) 开启屏幕共享（VNC）"
sudo /System/Library/CoreServices/RemoteManagement/ARDAgent.app/Contents/Resources/kickstart \
  -activate -configure -access -on -restart -agent -privs -all 2>/dev/null \
  || echo "  [!] 屏幕共享需手动开启：共享 → 屏幕共享"

echo "== 4) 安装 Mac 公钥（免密登录）"
mkdir -p ~/.ssh && chmod 700 ~/.ssh
PUB="$(dirname "$0")/id_ed25519_sv1.pub"
if [ -f "$PUB" ]; then
  FPR=$(cut -d' ' -f2 "$PUB")
  if grep -q "$FPR" ~/.ssh/authorized_keys 2>/dev/null; then
    echo "  [OK] 公钥已存在"
  else
    cat "$PUB" >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys
    echo "  [OK] 公钥已加入"
  fi
else
  echo "  [!] 未找到 id_ed25519_sv1.pub——把它和本脚本放同一目录再跑"
fi

echo "== 5) 桌面机不睡眠（睡眠尚未打通）"
sudo pmset -a sleep 0 disksleep 0 powernap 0 2>/dev/null || true

echo "== 6) 网络与服务状态"
for i in en0 en1 en2 en3; do
  ip=$(ipconfig getifaddr $i 2>/dev/null)
  [ -n "$ip" ] && echo "  $i: $ip"
done
echo "  主机名: $(scutil --get LocalHostName 2>/dev/null).local"
systemsetup -getremotelogin 2>/dev/null || true

echo
echo "完成。回到 Mac 上试："
echo "  bash connect-sv1.sh <你在 macOS 里的用户名>"
