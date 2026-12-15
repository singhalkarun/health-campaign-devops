#!/bin/bash
# Creates the Android container (redroid) without the init.rc line that clears kernel.modprobe.
# kernel.modprobe is one setting for the whole VM. If it is empty, the kernel cannot load modules on demand,
# and kube-proxy can fail at the next start of the VM (this occurred on 15 Dec 2026).
# Before you run this script, remove or rename the old container. The Android data stays in ~/redroid/data.
set -euo pipefail
IMAGE=redroid/redroid:13.0.0-latest
DIR="$HOME/redroid"
RC=/system/etc/init/hw/init.rc

# Get init.rc from the image, and remove the line.
tmp=$(mktemp -d)
cid=$(docker create "$IMAGE")
trap 'docker rm "$cid" >/dev/null; rm -rf "$tmp"' EXIT
docker cp "$cid:$RC" "$tmp/init.rc"
sed -i '\#^[[:space:]]*write /proc/sys/kernel/modprobe#d' "$tmp/init.rc"
if [ ! -s "$tmp/init.rc" ] || grep -q '^[^#]*/proc/sys/kernel/modprobe' "$tmp/init.rc"; then
  echo "ERROR: init.rc is empty or it still changes kernel.modprobe. The container was not created." >&2
  exit 1
fi
# Android ignores an init file that other users can write.
sudo install -o root -g root -m 644 "$tmp/init.rc" "$DIR/init.rc"

docker run -d --name redroid --restart unless-stopped --privileged \
  -v "$DIR/data:/data" -v "$DIR/init.rc:$RC:ro" \
  -p 127.0.0.1:5555:5555 "$IMAGE" \
  androidboot.redroid_width=720 androidboot.redroid_height=1280 androidboot.redroid_dpi=320 \
  androidboot.redroid_gpu_mode=guest androidboot.redroid_wifi=1
