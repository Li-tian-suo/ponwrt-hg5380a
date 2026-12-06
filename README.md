# PonWrt

English | [简体中文](README_zh.md)

PonWrt is based on [ImmortalWrt](https://github.com/immortalwrt/immortalwrt) and adds support for Airoha AN7581 and AN7583 PON devices.

> **This fork — `Li-tian-suo/ponwrt-hg5380a`, branch `Ponwrt-5380A`** — tracks
> [pbs05/ponwrt](https://github.com/pbs05/ponwrt) and additionally targets the
> FiberHome **HG5580A / HG5380A** (AN7583), together with the PON bring-up
> fixes needed to make them dial and **working NPU hardware flow offload**.
> Measured optical and throughput numbers and the NPU details are documented
> [below](#fiberhome-hg5580a--hg5380a-an7583).

## ⚠️ Disclaimer

PonWrt is an open-source firmware project intended for research and development.

Flashing firmware or modifying PON-related settings involves risks and may result in boot failure, loss of configuration or device-specific data, or failure to register with the PON network. Please back up the original firmware and device data before making any changes.

Users are responsible for ensuring that their use complies with applicable laws, regulations, and network operator requirements. Do not use this project for unauthorized network access, impersonating or cloning another device's identity, or interfering with operator networks.

The authors and contributors are not responsible for device damage, network service disruption, or other consequences resulting from flashing, configuring, or using this project.

## Supported devices

| SoC | Device | Profile | Stock calibration / identity data |
| --- | --- | --- | --- |
| AN7581 | FiberHome HG5382A | `fiberhome_hg5382a` | `factory` |
| AN7581 | FiberHome HG5585F CT | `fiberhome_hg5585f-ct` | `factory` |
| AN7581 | FiberHome HG5585F CU | `fiberhome_hg5585f-cu` | `factory` |
| AN7581 | Gemtek XG2010G | `gemtek_xg2010g` | `dsd` |
| AN7581 | Nokia XG-040G-MD UBI | `nokia_xg-040g-md-ubi` | `bosa`, `ri` |
| AN7581 | Nokia XG-040G-TF UBI | `nokia_xg-040g-tf-ubi` | `bosa`, `ri` |
| AN7581 | UnionMan UNG00A | `unionman_ung00a` | `reservearea` |
| AN7581 | ZNXT ZN504XG-D | `znxt_zn504xg-d` | `reservearea` |
| AN7581 | ZNXT ZN515XG-D | `znxt_zn515xg-d` | `reservearea` |
| AN7581 | H3C HM2004-DU | `h3c_hm2004-du` | `factory` |
| AN7583 | Nokia XG-040G-MF | `nokia_xg-040g-mf`, `nokia_xg-040g-mf-ubi` | `bosa`, `ri` |
| AN7583 | FiberHome HG5580A | `fiberhome_hg5580a`, `fiberhome_hg5580a-ubi` | `bosa`, `ri` |
| AN7583 | FiberHome HG5380A | `fiberhome_hg5380a`, `fiberhome_hg5380a-ubi` | `bosa`, `ri` |

## FiberHome HG5580A / HG5380A (AN7583)

> **HG5380A CI default: UBI only.** All three profiles (minimal/full/custom) in `build-hg5380a.yml` now select the shared `fiberhome_hg5580a-ubi` device. Download the `hg5380a-ubi-*` artifact and use its `*-ubi-squashfs-sysupgrade.itb` only on an already initialized compatible UBI installation. The `*-ubi-initramfs-recovery.itb` is for the recovery boot path. Old HG5380A BIN artifacts are stock-layout builds, not UBI upgrades. Do not rename or force-flash them. Existing bootloader and factory/identity/calibration data are not part of these CI builds.


Both units are the same AN7583 design with a different optical front end and
2.5G PHY, and the image is shared, so one build flashes either board.

| | HG5580A | HG5380A |
| --- | --- | --- |
| SoC | Airoha AN7583, 2× ARM Cortex-A53 | same |
| Optical front end | UX3363 paged BOSA (i2c 0x51) | EN7572 |
| 2.5G PHY | Motorcomm YT8821 | Airoha EN8811H |
| NAND | FORESEE F35SQB002G (raw ID `0x52 0x52`) | same |
| Boot | vendor U-Boot; UBI with `fip`, `ubootenv`, `bosa`, `ri`, `fit` | same |
| Calibration / identity | `bosa`, `ri` volumes | same |
| Image | `ponwrt-...hg5580a-ubi-squashfs-sysupgrade.itb` (also boots the HG5380A) | same |

Supported line modes are XG-PON and 10G-EPON (10G/1G); the front end rejects
every other mode with `-EOPNOTSUPP`.

### Measured: optical link (XG-PON, ZTEG OLT)

| Metric | Value |
| --- | --- |
| ONU state | `O5`, ONU-ID 170, `xgtc_sync: in-sync` |
| CTC LOID authentication | `status = 1` (accepted) |
| RX optical power | −14.7 dBm |
| TX optical power | 3.4 – 3.5 dBm |
| TX bias current | 17.7 – 18.2 mA |
| BOSA temperature | 50.9 – 52.5 °C |
| BOSA supply | 3.26 V |
| PCS profile | `xgpon`, `phy_ready: 1`, `rx_active: 1` |
| Data path | `configured: 1`, 4 entries — VLAN 41 (WAN), 45, 46, 50 (multicast) |
| Calibration | `ready`; the `bosa` volume survives sysupgrade |
| PPPoE | dials, 0 % packet loss, public egress works |

EPON was **not** validated against an EPON OLT — only the XG-PON path was
tested end to end. Note also that switching a *running* line from EPON back to
XG-PON wedges this hardware (the PCS register window stops answering, no poll
timeout can recover it and only the watchdog reset brings the box back), so a
line-mode change is applied through a reboot.

### Measured: throughput

| Path | Result |
| --- | --- |
| LAN, 2.5G port, 8 parallel streams | **2454 Mbit/s** (line rate) |
| LAN, 4 streams / single stream | 1198 / 628 – 820 Mbit/s |
| WAN over PPPoE, gigabit plan (NPU off) | ≈ 600 Mbit/s, 84 – 89 % of the 2 cores |
| WAN over PPPoE (NPU on) | **96 – 97 % CPU idle** at ≈ 400 Mbit/s forwarded |
| Latency / loss to 223.5.5.5 | 15 – 16 ms, 0 % |
| Cold boot to a working WAN | ≈ 30 s |

The LAN side is not the bottleneck — switch and PHY saturate 2.5G. The old
600 Mbit/s WAN ceiling was software forwarding; enabling the NPU removes it, see
the next section.

### The NPU now works: hardware flow offload is on

The AN7583 has a hardware forwarding engine (NPU/PPE). This branch **enables it**,
so forwarding no longer runs on the two Cortex-A53 cores — which is exactly what
used to cap a gigabit line at about 600 Mbit/s.

Getting there uncovered a well-hidden bug. The board DTS said
`status = "disabled"`, but **turning the node on is not enough: the vendor NPU
firmware resets the whole SoC.**

The vendor blob `an7583_npu_rv32.bin` reads the chip id, looks it up in a
package capability table, and on a miss writes `0x1FB00040 = 0x80000001`. This
board reports:

```
id=0x00100000  fam=16  variant=0x02019083  rev=19
```

The table covers fam 16 rev 0–13, 16, 18, 21, 22 and 28 — **rev 19 is missing**.

The failure is extremely misleading: the kernel boots all the way to
`init: - preinit -` (about 3.5 s) and *then* resets, with no oops and no kernel
message at all. The reset is issued by the firmware itself, so the kernel cannot
intercept it and nothing shows up in `dmesg`. That is why this was mistaken for a
driver or watchdog problem for so long.

Both boards now load a **ClankerNPU** build with `rev 19` added to its capability
table. Measured:

| Metric | Before | After |
| --- | --- | --- |
| Forwarding ceiling | ≈ 600 Mbit/s (CPUs above 85%) | no longer CPU-bound |
| CPU idle at ≈ 400 Mbit/s | — | **96 – 97 %** |
| `/proc/net/nf_conntrack` | no `[HW_OFFLOAD]` | **`[HW_OFFLOAD]`** |
| `/sys/kernel/debug/ppe/config` | `npu_attached: 0` | **`npu_attached: 1`** |
| `dmesg \| grep -c "cannot find device node npu"` | 1724 | **0** |
| D-state tasks under new flows | 63, loadavg up to 124 | **0, loadavg 0.0x** |

On the serial console a healthy NPU looks like this (the firmware prints straight
to the host `ttyS0` at 115200):

```
[C0]  bite my shiny metal NPU
[C0]NPU cluster 20220707: cores enabled ff, running 3f     <- 6 harts running
```

> **Credit**
>
> The NPU firmware is **not ours**. It comes from the **ClankerNPU** project, a
> bare-metal firmware for the AN7552 / AN7581 / AN7583 NPU, and the credit
> belongs to its authors:
>
> * original: [ClankerConstruction/ClankerNPU](https://github.com/ClankerConstruction/ClankerNPU) — by **ClankerConstruction**
> * fork: [Sirherobrine23/ClankerNPU](https://github.com/Sirherobrine23/ClankerNPU) — by **Sirherobrine23** (Matheus Sampaio Queiroga)
>
> **Many thanks to ClankerConstruction and Sirherobrine23.** Our delta over their
> tree is small: one capability-table entry for `rev 19` plus two debug-time
> build options.
>
> ⚠️ Neither repository has a LICENSE file, so this blob is
> "build it yourself, use it yourself" material — **do not redistribute it as a
> generic firmware**; ask the authors first. Full provenance, patches and
> reproduction steps: [docs/clanker-npu-firmware.md](docs/clanker-npu-firmware.md).

With the NPU up, hardware flow offload (`flow_offloading_hw`) can be enabled
safely and `99-firewall-offload` has been relaxed accordingly. Firmware selection
goes through the board DTS `firmware-name`; the vendor blobs are left in the tree,
so switching back is a one-line change.

## Documentation

* [docs/clanker-npu-firmware.md](docs/clanker-npu-firmware.md) — NPU firmware provenance, credit, licensing and reproduction steps
* [docs/hg5380a-vs-hg5580a-hardware.md](docs/hg5380a-vs-hg5580a-hardware.md) — hardware differences between the two boards
* [docs/hg5580a-flash-guide.md](docs/hg5580a-flash-guide.md) — flashing guide
* [docs/flashing-and-recovery-full.md](docs/flashing-and-recovery-full.md) — flashing and recovery
* [PROGRESS.md](PROGRESS.md) — porting log

### Fixes carried by this fork

* `kmod-airoha-paged-bosa` was restricted to AN7581, so on AN7583 the paged
  BOSA driver could not be selected: no front end, i2c 0x51 unbound, and
  EPON/XG-PON dialing never started.
* `02_network` matches the `-ubi` board names, so `lan1..4` join `br-lan` and
  `wan` binds to `pon0` — which is what starts the PMA/PLOAM/OMCI lifecycle.
* `03_pon_data` describes the `bosa` and `ri` volumes; without it
  `/etc/board.json` carries no PON data and `pon-board-identity list` fails.
* A LoID entered in LuCI now takes effect: `airoha-pond` reads
  `/etc/config/pon` once at startup and nothing listened for `config.change`,
  so the OLT kept answering `loid-not-found`.
* Restarting the PON agent no longer leaves the WAN dead: the line is
  re-registered, which makes the OLT resend its configuration.
* `firewall4` only emits the bridge flowtable when the kernel accepts it —
  otherwise the one rejected rule discards the whole ruleset and the device is
  left with no firewall.
* `platform.sh` uses the fitblk upgrade path for the `-ubi` boards.
* **AN7583 NPU enabled** with a ClankerNPU build taught about this board's
  `fam 16 / rev 19`, which makes hardware flow offload work; see the NPU
  section above.

## Build

```sh
#  Install the required toolchain and libraries for building
sudo apt update -y
sudo apt full-upgrade -y
sudo apt install -y ack antlr3 asciidoc autoconf automake autopoint binutils bison build-essential \
  bzip2 ccache clang cmake cpio curl device-tree-compiler ecj fastjar flex gawk gettext gcc-multilib \
  g++-multilib git gnutls-dev gperf haveged help2man intltool lib32gcc-s1 libc6-dev-i386 libelf-dev \
  libglib2.0-dev libgmp3-dev libltdl-dev libmpc-dev libmpfr-dev libncurses-dev libpython3-dev \
  libreadline-dev libssl-dev libtool libyaml-dev libz-dev lld llvm lrzsz mkisofs msmtp nano \
  ninja-build p7zip p7zip-full patch pkgconf python3 python3-pip python3-ply python3-docutils \
  python3-pyelftools qemu-utils re2c rsync scons squashfs-tools subversion swig texinfo uglifyjs \
  upx-ucl unzip vim wget xmlto xxd zlib1g-dev zstd

#  Or use the ImmortalWrt one-click script to install dependencies
sudo bash -c 'bash <(curl -s https://build-scripts.immortalwrt.org/init_build_environment.sh)'


#  Clone the source code
git clone https://github.com/pbs05/ponwrt.git
cd ponwrt


#  Update and install feeds (package sources)
./scripts/feeds update -a
./scripts/feeds install -a


#  Select a configuration, using 7581 as an example
cp configs/an7581.config .config
#  If the target is AN7583, use the following line instead:
cp configs/an7583.config .config



#  Start building
# -j$(nproc) means compiling in parallel with all CPU cores to speed things up
make defconfig
make -j$(nproc)
```

Images are written to `bin/targets/airoha/an7581/` or `bin/targets/airoha/an7583/`.

## Install

Use [AN758x-Stock2UBI](https://github.com/pbs05/an758x-stock2ubi) to back up the stock flash and install the UBI layout. Boot images and Web recovery are provided by [AN758x U-Boot](https://github.com/pbs05/uboot-an758x).

After installing PonWrt, restore the stock calibration and identity data through U-Boot Web or **Network → PON → Configuration → PON board data** in LuCI. Convert FiberHome `factory` backups with [FiberHome Factory](https://github.com/pbs05/fiberhome-factory) first. Restore converted FiberHome data, `reservearea`, or `dsd` backups to the PonWrt `factory` volume. Nokia `bosa` and `ri` backups use volumes with the same names.
