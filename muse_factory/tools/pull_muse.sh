#!/bin/bash
# Kéo kết quả từ repo công khai "muse", kiểm manifest, chép vào brain2 (chưa push nếu không có --push).
# Bản cài trên box: /home/box/muse_factory/pull_muse.sh  (symlink/gọi file này)
D="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
exec python3 "$D/pull_muse.py" "$@"
