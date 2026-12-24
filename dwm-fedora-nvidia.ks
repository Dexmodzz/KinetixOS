# Fedora mutable installer profile for KinetixOS with RPM Fusion NVIDIA drivers.
#
# Build an installer ISO with:
# scripts/build-dwm-fedora-installer-iso.sh --variant nvidia
# The local checkout is available at /run/install/repo/kinetixos during install.
# Drive selection, erasure confirmation, locale, keyboard layout, timezone,
# root password, and user creation remain in the Anaconda UI. The host name
# defaults to KinetixOS and can be changed there too.

network --bootproto=dhcp --activate --hostname=KinetixOS

# Use regular partitions with /home inside the root filesystem. Anaconda
# supplies firmware-specific boot partitions. The ISO builder sets uncapped
# layout defaults through product.img. Leave partitioning commands out so
# installation still requires the user to review and confirm selected disks.

firstboot --disable
selinux --disabled

url --metalink="https://mirrors.fedoraproject.org/metalink?repo=fedora-$releasever&arch=$basearch"
repo --name="updates" --metalink="https://mirrors.fedoraproject.org/metalink?repo=updates-released-f$releasever&arch=$basearch"
repo --name="fedora-cisco-openh264" --metalink="https://mirrors.fedoraproject.org/metalink?repo=fedora-cisco-openh264-$releasever&arch=$basearch"
repo --name="rpmfusion-free" --metalink="https://mirrors.rpmfusion.org/metalink?repo=free-fedora-$releasever&arch=$basearch" --install
repo --name="rpmfusion-free-updates" --metalink="https://mirrors.rpmfusion.org/metalink?repo=free-fedora-updates-released-$releasever&arch=$basearch" --install
repo --name="rpmfusion-free-tainted" --metalink="https://mirrors.rpmfusion.org/metalink?repo=free-fedora-tainted-$releasever&arch=$basearch" --install
repo --name="rpmfusion-nonfree" --metalink="https://mirrors.rpmfusion.org/metalink?repo=nonfree-fedora-$releasever&arch=$basearch" --install
repo --name="rpmfusion-nonfree-updates" --metalink="https://mirrors.rpmfusion.org/metalink?repo=nonfree-fedora-updates-released-$releasever&arch=$basearch" --install
repo --name="rpmfusion-nonfree-tainted" --metalink="https://mirrors.rpmfusion.org/metalink?repo=nonfree-fedora-tainted-$releasever&arch=$basearch" --install
repo --name="brave-browser" --baseurl="https://brave-browser-rpm-release.s3.brave.com/$basearch" --install
repo --name="mwt-packages" --baseurl="https://mirror.mwt.me/shiftkey-desktop/rpm" --install

bootloader --location=mbr --append="rd.driver.blacklist=nouveau modprobe.blacklist=nouveau nvidia-drm.modeset=1"
services --enabled=NetworkManager,systemd-timesyncd

%pre --interpreter=/bin/sh --erroronfail
# Ask the KinetixOS install questions on a local console before Anaconda's UI.
# There is no timeout: installation waits until someone answers. The gaming
# packages are installed only when the user answers yes.
answers=/tmp/kinetixos-install-answers
gaming_packages=/tmp/kinetixos-gaming-packages
questions=/run/install/repo/kinetixos/scripts/image/iso-questions.sh
: >"$gaming_packages" || exit 1
if [ ! -r "$questions" ]; then
	echo "KinetixOS install questions are missing: $questions" >&2
	exit 1
fi
sh "$questions" ask "$answers" || exit 1
gaming=$(sh "$questions" gaming "$answers") || exit 1
if [ "$gaming" = yes ]; then
	case "$(uname -m)" in
	x86_64)
		cat >"$gaming_packages" <<'EOF' || exit 1
steam
gamescope
gamemode.x86_64
gamemode.i686
mangohud.x86_64
mangohud.i686
EOF
		;;
	esac
fi
%end

%packages
# Dedicated images use timesyncd; existing-system installs preserve providers.
-chrony
systemd-udev
@core
@base-x
sudo
git
curl
unzip
util-linux
make
gcc
pkgconf-pkg-config
libX11-devel
libXft-devel
libXinerama-devel
libXrender-devel
imlib2-devel
libxcb-devel
xcb-util-devel
freetype-devel
fontconfig-devel
xorg-x11-server-Xorg
xorg-x11-xinit
xrandr
xset
xsetroot
xinput
setxkbmap
xkbset
dbus-x11
procps-ng
psmisc
xclip
xdotool
xprop
xdg-utils
celluloid
mpv
sxiv
desktop-file-utils
brave-origin
flatpak
%include /tmp/kinetixos-gaming-packages
quickshell
bubblewrap
libseccomp
PackageKit
PackageKit-glib
python3
python3-gobject
python3-rpm
python3-libdnf5
fastfetch
accountsservice
cups
system-config-printer
lxqt-admin
dnfdragora
lightdm
slick-greeter
alacritty
kitty
picom
xsettingsd
feh
maim
dex-autostart
mate-polkit
alsa-utils
brightnessctl
dbus-tools
inotify-tools
pulseaudio-utils
jq
pipewire
pipewire-pulseaudio
wireplumber
pavucontrol
bluez
blueman
playerctl
upower
power-profiles-daemon
libnotify
light-locker
xorg-x11-drv-libinput
dconf
adwaita-icon-theme
papirus-icon-theme
arc-theme
adw-gtk3-theme
yaru-gtk3-theme
yaru-gtk4-theme
bluebird-gtk3-theme
qt6ct
qt5ct
google-noto-color-emoji-fonts
google-noto-sans-mono-fonts
NetworkManager
NetworkManager-wifi
wpa_supplicant
wireless-regdb
iwlwifi-mvm-firmware
iwlwifi-mld-firmware
iwlwifi-dvm-firmware
iwlegacy-firmware
nm-connection-editor
rsync
Thunar
gvfs
gvfs-smb
tumbler
thunar-archive-plugin
file-roller
xdg-user-dirs
xdg-desktop-portal-gtk
gnome-keyring
gnome-keyring-pam
kernel-devel
kernel-headers
perl
elfutils-libelf-devel
akmod-nvidia
xorg-x11-drv-nvidia
xorg-x11-drv-nvidia-cuda
nvidia-settings
%end

%post --nochroot --erroronfail --log=/mnt/sysimage/root/kinetixos-copy.log
set -eu

install -d -m 0755 /mnt/sysimage/opt
rm -rf /mnt/sysimage/opt/kinetixos
cp -a /run/install/repo/kinetixos /mnt/sysimage/opt/kinetixos
install -m 0600 /tmp/kinetixos-install-answers /mnt/sysimage/root/kinetixos-install-answers
%end

%post --erroronfail --log=/root/kinetixos-kickstart.log
set -eu

repo_dir=/opt/kinetixos
install_sudoers=/etc/sudoers.d/90-kinetixos-install
# Never leave installer-only authorization behind after a failed setup.
trap 'rm -f "$install_sudoers"' EXIT
trap 'exit 1' HUP INT TERM
target_user=$(
	awk -F: '$3 >= 1000 && $3 < 60000 && $6 ~ "^/home/" && $7 !~ /(nologin|false)$/ { print $1; exit }' /etc/passwd
)

if [ -z "$target_user" ]; then
	echo "No installer-created regular user was found. Create a regular user in Anaconda before starting installation." >&2
	exit 1
fi

for repo_key in \
	https://raw.githubusercontent.com/rpmfusion/rpmfusion-free-release/master/RPM-GPG-KEY-rpmfusion-free-fedora-2020 \
	https://raw.githubusercontent.com/rpmfusion/rpmfusion-nonfree-release/master/RPM-GPG-KEY-rpmfusion-nonfree-fedora-2020 \
	https://brave-browser-rpm-release.s3.brave.com/brave-core.asc \
	https://mirror.mwt.me/shiftkey-desktop/gpgkey; do
	rpm --import "$repo_key" || echo "Could not import repository key: $repo_key" >&2
done

target_home=$(getent passwd "$target_user" | cut -d: -f6)
target_group=$(id -gn "$target_user")
target_repo_dir="$target_home/.local/share/kinetixos"

for xdg_dir in \
	"$target_home/.local" \
	"$target_home/.local/share" \
	"$target_home/.config"; do
	if [ -e "$xdg_dir" ] || [ -L "$xdg_dir" ]; then
		if [ ! -d "$xdg_dir" ]; then
			echo "User XDG path exists but is not a directory: $xdg_dir" >&2
			exit 1
		fi
		continue
	fi
	install -d -o "$target_user" -g "$target_group" -m 0755 "$xdg_dir"
done
rm -rf "$target_repo_dir"
cp -a "$repo_dir" "$target_repo_dir"
chown -R "$target_user:$target_group" "$target_repo_dir"

# Validated answers from %pre; refresh rate 60 and cursor warp off are fixed.
install_env=$(sh "$repo_dir/scripts/image/iso-questions.sh" env /root/kinetixos-install-answers)

install -m 0440 /dev/null "$install_sudoers"
printf '%s ALL=(ALL) NOPASSWD: ALL\n' "$target_user" > "$install_sudoers"

# The complete desktop needs the recommended profile's verified Meslo font
# and Gear Lever setup. Do not query the installer's host AccountsService from
# this target chroot: it cannot resolve the newly created target user. This
# private provisioning bus does not change the installed session's policy.
su - "$target_user" -c "cd \"\$HOME/.local/share/kinetixos\" && $install_env dbus-run-session -- sh -c 'export DBUS_SYSTEM_BUS_ADDRESS=\$DBUS_SESSION_BUS_ADDRESS; exec ./install.sh --non-interactive --profile recommended'"
rm -f /root/kinetixos-install-answers

# Create the localized XDG user folders now, as install.sh does for the full
# profile. The Thunar side pane seeder runs once at first login and bookmarks
# only folders that already exist.
su - "$target_user" -c 'xdg-user-dirs-update' ||
	echo "XDG user folder setup failed; Thunar bookmarks may be missing." >&2

# Installer ISOs always seed the default wallpaper set for the new user. A
# failed download leaves a plain background but must not abort installation.
su - "$target_user" -c 'mkdir -p "$HOME/Pictures" && { [ -d "$HOME/Pictures/backgrounds" ] || git clone --depth 1 https://github.com/Dexmodzz/my-background.git "$HOME/Pictures/backgrounds"; }' ||
	echo "Wallpaper download failed; add images to ~/Pictures/backgrounds." >&2

if getent group gamemode >/dev/null 2>&1; then
	usermod -aG gamemode "$target_user"
fi

install -d -m 0755 /etc/modprobe.d
printf '%s\n' 'options nvidia-drm modeset=1 fbdev=1' >/etc/modprobe.d/nvidia-drm.conf
# Load nvidia-drm before LightDM starts Xorg to avoid a black login screen.
install -Dm644 "$repo_dir/config/systemd/lightdm-nvidia.conf" \
	/etc/systemd/system/lightdm.service.d/10-kinetixos-nvidia.conf
if command -v dracut >/dev/null 2>&1; then
	dracut -f --regenerate-all
fi
if systemctl list-unit-files nvidia-persistenced.service >/dev/null 2>&1; then
	systemctl enable nvidia-persistenced.service
fi

find /usr/share/xsessions -mindepth 1 -maxdepth 1 -type f ! -name dwm.desktop -delete 2>/dev/null || true
find /usr/share/wayland-sessions -mindepth 1 -maxdepth 1 -type f -delete 2>/dev/null || true
systemctl disable initial-setup.service initial-setup-graphical.service 2>/dev/null || true
rm -f "$install_sudoers"
rm -rf "$repo_dir"
if ! systemctl list-unit-files lightdm.service >/dev/null 2>&1; then
	echo "LightDM service was not installed." >&2
	exit 1
fi
systemctl enable power-profiles-daemon.service
systemctl enable lightdm.service
systemctl set-default graphical.target
# Arm only fresh image installations, never existing-system source updates.
install -d -m 0755 /var/lib/kinetixos/initial-update
printf '{ "variant": "nvidia", "schema": 1 }\n' > /var/lib/kinetixos/initial-update/pending.json
%end
