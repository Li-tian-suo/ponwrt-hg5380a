# PonWrt

[English](README.md) | 简体中文

PonWrt 基于 [ImmortalWrt](https://github.com/immortalwrt/immortalwrt)，增加了对 Airoha AN7581 和 AN7583 PON 设备的支持。

> **本分支 —— `Li-tian-suo/ponwrt-hg5380a`，分支 `Ponwrt-5380A`** —— 基于
> [pbs05/ponwrt](https://github.com/pbs05/ponwrt)，额外适配烽火 **HG5580A /
> HG5380A**（AN7583），并带上让它们真正能拨号所需的 PON 启动修复。光口实测、
> 吞吐实测以及 NPU 未修的说明见
> [下文](#烽火-hg5580a--hg5380a-an7583)。

## ⚠️ 免责声明

PonWrt 是一个用于研究和开发的开源光猫固件项目。

刷写固件或修改 PON 相关配置存在风险，可能导致设备无法启动、配置或设备数据丢失、PON 无法注册等问题。操作前请务必备份原厂固件及设备相关数据。

使用者应自行确保相关操作符合当地法律法规及运营商相关规定。请勿将本项目用于未经授权的网络接入、冒用或复制他人设备身份，或干扰运营商网络正常运行。

因刷写、配置或使用本项目产生的设备故障、网络服务异常及其他后果，由使用者自行承担。

## 支持设备

| SoC | 设备 | Profile | 原厂校准/身份数据分区 |
| --- | --- | --- | --- |
| AN7581 | FiberHome HG5382A | `fiberhome_hg5382a` | `factory` |
| AN7581 | FiberHome HG5585F CT | `fiberhome_hg5585f-ct` | `factory` |
| AN7581 | FiberHome HG5585F CU | `fiberhome_hg5585f-cu` | `factory` |
| AN7581 | Gemtek XG2010G | `gemtek_xg2010g` | `dsd` |
| AN7581 | Nokia XG-040G-MD UBI | `nokia_xg-040g-md-ubi` | `bosa`、`ri` |
| AN7581 | Nokia XG-040G-TF UBI | `nokia_xg-040g-tf-ubi` | `bosa`、`ri` |
| AN7581 | UnionMan UNG00A | `unionman_ung00a` | `reservearea` |
| AN7581 | ZNXT ZN504XG-D | `znxt_zn504xg-d` | `reservearea` |
| AN7581 | ZNXT ZN515XG-D | `znxt_zn515xg-d` | `reservearea` |
| AN7583 | Nokia XG-040G-MF | `nokia_xg-040g-mf`、`nokia_xg-040g-mf-ubi` | `bosa`、`ri` |
| AN7583 | 烽火 HG5580A | `fiberhome_hg5580a`、`fiberhome_hg5580a-ubi` | `bosa`、`ri` |
| AN7583 | 烽火 HG5380A | `fiberhome_hg5380a`、`fiberhome_hg5380a-ubi` | `bosa`、`ri` |

## 烽火 HG5580A / HG5380A（AN7583）

两台机器是同一套 AN7583 设计，只是光模块和 2.5G PHY 不同，**镜像通刷**，一次编译两台都能用。

| 项 | HG5580A | HG5380A |
| --- | --- | --- |
| SoC | Airoha AN7583，2× ARM Cortex-A53 | 同左 |
| 光模块 | UX3363 paged BOSA（i2c 0x51） | EN7572 |
| 2.5G PHY | Motorcomm YT8821 | Airoha EN8811H |
| 闪存 | FORESEE F35SQB002G（裸 ID `0x52 0x52`） | 同左 |
| 启动 | 厂商 U-Boot；UBI 卷 `fip`、`ubootenv`、`bosa`、`ri`、`fit` | 同左 |
| 校准 / 身份 | `bosa`、`ri` 卷 | 同左 |
| 镜像 | `ponwrt-...hg5580a-ubi-squashfs-sysupgrade.itb`（HG5380A 同样可用） | 同左 |

支持的线路模式为 XG-PON 与 10G-EPON（10G/1G），其余模式光模块直接返回 `-EOPNOTSUPP`。

### 光口实测表现（XG-PON，ZTEG OLT）

| 指标 | 实测值 |
| --- | --- |
| ONU 状态 | `O5`，ONU-ID 170，`xgtc_sync: in-sync` |
| 电信 CTC LOID 认证 | `status = 1`（已接受） |
| 收光功率 | −14.7 dBm |
| 发光功率 | 3.4 – 3.5 dBm |
| 激光偏置电流 | 17.7 – 18.2 mA |
| BOSA 温度 | 50.9 – 52.5 °C |
| BOSA 供电 | 3.26 V |
| PCS 配置 | `xgpon`，`phy_ready: 1`，`rx_active: 1` |
| 数据通路 | `configured: 1`，4 条 —— VLAN 41（上网）、45、46、50（组播） |
| 校准数据 | `ready`；`bosa` 卷经历 sysupgrade 后依然完好 |
| PPPoE 拨号 | 拨号成功，0 % 丢包，公网出站正常 |

**EPON 未实测** —— 手上没有 EPON OLT，只把 XG-PON 链路完整跑通了。另外要注意：
在**运行中**把线路从 EPON 切回 XG-PON 会让这台机器卡死（PCS 寄存器窗口不再应答，
轮询超时也救不回来，只能等看门狗复位），所以改线路模式一律走重启生效。

### 吞吐实测表现

| 路径 | 实测结果 |
| --- | --- |
| 内网 2.5G 口，8 条并发流 | **2454 Mbit/s**（打满 2.5G 线速） |
| 内网，4 条并发 / 单条流 | 1198 / 628 – 820 Mbit/s |
| 外网 PPPoE，千兆套餐 | **约 600 Mbit/s** |
| 转发约 528 Mbit/s 时 CPU 占用 | 2 个核的 84 – 89 % |
| 到 223.5.5.5 的延迟 / 丢包 | 15 – 16 ms，0 % |
| 冷启动到能正常上网 | 约 30 秒 |

内网侧完全不是瓶颈 —— 交换芯片和 PHY 能跑满 2.5G。外网卡在 CPU 软件转发，原因见下节。

### 已知问题：NPU 未修

AN7583 内部有一个硬件转发引擎（NPU/PPE），本树没有启用它，**每个包都由两个
Cortex-A53 核软件转发**，这就是千兆线路只能跑到约 600 Mbit/s 的原因。

相关部件其实都齐了 —— 驱动已编进内核（`CONFIG_NET_AIROHA_NPU=y`），固件 blob 也在
`/lib/firmware/airoha/`，`an7583.dtsi` 里节点也声明了 —— 但板级 DTS 是关掉的：

```dts
&npu {
	status = "disabled";
};
```

之前打开它会卡死在 `airoha-npu 1e900000.npu: NOTICE: Get secure key in flash`
之后，然后看门狗复位。在这块板子上调这个风险很高：**串口没有输出**，而且只有
**单套 UBI 槽位**，一旦引导失败只能依赖厂商 U-Boot 的恢复通道。所以 NPU 启动
这部分没有纳入本次范围。

还有一个连带影响值得知道：硬件流卸载也必须保持关闭。nft 的卸载路径会为一个永远
起不来的 PPE 调用 `airoha_ppe_setup_tc_block_cb()`，这个调用不返回，之后每新建
一条连接就多卡死一个 kworker（D 状态）—— 实测空闲时积到 **63 个 D 状态线程、
load average 124**。`99-firewall-offload` 把 `flow_offloading_hw` 固定为 0
（软件流卸载保留）就是为了避免这个问题。

### 本分支带的修复

* `kmod-airoha-paged-bosa` 原先被限定在 AN7581，导致 AN7583 上选不到 paged BOSA
  驱动：光模块没有驱动、i2c 0x51 不绑定，EPON/XG-PON 拨号根本起不来。
* `02_network` 匹配 `-ubi` 的板名，`lan1..4` 才进 `br-lan`、`wan` 才绑到 `pon0`
  —— 这是 PMA/PLOAM/OMCI 生命周期启动的前提。
* `03_pon_data` 描述 `bosa`、`ri` 两个卷；否则 `/etc/board.json` 里没有 PON 数据，
  `pon-board-identity list` 直接报错。
* LuCI 里填的 LOID 现在会生效：`airoha-pond` 只在启动时读一次 `/etc/config/pon`，
  原先没有监听 `config.change`，OLT 一直回 `loid-not-found`。
* 重启 PON agent 不再把外网搞死：会重新注册线路，让 OLT 重发配置。
* `firewall4` 只在内核接受时才生成 bridge flowtable —— 否则那一条被拒的规则会导致
  整个规则集安装失败，设备直接没有防火墙。
* `-ubi` 机型改用 `platform.sh` 的 fitblk 升级路径。

## 编译

```sh
#  安装编译所需的工具链和库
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

#  或者使用ImmortalWrt一键脚本安装依赖
sudo bash -c 'bash <(curl -s https://build-scripts.immortalwrt.org/init_build_environment.sh)'

#  拉取源码
git clone https://github.com/pbs05/ponwrt.git
cd ponwrt

#  更新并安装 feeds（软件包源）
./scripts/feeds update -a
./scripts/feeds install -a

#  选择配置 以目标7581为例
cp configs/an7581.config .config
#  若目标是 AN7583，改用下面这行：
cp configs/an7583.config .config


#  开始编译
# -j$(nproc) 表示用所有 CPU 核心并行编译，加快速度
make defconfig
make -j$(nproc)
```

固件位于 `bin/targets/airoha/an7581/` 或 `bin/targets/airoha/an7583/`。

## 刷入

使用 [AN758x-Stock2UBI](https://github.com/pbs05/an758x-stock2ubi) 备份原厂闪存并安装 UBI 布局。启动镜像和 Web 恢复界面由 [AN758x U-Boot](https://github.com/pbs05/uboot-an758x) 提供。

刷入 PonWrt 后，通过 U-Boot Web 或 LuCI 的“网络 → PON → 配置 → PON board data”恢复原厂校准和身份数据。烽火 `factory` 需要先使用 [FiberHome Factory](https://github.com/pbs05/fiberhome-factory) 转换；转换后的烽火数据、`reservearea` 和 `dsd` 写入 PonWrt 的 `factory` 卷；Nokia 的 `bosa` 和 `ri` 写入同名卷。
