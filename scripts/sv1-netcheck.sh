#!/bin/bash
# 网络自检（macOS / Linux 都能跑）：bash sv1-netcheck.sh
# 在 SV1 上执行；用来确认 DHCP、DNS、到 Mac 的连通性
set -u
MAC_IP="${1:-192.168.1.13}"

echo "== 地址"
(ip -4 addr 2>/dev/null || ifconfig | grep "inet ") | head -20

echo "== 路由/网关"
(ip route 2>/dev/null || netstat -rn | head -6) | head -8

echo "== DNS"
cat /etc/resolv.conf 2>/dev/null | grep -v '^#' | head -3

echo "== 到 Mac ($MAC_IP)"
ping -c2 -W2 "$MAC_IP" 2>/dev/null || echo "  ping 不通"

echo "== Mac 8000 端口（临时服务用）"
(nc -zv -w2 "$MAC_IP" 8000 2>&1 | tail -1) || true

echo "== 本机 SSH 服务"
(nc -zv -w1 127.0.0.1 22 2>&1 | tail -1) || true
