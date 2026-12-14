#!/bin/bash
# Launch a SEPARATE Chrome (own profile, no proxy) inside the VPN namespace on display :2. Refuses to start unless exit country is non-empty and not VN.
# Usage: browser_vpn.sh [url] [profile]
#   profile = tên thư mục dưới /home/box/chrome-profile/ (mặc định vpn-us = profile Muse đầu tiên). Chỉ a-z 0-9 _ - ; ví dụ muse02.
#   Cửa sổ có class box-chrome-vpn (profile mặc định) hoặc box-chrome-vpn-<profile> (profile khác).
#   DRY=1 : chỉ kiểm tra exit + in lệnh, không mở Chrome.
URL="${1:-https://ipinfo.io}"
PROFILE="${2:-vpn-us}"
[[ "$PROFILE" =~ ^[a-z0-9_-]+$ ]] || { echo "profile không hợp lệ: '$PROFILE' (chỉ a-z 0-9 _ -)"; exit 1; }
CLASS=box-chrome-vpn; [ "$PROFILE" != "vpn-us" ] && CLASS="box-chrome-vpn-$PROFILE"
CC=$(sudo ip netns exec vpnns curl -s -m 10 https://ipinfo.io/country)
{ [ -n "$CC" ] && [ "$CC" != "VN" ]; } || { echo "VPN exit is '$CC' (empty or VN) - refusing to start browser. Run /workspace/vpn/vpn_up.sh"; exit 1; }
echo "exit country: $CC | profile: $PROFILE | class: $CLASS"
[ -n "$DRY" ] && { echo "DRY=1: không mở Chrome"; exit 0; }
sudo ip netns exec vpnns sudo -u box env DISPLAY=:2 HOME=/home/box XDG_RUNTIME_DIR=/tmp/xdg-runtime-box \
  nohup /opt/google/chrome/chrome --no-sandbox --user-data-dir=/home/box/chrome-profile/$PROFILE --class=$CLASS \
  --no-first-run --no-default-browser-check --password-store=basic --disable-dev-shm-usage \
  --no-proxy-server --force-webrtc-ip-handling-policy=disable_non_proxied_udp \
  "$URL" >/tmp/chrome-vpn-$PROFILE.log 2>&1 &
echo started
