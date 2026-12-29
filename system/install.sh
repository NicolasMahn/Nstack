#!/bin/sh
# Installs the parts that need root. Safe to run again.
#   sudo system/install.sh     install
#   system/install.sh --check  succeed only when everything is installed
set -eu

here=$(cd "$(dirname "$0")" && pwd)

# Copied, not linked: root must not run a file that any agent can edit.
files() {
  echo "644 90-heat-guard-gpu.rules /etc/udev/rules.d/90-heat-guard-gpu.rules"
  echo "755 freeze-guard /usr/local/bin/freeze-guard"
  echo "644 freeze-guard.service /etc/systemd/system/freeze-guard.service"
  echo "644 freeze-guard.timer /etc/systemd/system/freeze-guard.timer"
  echo "644 wake-alarm.service /etc/systemd/system/wake-alarm.service"
  echo "755 cool-guard /usr/local/bin/cool-guard"
  echo "644 cool-guard.service /etc/systemd/system/cool-guard.service"
  echo "644 cpu-boost-off.conf /etc/tmpfiles.d/cpu-boost-off.conf"
  echo "644 50-freeze-guard.conf /etc/systemd/system.conf.d/50-freeze-guard.conf"
}

gdm=/etc/gdm/custom.conf

if [ "${1:-}" = --check ]; then
  files | while read -r _ name path; do cmp -s "$here/$name" "$path" || exit 1; done
  grep -q '^AutomaticLoginEnable=True' "$gdm"
  [ -x /usr/local/sbin/ryzenadj ]
  exit
fi

files | while read -r mode name path; do install -D -m "$mode" "$here/$name" "$path"; done

# T3 Code needs a desktop. lock-after-autologin.service locks it right away.
if ! grep -q '^AutomaticLoginEnable=True' "$gdm"; then
  cp -p "$gdm" "$gdm.bak-$(date +%F)"
  sed -i "/^\[daemon\]/a AutomaticLoginEnable=True\nAutomaticLogin=$SUDO_USER" "$gdm"
fi

restorecon -F /usr/local/bin/freeze-guard /usr/local/bin/cool-guard /etc/systemd/system/cool-guard.service /etc/systemd/system/freeze-guard.* /etc/systemd/system/wake-alarm.service /etc/systemd/system.conf.d/* /etc/tmpfiles.d/cpu-boost-off.conf "$gdm"
systemd-tmpfiles --create /etc/tmpfiles.d/cpu-boost-off.conf
systemctl daemon-reexec
systemctl enable --now freeze-guard.timer wake-alarm.service

# Last, because it needs the network and a compiler, and the rest works without it.
"$here/install-cooling.sh"
systemctl enable cool-guard.service
systemctl restart cool-guard.service  # a running one keeps its old limit
