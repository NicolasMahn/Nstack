#!/bin/sh
# Builds what cool-guard needs: the fan driver of this board (Sixunited AXB35), the
# ryzen_smu driver, and ryzenadj. DKMS builds the drivers again for each new kernel.
# Each source is pinned to a commit that was read before it was allowed to run as root.
#   sudo system/install-cooling.sh
set -eu

kernel=$(uname -r)
if [ ! -d "/usr/src/kernels/$kernel" ]; then
  # Fedora's mirrors keep only the newest kernel-devel. Its build archive keeps them all.
  version=${kernel%%-*} release=${kernel#*-} arch=${kernel##*.}
  dnf -y install "kernel-devel-$kernel" ||
    dnf -y install "https://kojipkgs.fedoraproject.org/packages/kernel/$version/${release%.*}/$arch/kernel-devel-$kernel.rpm"
fi
dnf -y install dkms gcc gcc-c++ make cmake git pciutils-devel elfutils-libelf-devel kernel-devel

fetch() { # repository, commit, directory
  [ "$(git -C "$3" rev-parse HEAD 2>/dev/null)" = "$2" ] && return
  rm -rf "$3"
  git init -q "$3"
  git -C "$3" fetch -q --depth 1 "https://github.com/$1" "$2"
  git -C "$3" checkout -q FETCH_HEAD
}

driver() { # module, version, repository, commit, make arguments
  src=/usr/src/$1-$2
  fetch "$3" "$4" "$src"
  cat > "$src/dkms.conf" <<EOF
PACKAGE_NAME="$1"
PACKAGE_VERSION="$2"
BUILT_MODULE_NAME[0]="$1"
DEST_MODULE_LOCATION[0]="/extra"
MAKE[0]="make $5"
CLEAN="true"
AUTOINSTALL="yes"
EOF
  dkms status "$1/$2" | grep -q . || dkms add "$1/$2"
  dkms install "$1/$2" -k "$kernel"
}

driver ec_su_axb35 f62c2c2 cmetz/ec-su_axb35-linux f62c2c228959a08683273a26ef3afd8991e69f6d \
  'KERNEL_BUILD=/usr/src/kernels/$kernelver'
driver ryzen_smu 0.1.7 amkillam/ryzen_smu d2983668300dd2a598e5a7dc40e71ce0678cc270 'TARGET=$kernelver'

fetch FlyGoat/RyzenAdj 44438e1ba2bd5882b7ce68b6d2cfae9599fcf2b8 /usr/src/ryzenadj
cmake -S /usr/src/ryzenadj -B /usr/src/ryzenadj/build -DCMAKE_BUILD_TYPE=Release > /dev/null
cmake --build /usr/src/ryzenadj/build -j4
install -m 755 /usr/src/ryzenadj/build/ryzenadj /usr/local/sbin/ryzenadj
