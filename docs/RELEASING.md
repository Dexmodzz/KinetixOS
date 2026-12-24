# Release Checklist

Release artifacts are generated from the release build configuration. Do not
use `make native` for published binaries.

1. Update `VERSION` in `config.mk` and move the applicable `CHANGELOG.md`
   entries from Unreleased into that version.
2. Commit and push the release source. The helper refuses dirty worktrees,
   version mismatches, and commits that are unavailable on GitHub.
3. Run `scripts/run-tests`.
4. Run `scripts/run-tests make check-xvfb-runtime check-monitor-tags` in isolated X11.
5. Run `scripts/run-tests make check-fedora-packages` on Fedora 45 and repeat compatibility checks on Fedora 44.
6. Run `scripts/run-tests make check-quickshell-qml check-quickshell-health-xvfb
   check-quickshell-settings-xvfb` when QML changed.
7. Run `npm --prefix docs ci` and `npm --prefix docs run build` when published
   documentation changed.
8. Run `scripts/run-tests make release-check` and confirm the artifact is named
   `release/kinetixos-VERSION.tar.gz`.
9. Record the tested Fedora release, architectures, X11 environments, and
   SHA-256 checksum in the release notes. List only what was tested and
   confirmed: no "Not tested" section or variant, and no failed or skipped
   tests. Omit empty sections. Keep gaps in the pull request and the validation
   record, and check the file with `scripts/kinetixos-release --check-notes FILE`.
10. Tag the release only after all applicable `SPEC.md` acceptance criteria
    and required GitHub checks pass.

`scripts/run-tests` creates an isolated directory below
`${DWM_TEST_TMP_ROOT:-$HOME/tmp}` and removes it on success, failure, or
interruption. Store
disposable VM disks and installer logs under a separately named directory in
that same root, then delete that exact directory after qualification. Do not
use `/tmp` for ISO or VM qualification.

To create the GitHub release and bump to the next minor development version:

```sh
scripts/kinetixos-release --version v0.6.1 --iso ~/Downloads/kinetixos.iso --notes RELEASE_NOTES.md
```

The helper refuses to publish when the `--notes` file has a "Not tested" heading
or a similar one, or says that something is untested. Run the same check alone,
for example before `gh release edit`:

```sh
scripts/kinetixos-release --check-notes RELEASE_NOTES.md
```

After publishing `v0.6.1`, the script updates `config.mk` to `VERSION = 0.7.0`
unless `--no-bump` is provided.

The helper validates and hashes local artifacts before it creates a remote tag
or release. `--version` confirms the version already committed in `config.mk`;
it does not rewrite release source. The supplied ISO is preserved and staged as
`release/kinetixos-VERSION.iso` before upload. Add `--iso-variant nvidia` to
stage `release/kinetixos-VERSION-nvidia.iso` for the NVIDIA image. The variant
option names the asset; it does not inspect or change the image contents.
When adding the other variant to an existing release, the helper downloads and
hashes the retained remote ISO as well, so the shared manifest covers both
variants even from a fresh checkout. It aborts if that download fails; local
old images or checksum manifests are not used as substitutes.
The release checksum file uses these downloadable basenames and can be checked
with `sha256sum --ignore-missing -c kinetixos-VERSION-SHA256SUMS` beside the
assets. Confirm that the manifest contains the intended ISO basename and that
the command reports `OK` for that ISO. `--dry-run` prints the copy, hashing and upload commands without writing
artifacts or contacting GitHub.

`make release-check` builds the archive twice and verifies identical bytes,
the generated desktop-session path, required archive entries, and the absence
of `config.h` and object files.

## Fedora installer ISOs

For the compressed filesystem build and offline qualification workflow, see
[COMPRESSED-IMAGES.md](COMPRESSED-IMAGES.md). Build success alone does not
qualify installation or first boot.

The Phase 7 development candidates passed standard BIOS/UEFI and NVIDIA-variant
UEFI installation with virtual graphics. QEMU S3 resume failed and remains
unqualified. Physical NVIDIA acceleration, multi-monitor/hotplug, radios, audio
and laptop power/suspend were not tested. Keep these limitations in the
validation record, not in the public release notes; NVIDIA services failing
without a physical GPU are not driver validation.
Use the tested [source backup/update/recovery procedure](src/content/install.md#source-updates-and-recovery)
for existing-system migration. Rebuild and identify authorized tagged artifacts
separately from the development images in the evidence record.

Before building, download the Fedora signing certificates, signed checksum
manifest and netinst ISO from the official Fedora Server download page. Verify
the signing fingerprint against https://fedoraproject.org/security/ and verify
the signature before using the checksum. For the current x86_64 base:

```sh
mkdir -p "$HOME/tmp/dwm-release"
(
cd "$HOME/tmp/dwm-release"
curl -fLO https://fedoraproject.org/fedora.gpg
curl -fLO https://dl.fedoraproject.org/pub/fedora/linux/releases/45/Server/x86_64/iso/Fedora-Server-45-1.4-x86_64-CHECKSUM
curl -fLO https://dl.fedoraproject.org/pub/fedora/linux/releases/45/Server/x86_64/iso/Fedora-Server-netinst-x86_64-45-1.4.iso
gpg --show-keys --with-fingerprint ./fedora.gpg
gpgv --keyring ./fedora.gpg --output Fedora-Server-45.verified-checksums Fedora-Server-45-1.4-x86_64-CHECKSUM
# Continue only after gpgv succeeds and its signer matches Fedora 45.
sha256sum -c --ignore-missing Fedora-Server-45.verified-checksums
)
```

The Fedora 45 fingerprint is
`4F50A6114CD5C6976A7F1179655A4B02F577861E`; the current netinst SHA-256 is
`a1e916f139a05955b943cf183b020780cca9c399b02b8f5ec4354c9e5c1dff1a`.
Run downloads and builds in a dedicated directory under `$HOME/tmp`, and set
`TMPDIR` to a staging subdirectory there when invoking the builder.

Build from a clean source checkout without local dependency directories or
generated site files: the builder embeds the checkout payload. It patches both
UEFI and BIOS GRUB menus with the selected Kickstart and variant arguments,
including the GRUB menu inside the FAT EFI System Partition used by USB boot.
The builder uses `mcopy` from `mtools` to update that partition and `cmp` from
`diffutils` to check its contents. It preserves the shared GPT/El Torito boot
layout while replacing the EFI image with the patched copy, and explicitly
points the UEFI El Torito entry at that partition. Unsupported boot layouts
fail clearly.

The builder uses `implantisomd5` and `checkisomd5` from `isomd5sum` after
rewriting the ISO so Fedora's "Test this media & install" entry can
verify it. It replaces the output path only after verification passes. This
embedded checksum detects media corruption; it does not authenticate an image.
Record a separate SHA-256 of each finished artifact and test the default
media-check entry in the VM. Compressed images default to the normal entry 0;
qualify both that path and the optional media check. Network factory images
retain Fedora's original menu default.

Install the Fedora image-build tools from the shared capability map:

```bash
source scripts/dwm-packages.sh
mapfile -t image_packages < <(dwm_packages fedora image-build)
sudo dnf install "${image_packages[@]}"
```

The builder embeds the dark Anaconda branding as `/images/product.img`. It also
carries `91-dwm-software.conf`, which hides the installation source and software
selection screens, and the `org_kinetixos_installer` add-on, which keeps the
installation blocked until the repositories and packages are ready. The add-on
subclasses an Anaconda screen: check it in a VM whenever the base ISO changes.
Text mode (`inst.text`) is not covered and still lists software selection.
Pass `--version 0.7.1` (or `--version v0.7.1`) to either build command below
to render that sidebar badge in a temporary staging tree. Omitting the option
uses the checked-in v0.7.0 badge. Versioned builds do not modify the checkout.
The generator uses Pillow and Fontconfig to locate the installed Noto fonts.

For a standalone badge, run:

```sh
scripts/generate-sidebar-logo.py --version 0.7.1 --output sidebar-logo-v0.7.1.png
```

Build the regular Fedora installer ISO from a Fedora netinst ISO:

```sh
scripts/build-dwm-fedora-installer-iso.sh \
  --input "$HOME/tmp/dwm-release/Fedora-Server-netinst-x86_64-45-1.4.iso" \
  --output release/kinetixos.iso
```

Build the NVIDIA installer ISO:

```sh
scripts/build-dwm-fedora-installer-iso.sh \
  --input "$HOME/tmp/dwm-release/Fedora-Server-netinst-x86_64-45-1.4.iso" \
  --output release/kinetixos-nvidia.iso \
  --variant nvidia
```

Both Kickstart profiles share the Fedora, RPM Fusion, Brave, and MWT repository
declarations used by this project. On x86_64, both install the gaming
packages, with Gamescope from the official Fedora repositories, only when the
user answers yes to the gaming question before Anaconda starts; other
architectures omit those x86-only gaming packages. The ISO builder selects the matching standard or
NVIDIA profile. The NVIDIA profile additionally installs RPM Fusion NVIDIA
driver packages, blacklists Nouveau, and sets NVIDIA DRM modesetting for first
boot.

Install the standard image in a KVM virtual machine before release. Complete
Anaconda, reboot from the installed virtual disk, and verify LightDM, dwm, and
the managed Quickshell shell. Record the source ISO checksum, firmware mode,
architecture, package-resolution result, first-boot result, and untested
hardware in the validation record. A container can validate package availability
and ISO contents, but it cannot replace the required boot and first-session VM qualification.

## Versioned release downloads

GitHub release ISO assets include the release version in the filename, so saved
images from different releases remain distinguishable. For example, the helper
uploads `kinetixos-1.4.0.iso` for a standard image, or
`kinetixos-1.4.0-nvidia.iso` with `--iso-variant nvidia`, even when the supplied
local image has a legacy unversioned name. Download these assets from the
corresponding GitHub release when retaining a particular release locally.
Existing historical release assets are not renamed by this change.

## Stable download names

Publish the standard and NVIDIA images at `iso/kinetixos.iso` and
`iso/kinetixos-nvidia.iso`, with matching `iso/SHA256SUMS`,
`iso/BUILD-MANIFEST.json` and `iso/BUILD-NOTES.md`. Keep versions, sizes, hashes
and qualification evidence in the manifest and build notes instead of renaming
the public URLs. These stable mirror names are separate from the versioned
GitHub release assets; publishing them remains a separate hosting operation.
The checksum entries must use these same universal filenames.

Stage and verify both replacement images before updating the canonical objects.
Verify complete public downloads against SHA-256 and test byte-range requests
before deleting superseded ISOs. Refresh or purge cached canonical objects so
clients receive matching images and metadata. Use short cache lifetimes for
these mutable URLs; users must restart partial downloads after a build changes.

## Wi-Fi release gate

Keep the factory `wifi-packages.txt` inventory with the qualification evidence
and verify every package listed by `scripts/dwm-packages.sh fedora wifi` with
`rpm -q` in each installed VM. Check the NetworkManager Wi-Fi
plugin, its shared libraries, `/usr/lib/firmware/regulatory.db` and the Intel
Bluetooth firmware (`/usr/lib/firmware/intel/ibt-*`). A virtual Ethernet
DHCP test does not prove radio association. Fedora 44 compatibility uses the retained test runner
(`DWM_TEST_FEDORA_RELEASE=44 scripts/run-tests-podman`); separate new Fedora 44
release ISOs are not required.

Images use Thunar as the default file manager and never enable a COPR.
Existing user preferences are preserved.
