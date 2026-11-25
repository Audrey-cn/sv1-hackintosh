#!/usr/bin/env bash
# Install or uninstall /Library/LaunchDaemons/com.sv1.hdmi-kick.plist
# Purpose:
#   1. HDMI cold-plug (DDI5/TC3): when macOS adopts EFI GOP without calling
#      LightUpTMDS (SV1DDI5HDMIStage2 lightUps=0), trigger a single 1.2s
#      display sleep/wake once WindowServer & AppleDisplay are ready (~25s total).
#   2. Type-C (DDI3) rare boot-handoff link drop: if TGLWEGPort3HPD=1 and
#      TGLAUXPort4OK shows a failed/dropped DPCD 0x202 status (0x11 or 0x00),
#      trigger one 1.5s display sleep/wake (with 5s caffeinate) to retrain.
#   No-op when the active display is already cleanly lit.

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
        <string>i=0; while [ $i -lt 40 ]; do if pgrep -x WindowServer >/dev/null 2>&amp;1 &amp;&amp; ioreg -rn AppleDisplay -d 1 | grep -q "AppleDisplay"; then break; fi; sleep 1; i=$((i+1)); done; sleep 1; root=$(ioreg -lw0 -d 1); if echo "$root" | grep -q "TGLWEGPort5HPD\" = 1" &amp;&amp; echo "$root" | grep SV1DDI5HDMIStage2 | grep -q "lightUps=0"; then pmset displaysleepnow; sleep 1.2; caffeinate -u -t 5; elif echo "$root" | grep -q "TGLWEGPort3HPD\" = 1" &amp;&amp; echo "$root" | grep TGLAUXPort4OK | grep -qE "02020000[0-9a-f]{24}(0000|1100)"; then pmset displaysleepnow; sleep 1.5; caffeinate -u -t 5; fi</string>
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
