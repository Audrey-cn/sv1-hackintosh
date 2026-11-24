#!/bin/bash
# 在 Mac 上连 SV1：bash connect-sv1.sh <用户名> [sv1.local 或 IP]
set -u
USER_="${1:?用法: connect-sv1.sh <用户名> [主机，默认 sv1.local]}"
HOST="${2:-sv1.local}"
ssh -i ~/.ssh/id_ed25519_sv1 -o StrictHostKeyChecking=accept-new "$USER_@$HOST"
