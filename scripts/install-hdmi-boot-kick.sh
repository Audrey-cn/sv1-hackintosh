#!/usr/bin/env bash
# Install or uninstall /Library/LaunchDaemons/com.sv1.hdmi-kick.plist
# Purpose: On Tiger Lake DDI5 (TC3) HDMI cold-plug boots where macOS adopts
# EFI GOP without calling LightUpTMDS (SV1DDI5HDMIStage2 lightUps=0), trigger
# a single 1.2s display sleep/wake as soon as WindowServer & AppleDisplay are
# ready so Complete modeset lights up the HDMI desktop automatically (~25s total).
# Does nothing on Type-C boots or when lightUps >= 1.

set -euo pipefail

PLIST="/Library/LaunchDaemons/com.sv1.hdmi-kick.plist"

if [[ "${1:-}" == "--uninstall" ]]; then
  sudo launchctl bootout system "$PLIST" 2>/dev/null || true
  sudo rm -f "$PLIST"
  echo "Removed $PLIST"
  exit 0
fi

sudo tee "$PLIST" >/dev/null <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.sv1.hdmi-kick</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/sh</string>
        <string>-c</string>
        <string>i=0; while [ $i -lt 40 ]; do if pgrep -x WindowServer >/dev/null 2>&amp;1 &amp;&amp; ioreg -rn AppleDisplay -d 1 | grep -q "AppleDisplay"; then break; fi; sleep 1; i=$((i+1)); done; sleep 1; s=$(ioreg -lw0 -d 1 | grep SV1DDI5HDMIStage2); h=$(ioreg -lw0 -d 1 | grep "TGLWEGPort5HPD\" = 1"); if [ -n "$h" ] &amp;&amp; echo "$s" | grep -q "lightUps=0"; then pmset displaysleepnow; sleep 1.2; caffeinate -u -t 2; fi</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
EOF

sudo chown root:wheel "$PLIST"
sudo chmod 644 "$PLIST"
plutil -lint "$PLIST"
echo "Installed $PLIST successfully."
