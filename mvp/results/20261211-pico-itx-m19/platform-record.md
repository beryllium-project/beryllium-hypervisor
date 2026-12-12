# MVP platform record: 20261211-pico-itx-m19

Written by `mvp/tools/platform-record.py` (`be-mvp-platform-record-v3`) from this board record's files, as the second board's platform record (planning/mvp-m19-plan.md, section 8). Nothing in it is a claim; every value is recorded with its source, and Sources lists every file read. The board's values are diagnostic bring-up facts for one K3 Pico-ITX board, its firmware, and its Fedora kernel, not hardware validation or qualification; QEMU's are emulation facts. Ticks count each platform's own timebase.

## Runs

| Run | Image | Toolchain | Image SHA-256 | Verdict | Stop | Launcher | `be_image` | Serial range | Reset (UTC) | Terminal marker | Attribution | Boot hart (SHIM) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T220722Z | probe-platform | gcc | b803f7a38336 | PASS | none | uboot-autoboot-nvme | be-mvp-probe-platform-gcc.img | 3942926-3953778 | 2026-12-11T22:07:23.330Z | 2026-12-11T22:13:31Z | PASS | 0 |
| 20261211T221405Z | probe-vmid-distinct | gcc | 513424fbb368 | PASS | none | uboot-autoboot-nvme | be-mvp-probe-vmid-distinct-gcc.img | 3969797-3979996 | 2026-12-11T22:14:06.808Z | 2026-12-11T22:14:23Z | PASS | 0 |
| 20261211T221446Z | probe-vmid-shared | gcc | 96c07651cefa | PASS | none | uboot-autoboot-nvme | be-mvp-probe-vmid-shared-gcc.img | 3996009-4006206 | 2026-12-11T22:14:48.245Z | 2026-12-11T22:15:05Z | PASS | 0 |
| 20261211T221556Z | probe-console-input | gcc | f612a43845a4 | PASS | none | uboot-autoboot-nvme | be-mvp-probe-console-input-gcc.img | 4022211-4032371 | 2026-12-11T22:15:58.153Z | 2026-12-11T22:16:37Z | PASS | 0 |
| 20261211T221718Z | two-guests | gcc | 3c836649f66e | PASS | none | uboot-autoboot-nvme | be-mvp-two-guests-gcc.img | 4048349-4070911 | 2026-12-11T22:17:19.626Z | 2026-12-11T22:17:38Z | PASS | 0 |
| 20261211T221759Z | two-guests | clang | c5a9a4b9c9e7 | PASS | none | uboot-autoboot-nvme | be-mvp-two-guests-clang.img | 4086909-4109471 | 2026-12-11T22:18:00.957Z | 2026-12-11T22:18:33Z | PASS | 0 |
| 20261211T221855Z | te-poc | gcc | d1550afacc99 | PASS | none | uboot-autoboot-nvme | be-mvp-te-poc-gcc.img | 4125437-4149999 | 2026-12-11T22:18:57.189Z | 2026-12-11T22:19:16Z | PASS | 0 |
| 20261211T221939Z | te-poc | clang | f1e41aec0b9b | PASS | none | uboot-autoboot-nvme | be-mvp-te-poc-clang.img | 4165971-4190535 | 2026-12-11T22:19:40.429Z | 2026-12-11T22:19:58Z | PASS | 0 |
| 20261211T222020Z | anchor | gcc | 35e44b00dcdd | PASS | none | uboot-autoboot-nvme | be-mvp-anchor-gcc.img | 4206515-4235320 | 2026-12-11T22:20:21.789Z | 2026-12-11T22:20:47Z | PASS | 0 |
| 20261211T222112Z | anchor | clang | 42d466e9451e | PASS | none | uboot-autoboot-nvme | be-mvp-anchor-clang.img | 4251292-4280085 | 2026-12-11T22:21:13.744Z | 2026-12-11T22:21:35Z | PASS | 0 |
| 20261211T222200Z | reader-write | gcc | bc68e3486c26 | PASS | none | uboot-autoboot-nvme | be-mvp-te-poc-reader-write-gcc.img | 4296104-4302297 | 2026-12-11T22:22:01.790Z | 2026-12-11T22:22:17Z | PASS | 0 |
| 20261211T222239Z | no-inject | gcc | 9a2b747c0cd1 | PASS | none | uboot-autoboot-nvme | be-mvp-te-poc-no-inject-gcc.img | 4318307-4340046 | 2026-12-11T22:22:40.721Z | 2026-12-11T22:22:58Z | PASS | 0 |
| 20261211T222320Z | two-guests-shell | gcc | 7ba49d981dc8 | PASS | none | uboot-autoboot-nvme | be-mvp-two-guests-shell-gcc.img | 4356056-4378380 | 2026-12-11T22:23:22.318Z | 2026-12-11T22:23:47Z | PASS | 0 |

## Preflight

`preflight.txt`'s `key=value` lines, in order:

| Key | Value |
| --- | --- |
| captured_utc | 2026-12-11T21:54:55Z |
| kernel | 7.3.8-300.0.riscv64.omni.fc45.riscv64 |
| online_cpus | 0-7 |
| timebase_frequency | 24000000 |
| machine | riscv64 |
| lockdown | [none] integrity confidentiality |
| python3 | /usr/bin/python3 |
| sudo_noninteractive | yes |
| CONFIG_RISCV_SBI | y |
| CONFIG_HOTPLUG_CPU | y |
| CONFIG_SECURITY_LOCKDOWN_LSM | y |
| partition_label | beryllium |
| partition_device | /dev/nvme0n1p4 |
| partition_number | 4 |
| partition_fstype | ext4 |
| partition_bytes | 1073749504 |
| partition_mounted | no |
| env_k3_device | absent |
| env_k3_source | at-uboot |
| memory | private |
| hsm_detected | 1 |
| partition_uuid_sha256 | private |
| firmware_identity | ID=0x1 Version=0x10006 |
| firmware_expected | ID=0x1 Version=0x10006 |
| workstation_k3_reset | human |
| workstation_k3ctl_pin_sha256 | 7ca3d78a47de404becc6ee8450617dfad4382b7e316e37370f203be6e7eea3ec |
| workstation_k3ctl_client_sha256 | none |
| workstation_k3ctl_client | unset |
| workstation_k3_board | k3-pico-itx |
| env_k3_check | AT-UBOOT |
| private_copy | 20261211T215456Z-bWENzh-preflight.txt |
| system_ram_children | 21 fdt_reservations=8 |
| region_check | PASS |

### The preflight after the session

`mvp/preflight-after.txt` beside `preflight.txt` (planning/mvp-m5-plan.md, "The session protocol (M5-6)", step m): every fact but `captured_utc` and `boot_id`, then the other lines but Fedora's log as one row. 32 of 33 rows are equal.

| Fact | Before | After | Before and after |
| --- | --- | --- | --- |
| CONFIG_HOTPLUG_CPU | y | y | equal |
| CONFIG_RISCV_SBI | y | y | equal |
| CONFIG_SECURITY_LOCKDOWN_LSM | y | y | equal |
| env_k3_check | AT-UBOOT | AT-UBOOT | equal |
| env_k3_device | absent | absent | equal |
| env_k3_source | at-uboot | at-uboot | equal |
| firmware_expected | ID=0x1 Version=0x10006 | ID=0x1 Version=0x10006 | equal |
| firmware_identity | ID=0x1 Version=0x10006 | ID=0x1 Version=0x10006 | equal |
| hsm_detected | 1 | 1 | equal |
| kernel | 7.3.8-300.0.riscv64.omni.fc45.riscv64 | 7.3.8-300.0.riscv64.omni.fc45.riscv64 | equal |
| lockdown | [none] integrity confidentiality | [none] integrity confidentiality | equal |
| machine | riscv64 | riscv64 | equal |
| memory | private | private | equal |
| online_cpus | 0-7 | 0-7 | equal |
| partition_bytes | 1073749504 | 1073749504 | equal |
| partition_device | /dev/nvme0n1p4 | /dev/nvme0n1p4 | equal |
| partition_fstype | ext4 | ext4 | equal |
| partition_label | beryllium | beryllium | equal |
| partition_mounted | no | no | equal |
| partition_number | 4 | 4 | equal |
| partition_uuid_sha256 | private | private | equal |
| private_copy | 20261211T215456Z-bWENzh-preflight.txt | 20261211T222548Z-3lpwso-preflight.txt | differs |
| python3 | /usr/bin/python3 | /usr/bin/python3 | equal |
| region_check | PASS | PASS | equal |
| sudo_noninteractive | yes | yes | equal |
| system_ram_children | 21 fdt_reservations=8 | 21 fdt_reservations=8 | equal |
| timebase_frequency | 24000000 | 24000000 | equal |
| workstation_k3_board | k3-pico-itx | k3-pico-itx | equal |
| workstation_k3_reset | human | human | equal |
| workstation_k3ctl_client | unset | unset | equal |
| workstation_k3ctl_client_sha256 | none | none | equal |
| workstation_k3ctl_pin_sha256 | 7ca3d78a47de404becc6ee8450617dfad4382b7e316e37370f203be6e7eea3ec | 7ca3d78a47de404becc6ee8450617dfad4382b7e316e37370f203be6e7eea3ec | equal |
| the hart, topology, cache, and /proc/iomem lines | 96 lines | 96 lines | equal |

### Firmware and kernel beside M0's record

The firmware's identity and SBI specification in Fedora's log (the lines the preflight kept, under Fedora's log below) and the Fedora kernel release (the preflight's first `kernel=`, its `uname -r`), this record's beside M0's accepted record's (`<repo>/mvp/results/20261025-com260/preflight.txt`; planning/mvp-m1-plan.md, "Platform record", Preflight, and Q13):

| Fact | This record | M0's record | Against M0's |
| --- | --- | --- | --- |
| SBI implementation | ID=0x1 Version=0x10006 | ID=0x1 Version=0x10006 | equal |
| SBI specification | v2.0 | v2.0 | equal |
| Fedora kernel release | 7.3.8-300.0.riscv64.omni.fc45.riscv64 | 7.3.0-65.1.riscv64.omni.fc45.riscv64 | differs |

tools/k3-preflight.sh's own lines for the first, its stop 8: `firmware_identity=ID=0x1 Version=0x10006`, `firmware_expected=ID=0x1 Version=0x10006`. The U-Boot banner each run's `run.txt` names (`uboot_banner`, the firmware's own report): `U-Boot 2022.10 (Jul 15 2026 - 08:17:41 +0000), Build: jenkins-BSP-build-bsp-deb-463` in 13 of 13 runs.

### Harts and topology

| DT node | reg | status | compatible | h | sstc | phandle | next-level-cache | `/cpus/cpu-map` path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cpu@0 | 0 | absent | spacemit,x100,riscv | yes | yes | 3 | 1 | cluster0/core0/cpu |
| cpu@1 | 1 | absent | spacemit,x100,riscv | yes | yes | 4 | 1 | cluster0/core1/cpu |
| cpu@2 | 2 | absent | spacemit,x100,riscv | yes | yes | 5 | 1 | cluster0/core2/cpu |
| cpu@3 | 3 | absent | spacemit,x100,riscv | yes | yes | 6 | 1 | cluster0/core3/cpu |
| cpu@4 | 4 | absent | spacemit,x100,riscv | yes | yes | 7 | 2 | cluster1/core0/cpu |
| cpu@5 | 5 | absent | spacemit,x100,riscv | yes | yes | 8 | 2 | cluster1/core1/cpu |
| cpu@6 | 6 | absent | spacemit,x100,riscv | yes | yes | 9 | 2 | cluster1/core2/cpu |
| cpu@7 | 7 | absent | spacemit,x100,riscv | yes | yes | 10 | 2 | cluster1/core3/cpu |

Device-tree `riscv,isa-extensions`, the same for all 8: `i m a f d c b v h sha shcounterenw shgatpa shtvala shvsatpa shvstvala shvstvecd smaia smstateen ssaia ssccptr sscofpmf sscounterenw ssnpm ssstateen sstc sstvala sstvecd ssu64xl svade svinval svnapot svpbmt za64rs zawrs zba zbb zbc zbs zca zcb zcd zcmop zfa zfbfmin zfh zfhmin zic64b zicbom zicbop zicboz ziccamoa ziccif zicclsm ziccrse zicntr zicond zicsr zifencei zihintntl zihintpause zihpm zimop zkt zvbb zvbc zvfbfmin zvfbfwma zvfh zvfhmin zvkb zvkg zvkn zvknc zvkned zvkng zvknha zvknhb zvks zvksc zvksed zvksg zvksh zvkt`

`/proc/cpuinfo` isa, the same for all 8: `rv64imafdcvh_zicbom_zicbop_zicboz_ziccamoa_ziccif_zicclsm_ziccrse_zicntr_zicond_zicsr_zifencei_zihintntl_zihintpause_zihpm_zimop_za64rs_zaamo_zalrsc_zawrs_zfa_zfbfmin_zfh_zfhmin_zca_zcb_zcd_zcmop_zba_zbb_zbc_zbs_zkt_zvbb_zvbc_zve32f_zve32x_zve64d_zve64f_zve64x_zvfbfmin_zvfbfwma_zvfh_zvfhmin_zvkb_zvkg_zvkned_zvknha_zvknhb_zvksed_zvksh_zvkt_smaia_smstateen_ssaia_sscofpmf_ssnpm_sstc_svade_svinval_svnapot_svpbmt`

| Linux CPU (`/proc/cpuinfo`) | hart | h | sstc | mmu | uarch | mvendorid | marchid | mimpid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |
| 1 | 1 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |
| 2 | 2 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |
| 3 | 3 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |
| 4 | 4 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |
| 5 | 5 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |
| 6 | 6 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |
| 7 | 7 | yes | yes | sv39 | spacemit,x100 | 0x710 | 0x8000000058000002 | 0x33d8a600 |

| `cpu` | `physical_package_id` | `cluster_id` | `core_id` | `cluster_cpus_list` | `core_cpus_list` | `package_cpus_list` |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0-3 | 0 | 0-7 |
| 1 | 0 | 0 | 1 | 0-3 | 1 | 0-7 |
| 2 | 0 | 0 | 2 | 0-3 | 2 | 0-7 |
| 3 | 0 | 0 | 3 | 0-3 | 3 | 0-7 |
| 4 | 0 | 1 | 0 | 4-7 | 4 | 0-7 |
| 5 | 0 | 1 | 1 | 4-7 | 5 | 0-7 |
| 6 | 0 | 1 | 2 | 4-7 | 6 | 0-7 |
| 7 | 0 | 1 | 3 | 4-7 | 7 | 0-7 |

Cache nodes: none recorded; the preflight found no device-tree node whose name holds `cache` (to depth 3), so the cpu nodes' `next-level-cache` phandles above are the record's cache topology.

### Fedora's log

The lines the preflight kept (`hsm_detected=1`):

```text
[    0.000000] Booting Linux on hartid 0
[    0.000000] Linux version 7.3.8-300.0.riscv64.omni.fc45.riscv64 (mockbuild@db9b9aeb6e2e42469c5bad757b2b30b5) (gcc (GCC) 16.2.1 20260819 (Red Hat 16.2.1-2), GNU ld version 2.47.20260726) #1 SMP PREEMPT_DYNAMIC Sun Dec  6 20:59:09 UTC 2026
[    0.000000] SBI specification v2.0 detected
[    0.000000] SBI implementation ID=0x1 Version=0x10006
[    0.000000] SBI TIME extension detected
[    0.000000] SBI IPI extension detected
[    0.000000] SBI RFENCE extension detected
[    0.000000] SBI SRST extension detected
[    0.000000] SBI DBCN extension detected
[    0.000000] SBI HSM extension detected
[    0.000000] clocksource: jiffies: mask: 0xffffffff max_cycles: 0xffffffff, max_idle_ns: 1911260446275000 ns
[    0.000000] clocksource: riscv_clocksource: mask: 0xffffffffffffffff max_cycles: 0x588fe9dc0, max_idle_ns: 440795202592 ns
[    0.008008] riscv-timer: Timer interrupt in S-mode is available via sstc extension
[    0.054637] smp: Bringing up secondary CPUs ...
[    0.058353] smp: Brought up 1 node, 8 CPUs
[    0.106592] suspend: SBI SUSP extension detected
[    0.128768] clocksource: Switched to clocksource riscv_clocksource
[    0.163191] cpu0: scalar unaligned word access speed is 2.06x byte access speed (fast)
[    0.163193] cpu4: scalar unaligned word access speed is 2.06x byte access speed (fast)
[    0.163193] cpu5: scalar unaligned word access speed is 1.78x byte access speed (fast)
[    0.163193] cpu7: scalar unaligned word access speed is 1.71x byte access speed (fast)
[    0.163193] cpu6: scalar unaligned word access speed is 1.85x byte access speed (fast)
[    0.163193] cpu3: scalar unaligned word access speed is 1.64x byte access speed (fast)
[    0.163194] cpu1: scalar unaligned word access speed is 1.97x byte access speed (fast)
[    0.163194] cpu2: scalar unaligned word access speed is 2.28x byte access speed (fast)
[    0.180837] cpu0: vector unaligned word access speed is 4.14x byte access speed (fast)
[    0.180847] cpu1: vector unaligned word access speed is 4.15x byte access speed (fast)
[    0.180851] cpu6: vector unaligned word access speed is 4.15x byte access speed (fast)
[    0.180852] cpu3: vector unaligned word access speed is 4.15x byte access speed (fast)
[    0.180855] cpu4: vector unaligned word access speed is 4.14x byte access speed (fast)
[    0.180857] cpu7: vector unaligned word access speed is 4.15x byte access speed (fast)
[    0.180859] cpu5: vector unaligned word access speed is 4.15x byte access speed (fast)
[    0.181801] cpu2: vector unaligned word access speed is 4.11x byte access speed (fast)
[    0.182615] kvm [1]: hypervisor extension available
[    0.182627] kvm [1]: highest G-stage page table mode is Sv39x4
[    0.182635] kvm [1]: VMID 14 bits available
[    0.185249] kvm [1]: AIA available with 7 guest external interrupts
[    0.294267] riscv-pmu-sbi: SBI PMU extension is available
[    0.294314] riscv-pmu-sbi: 16 firmware and 18 hardware counters
[   15.115622] spacemit-dwmac cac80000.ethernet: Enable RX Mitigation via HW Watchdog Timer
[   15.196215] 0x0000001b0000-0x000000210000 : "opensbi"
```

### Memory

Kept private (planning/mvp-m19-plan.md, rule 7): `preflight.txt` holds `memory=private` in place of `/proc/iomem`'s System RAM ranges and has no FDT reservations, which the private store keeps. The MVP extents against both, as the preflight's `tools/platform-probe.py region-check` found them (its stop lines aside):

```text
region core=0x102000000-0x102034000 result=free
region pool=0x102034000-0x102044000 result=free
region hart-region=0x102044000-0x102064000 result=free
region mvp-region=0x102064000-0x1020a4000 result=free
region staging=0x108000000-0x108600000 result=free
region g0-window=0x110000000-0x114000000 result=free
region g1-window=0x114000000-0x118000000 result=free
region shared-pages=0x118000000-0x118003000 result=free
system_ram_children=21 fdt_reservations=8
region_check=PASS
```

The shared pages among them, M1's channel page their first (planning/mvp-m2-plan.md, "Memory and load paths"): `region shared-pages=0x118000000-0x118003000 result=free`.

## Probe images

Each probe run's hart 0 lines before its probe values (`result.json`):

`20261211T220722Z` (probe-platform), `PASS terminal=shutdown-requested`:

```text
BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 status=1:1,2:1,3:1,4:1,5:1,6:1,7:1 started=none
BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 status=0 ticks=0x5a9
BE_MVP:09 HART_READY hart=1 domain=0 hgatp=0x8000100000102034 hstatus_controls=0x180 hedeleg=0xb15c hideleg=0x40 hcounteren=0x2 sie=0x2 henvcfg=0x8000000000000000 vstimecmp=0xffffffffffffffff
BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0 pc=0x80200000 a0=0x0 a1=0x0 ticks=0x686
```

`20261211T221405Z` (probe-vmid-distinct), `PASS terminal=shutdown-requested`:

```text
BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 status=1:1,2:1,3:1,4:1,5:1,6:1,7:1 started=none
BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 status=0 ticks=0x5c2
BE_MVP:09 HART_READY hart=1 domain=0 hgatp=0x8000100000102034 hstatus_controls=0x180 hedeleg=0xb15c hideleg=0x40 hcounteren=0x2 sie=0x2 henvcfg=0x8000000000000000 vstimecmp=0xffffffffffffffff
BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0 pc=0x80200000 a0=0x0 a1=0x0 ticks=0x69c
```

`20261211T221446Z` (probe-vmid-shared), `PASS terminal=shutdown-requested`:

```text
BE_MVP:02 FIRMWARE_PROBED hsm=1 ipi=1 status=1:1,2:1,3:1,4:1,5:1,6:1,7:1 started=none
BE_MVP:08 HART_STARTED hart=1 domain=0 result=0 status=0 ticks=0x5b4
BE_MVP:09 HART_READY hart=1 domain=0 hgatp=0x8000100000102034 hstatus_controls=0x180 hedeleg=0xb15c hideleg=0x40 hcounteren=0x2 sie=0x2 henvcfg=0x8000000000000000 vstimecmp=0xffffffffffffffff
BE_MVP:10 DOMAIN_ENTERED hart=1 domain=0 pc=0x80200000 a0=0x0 a1=0x0 ticks=0x694
```

### `hsm` (probe-platform)

- Expected on K3 (plan): All `STOPPED` (1); otherwise stop 6
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `status` | 1:1,2:1,3:1,4:1,5:1,6:1,7:1 | 1:1,2:1,3:1,4:1,5:1,6:1,7:1 | 1:1,2:1,3:1,4:1,5:1,6:1,7:1 | 1:1,2:1,3:1,4:1,5:1,6:0,7:1 |

### `hgatp` (probe-platform)

- Expected on K3 (plan): Sv39x4 with 14 VMID bits (B7 records); other modes recorded as facts
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched; the readbacks decode as sv39x4 Sv39x4 VMID 0x3fff PPN 0x102014, sv48x4 Bare VMID 0x3fff PPN 0x102014, sv57x4 Bare VMID 0x3fff PPN 0x102014, restored Sv39x4 VMID 0x0 PPN 0x102014
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched; the readbacks decode as sv39x4 Sv39x4 VMID 0x3fff PPN 0x102014, sv48x4 Sv39x4 VMID 0x3fff PPN 0x102014, sv57x4 Sv39x4 VMID 0x3fff PPN 0x102014, restored Sv39x4 VMID 0x0 PPN 0x102014
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `vmid` | 0x3fff | 0x3fff | 0x3fff | 0x3fff |
| `sv48x4` | 0x3fff00000102014 | 0x83fff00000102014 | 0x8000000000102014 | 0x0 |
| `sv57x4` | 0x3fff00000102014 | 0x83fff00000102014 | 0x8000000000102014 | 0x0 |
| `sv39x4` | 0x83fff00000102014 | 0x83fff00000102014 | 0x83fff00000102014 | 0x83fff00000102014 |
| `vmid_bits` | 14 | 14 | 14 | 14 |
| `restored` | 0x8000000000102014 | 0x8000000000102014 | 0x8000000000102014 | 0x8000000000102014 |

### `gpf-load` (probe-platform)

- Expected on K3 (plan): `htval` = GPA >> 2 for each (S1 H16); `htinst` recorded; a different `htval` is stop 6
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched; `htinst` 0x3303
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched; `htinst` 0x3303
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `access` | load | load | load | load |
| `gpa` | 0x90000000 | 0x90000000 | 0x90000000 | 0x90000000 |
| `scause` | 0x15 | 0x15 | 0x15 | 0x15 |
| `stval` | 0x90000000 | 0x90000000 | 0x90000000 | 0x90000000 |
| `htval` | 0x24000000 | 0x24000000 | 0x24000000 | 0x24000000 |
| `htinst` | 0x3303 | 0x3303 | 0x3303 | 0x3303 |
| `sepc` | 0x80200040 | 0x80200040 | 0x80200040 | 0x80200040 |
| `gva` | 1 | 1 | 1 | 1 |

### `gpf-store` (probe-platform)

- Expected on K3 (plan): `htval` = GPA >> 2 for each (S1 H16); `htinst` recorded; a different `htval` is stop 6
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched; `htinst` 0x3023
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched; `htinst` 0x3023
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `access` | store | store | store | store |
| `gpa` | 0x90000000 | 0x90000000 | 0x90000000 | 0x90000000 |
| `scause` | 0x17 | 0x17 | 0x17 | 0x17 |
| `stval` | 0x90000000 | 0x90000000 | 0x90000000 | 0x90000000 |
| `htval` | 0x24000000 | 0x24000000 | 0x24000000 | 0x24000000 |
| `htinst` | 0x3023 | 0x3023 | 0x3023 | 0x3023 |
| `sepc` | 0x80200054 | 0x80200054 | 0x80200054 | 0x80200052 |
| `gva` | 1 | 1 | 1 | 1 |

### `gpf-fetch` (probe-platform)

- Expected on K3 (plan): `htval` = GPA >> 2 for each (S1 H16); `htinst` recorded; a different `htval` is stop 6
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched; `htinst` 0x0
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched; `htinst` 0x0
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `access` | fetch | fetch | fetch | fetch |
| `gpa` | 0x90000000 | 0x90000000 | 0x90000000 | 0x90000000 |
| `scause` | 0x14 | 0x14 | 0x14 | 0x14 |
| `stval` | 0x90000000 | 0x90000000 | 0x90000000 | 0x90000000 |
| `htval` | 0x24000000 | 0x24000000 | 0x24000000 | 0x24000000 |
| `htinst` | 0x0 | 0x0 | 0x0 | 0x0 |
| `sepc` | 0x90000000 | 0x90000000 | 0x90000000 | 0x90000000 |
| `gva` | 1 | 1 | 1 | 1 |

### `ipi-hs` (probe-platform)

- Expected on K3 (plan): 100 and 100; a miss is stop 6
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `mode` | hs | hs | hs | hs |
| `sent` | 100 | 100 | 100 | 100 |
| `delivered` | 100 | 100 | 100 | 100 |
| `min` | 0x1e | 0x1e | 0x71 | 0x51 |
| `median` | 0x1f | 0x1f | 0x82 | 0x5d |
| `max` | 0x37 | 0x38 | 0x4b9 | 0x5ba |
| `spv` | 100 | 100 | 100 | 100 |

### `ipi-vs` (probe-platform)

- Expected on K3 (plan): 100 and 100; a miss is stop 6
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `mode` | vs | vs | vs | vs |
| `sent` | 100 | 100 | 100 | 100 |
| `delivered` | 100 | 100 | 100 | 100 |
| `min` | 0x21 | 0x20 | 0xed | 0xa8 |
| `median` | 0x21 | 0x21 | 0xfa | 0xbc |
| `max` | 0x25 | 0x23 | 0x277 | 0x13c |
| `spv` | 100 | 100 | 100 | 100 |

### `order-unfenced` (probe-platform)

- Expected on K3 (plan): 0 with fences (otherwise stop 6); the unfenced count is a fact
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): fact
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): fact
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `mode` | unfenced | unfenced | unfenced | unfenced |
| `iterations` | 10000 | 10000 | 10000 | 10000 |
| `stale` | 0 | 0 | 0 | 0 |

### `order-fenced` (probe-platform)

- Expected on K3 (plan): 0 with fences (otherwise stop 6); the unfenced count is a fact
- On the K3 Pico-ITX from a cold boot (`20261211T220722Z`): matched
- On the COM260 after a kexec, M0's record (`20261025T035453Z`): matched
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `mode` | fenced | fenced | fenced | fenced |
| `iterations` | 10000 | 10000 | 10000 | 10000 |
| `stale` | 0 | 0 | 0 | 0 |

### `vmid-distinct` (probe-vmid-distinct)

- Expected on K3 (plan): B's value (tagging by VMID); A's value is stop 6
- On the K3 Pico-ITX from a cold boot (`20261211T221405Z`): matched; B's value after the switch
- On the COM260 after a kexec, M0's record (`20261025T072239Z`): matched; B's value after the switch
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-vmid-distinct-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-vmid-distinct.1.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `mode` | distinct | distinct | distinct | distinct |
| `gpa` | 0x80100000 | 0x80100000 | 0x80100000 | 0x80100000 |
| `hgatp_a` | 0x8000100000102034 | 0x8000100000102034 | 0x8000100000102034 | 0x8000100000102034 |
| `hgatp_b` | 0x800020000010203c | 0x800020000010203c | 0x800020000010203c | 0x800020000010203c |
| `value_a` | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 |
| `value_b` | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a |
| `reads` | 10 | 10 | 10 | 10 |
| `before` | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 |
| `after` | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a |

### `vmid-shared` (probe-vmid-shared)

- Expected on K3 (plan): A fact either way: A's value shows a cached translation that needs the fence; B's shows none was cached
- On the K3 Pico-ITX from a cold boot (`20261211T221446Z`): fact; A's value after the switch, a translation cached under the shared VMID
- On the COM260 after a kexec, M0's record (`20261025T073053Z`): fact; A's value after the switch, a translation cached under the shared VMID
- QEMU, GCC: `<repo>/mvp/tests/fixtures/qemu-probe-vmid-shared-gcc.log`, judged again: `FAIL terminal=shutdown-requested`
- QEMU, Clang: `<repo>/build/mvp/qemu/suite/clang-probe-vmid-shared.1.check.txt`: `PASS terminal=shutdown-requested`

| Field | K3 Pico-ITX, cold boot (GCC) | COM260, M0 after kexec | QEMU, GCC | QEMU, Clang |
| --- | --- | --- | --- | --- |
| `mode` | shared | shared | shared | shared |
| `gpa` | 0x80100000 | 0x80100000 | 0x80100000 | 0x80100000 |
| `hgatp_a` | 0x8000100000102034 | 0x8000100000102034 | 0x8000100000102034 | 0x8000100000102034 |
| `hgatp_b` | 0x800010000010203c | 0x800010000010203c | 0x800010000010203c | 0x800010000010203c |
| `value_a` | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 |
| `value_b` | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a |
| `reads` | 10 | 10 | 10 | 10 |
| `before` | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 |
| `after` | 0xa5a5a5a5a5a5a5a5 | 0xa5a5a5a5a5a5a5a5 | 0x5a5a5a5a5a5a5a5a | 0x5a5a5a5a5a5a5a5a |

## Serial log

Serial-log note: M19-5, MVP 1.0's images on one K3 Pico-ITX The human's picocom remained the only serial reader and wrote k3p-boot.log. The session's recorded serial range begins with reset 1 at byte offset 3895567 (2026-12-11T21:55:30.024Z) and ends after reset 31 at byte offset 4421124 (2026-12-11T22:24:44.726Z). The tools recorded 31 resets and the corresponding banners, with no finding. The console tool's audit record was last written by the restore at 22:24:43Z, before the 31st reset; its audit, run once more after the restore, counts 31 banners and 31 resets with no finding. Every reset was the human's, at the tool's prompt (this board has no reset dongle): the first by the power button after Fedora's halt, the other thirty by the reset button. Two prompts waited about six minutes for the press (the install's, and the first run's launch), within the tool's limit of ten minutes; nothing was retried. The campaign ran once (13 runs in 13 groups, one shell session). The tool typed only the accepted U-Boot templates and, for the shell run, its accepted session file under item 8. The install, the twelve selections, and the restore each completed their saveenv (fourteen); the environment's three records are equal byte for byte (no variable varied between them), and after the restore Fedora autobooted on the human's own boot command. Before the session, the board ran another project's test kernel from a one-shot boot entry, with an out-of-tree module loaded. Before the preflight, Fedora was rebooted over ssh (systemctl reboot, which halted at "reboot: Restarting system", as that kernel's reboots had that day), and the human pressed the reset button once; Fedora came up on its default kernel, untainted. That reset lies before the recorded range and outside the tools. Both preflights read the same kernel, and their verdict lines are equal. Private U-Boot environment text and board identifiers remain in the session's private records and are not repeated here.

## Scenario runs

| Run | Toolchain | Verdict | `boot_hart` | `records` | `wakes` | `alternations` | `overlap_ticks` | `shorter_ticks` | `:13 ticks` | `:13 idle_ticks` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221718Z | gcc | PASS | 0 | 138 | 2 | 125 | 0x253fe66 | 0x2563681 | 0x26d1f10 | 0x10c424c |
| 20261211T221759Z | clang | PASS | 0 | 138 | 2 | 125 | 0x253fd13 | 0x2563520 | 0x26d1d6d | 0x10c40f0 |

Each domain's BE_MVP:12 record and BE_MVP:11 PING times, and its guest's `MVPINIT 04` `elapsed_ms` (`handoff-excerpt.log`):

| Run | `hart` | `domain` | `exits` | `sbi` | `ipi` | `base` | `time` | `dbcn_write` | `dbcn_read` | `dbcn_byte` | `srst` | `refused` | `lines` | `ring_peak` | `entered` | `ticks` | `elapsed_ms` | PING sent, received, answered |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221718Z | 1 | 0 | 157 | 156 | 1 | 14 | 0 | 98 | 43 | 0 | 1 | 0 | 65 | 0x1278 | 0x6c0 | 0x2563d41 | 1004 | 0x1ce561, 0x1ce5b0, 0x1ce5c2 |
| 20261211T221718Z | 2 | 1 | 157 | 156 | 1 | 14 | 0 | 98 | 43 | 0 | 1 | 0 | 65 | 0x12b0 | 0x23edb | 0x25887a6 | 1004 | 0x235971, 0x2359aa, 0x2359b5 |
| 20261211T221759Z | 1 | 0 | 157 | 156 | 1 | 14 | 0 | 98 | 43 | 0 | 1 | 0 | 65 | 0x1278 | 0x6bb | 0x2563bdb | 1004 | 0x1ce55a, 0x1ce5a6, 0x1ce5b3 |
| 20261211T221759Z | 2 | 1 | 157 | 156 | 1 | 14 | 0 | 98 | 43 | 0 | 1 | 0 | 65 | 0x12b0 | 0x23ec8 | 0x25888e1 | 1004 | 0x23596b, 0x23599d, 0x2359a7 |

The capture checker's costs (`BE_MVP_COSTS` in `check.txt`; recorded only, no performance claim):

| Cost | 20261211T221718Z | 20261211T221759Z |
| --- | --- | --- |
| `g0_ping_to_receipt_ticks` | 79 | 76 |
| `g0_receipt_to_pong_ticks` | 18 | 13 |
| `g0_run_ticks` | 39204481 | 39204128 |
| `g0_run_ticks_per_exit` | 249710 | 249707 |
| `g1_ping_to_receipt_ticks` | 57 | 50 |
| `g1_receipt_to_pong_ticks` | 11 | 10 |
| `g1_run_ticks` | 39209163 | 39209497 |
| `g1_run_ticks_per_exit` | 249739 | 249742 |
| `hart0_idle_permille` | 431 | 431 |
| `hart0_idle_ticks` | 17580620 | 17580272 |
| `hart0_records` | 138 | 138 |
| `hart0_run_ticks` | 40705808 | 40705389 |
| `hart0_wakes` | 2 | 2 |

- `ring_peak` 0x1278..0x12b0 against half the 0x8000-byte outbound ring, 0x4000 (BE_MVP:12, BE_MVP:01).
- run ticks 0x26d1d6d..0x26d1f10, the longest 1.696 s at 24000000 Hz, against the budget 0x100000000 (178.957 s) (BE_MVP:13 `ticks`, BE_MVP:07 `budget_ticks`).

The same in all 2 passing runs:

| Field | Value |
| --- | --- |
| alternations | 125 |
| complete_domains | 2 |
| complete_records | 138 |
| complete_wakes | 2 |
| exits_g0 | 157 |
| exits_g1 | 157 |
| g0 | 65 |
| g0_base | 14 |
| g0_dbcn_byte | 0 |
| g0_dbcn_read | 43 |
| g0_dbcn_write | 98 |
| g0_domain | 0 |
| g0_elapsed_ms | 1004 |
| g0_exits | 157 |
| g0_hart | 1 |
| g0_ipi | 1 |
| g0_lines | 65 |
| g0_refused | 0 |
| g0_ring_peak | 0x1278 |
| g0_sbi | 156 |
| g0_srst | 1 |
| g0_time | 0 |
| g1 | 65 |
| g1_base | 14 |
| g1_dbcn_byte | 0 |
| g1_dbcn_read | 43 |
| g1_dbcn_write | 98 |
| g1_domain | 1 |
| g1_elapsed_ms | 1004 |
| g1_exits | 157 |
| g1_hart | 2 |
| g1_ipi | 1 |
| g1_lines | 65 |
| g1_refused | 0 |
| g1_ring_peak | 0x12b0 |
| g1_sbi | 156 |
| g1_srst | 1 |
| g1_time | 0 |
| hart0_idle_permille | 431 |
| hart0_records | 138 |
| hart0_wakes | 2 |
| records | 138 |
| started | none |
| wakes | 2 |

Varied across them (lowest..highest):

| Field | Range |
| --- | --- |
| complete_idle_ticks | 0x10c40f0..0x10c424c |
| complete_overlap_ticks | 0x253fd13..0x253fe66 |
| complete_ticks | 0x26d1d6d..0x26d1f10 |
| g0_entered | 0x6bb..0x6c0 |
| g0_ping_to_receipt_ticks | 76..79 |
| g0_receipt_to_pong_ticks | 13..18 |
| g0_run_ticks | 39204128..39204481 |
| g0_run_ticks_per_exit | 249707..249710 |
| g0_ticks | 0x2563bdb..0x2563d41 |
| g1_entered | 0x23ec8..0x23edb |
| g1_ping_to_receipt_ticks | 50..57 |
| g1_receipt_to_pong_ticks | 10..11 |
| g1_run_ticks | 39209163..39209497 |
| g1_run_ticks_per_exit | 249739..249742 |
| g1_ticks | 0x25887a6..0x25888e1 |
| hart0_idle_ticks | 17580272..17580620 |
| hart0_run_ticks | 40705389..40705808 |
| overlap_ticks | 0x253fd13..0x253fe66 |
| shorter_ticks | 0x2563520..0x2563681 |

## te-poc runs

The te-poc scenario's own image's runs (planning/mvp-m1-plan.md, "Scenarios and the harness"), tabled as the two-guests scenario's are, with each domain's DENY lines as the capture checker counts them (`denials_g0`, `denials_g1`) and each denial's service ticks among its costs:

| Run | Toolchain | Verdict | `boot_hart` | `records` | `wakes` | `alternations` | `overlap_ticks` | `shorter_ticks` | `denials_g0` | `denials_g1` | `:13 ticks` | `:13 idle_ticks` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221855Z | gcc | PASS | 0 | 146 | 2 | 127 | 0x253febc | 0x25636ac | 1 | 2 | 0x26d2f5a | 0xdfd9c6 |
| 20261211T221939Z | clang | PASS | 0 | 146 | 2 | 127 | 0x253fdb4 | 0x25635b7 | 1 | 2 | 0x26d2e85 | 0xdfd8a6 |

Each domain's BE_MVP:12 record and BE_MVP:11 PING times, and its guest's `MVPINIT 04` `elapsed_ms` (`handoff-excerpt.log`):

| Run | `hart` | `domain` | `exits` | `sbi` | `ipi` | `base` | `time` | `dbcn_write` | `dbcn_read` | `dbcn_byte` | `srst` | `refused` | `lines` | `ring_peak` | `entered` | `ticks` | `elapsed_ms` | PING sent, received, answered |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221855Z | 1 | 0 | 162 | 160 | 1 | 14 | 0 | 102 | 43 | 0 | 1 | 0 | 67 | 0x1420 | 0x6e7 | 0x2563d93 | 1004 | 0x1ce561, 0x1ce5b0, 0x1ce5c2 |
| 20261211T221855Z | 2 | 1 | 165 | 162 | 1 | 14 | 0 | 104 | 43 | 0 | 1 | 0 | 68 | 0x1558 | 0x23ed7 | 0x2588b8f | 1004 | 0x23596f, 0x2359a1, 0x2359ac |
| 20261211T221939Z | 1 | 0 | 162 | 160 | 1 | 14 | 0 | 102 | 43 | 0 | 1 | 0 | 67 | 0x1420 | 0x6b7 | 0x2563c6e | 1004 | 0x1ce55b, 0x1ce5ac, 0x1ce5b9 |
| 20261211T221939Z | 2 | 1 | 165 | 162 | 1 | 14 | 0 | 104 | 43 | 0 | 1 | 0 | 68 | 0x1558 | 0x23eba | 0x25889df | 1004 | 0x23596c, 0x2359a2, 0x2359ac |

The capture checker's costs (`BE_MVP_COSTS` in `check.txt`; recorded only, no performance claim):

| Cost | 20261211T221855Z | 20261211T221939Z |
| --- | --- | --- |
| `g0_denial1_service_ticks` | 37 | 39 |
| `g0_ping_to_receipt_ticks` | 79 | 81 |
| `g0_receipt_to_pong_ticks` | 18 | 13 |
| `g0_run_ticks` | 39204524 | 39204279 |
| `g0_run_ticks_per_exit` | 242003 | 242001 |
| `g1_denial1_service_ticks` | 21 | 19 |
| `g1_denial2_service_ticks` | 21 | 21 |
| `g1_ping_to_receipt_ticks` | 50 | 54 |
| `g1_receipt_to_pong_ticks` | 11 | 10 |
| `g1_run_ticks` | 39210168 | 39209765 |
| `g1_run_ticks_per_exit` | 237637 | 237634 |
| `hart0_idle_permille` | 360 | 360 |
| `hart0_idle_ticks` | 14670278 | 14669990 |
| `hart0_records` | 146 | 146 |
| `hart0_run_ticks` | 40709978 | 40709765 |
| `hart0_wakes` | 2 | 2 |

- `ring_peak` 0x1420..0x1558 against half the 0x8000-byte outbound ring, 0x4000 (BE_MVP:12, BE_MVP:01).
- run ticks 0x26d2e85..0x26d2f5a, the longest 1.696 s at 24000000 Hz, against the budget 0x100000000 (178.957 s) (BE_MVP:13 `ticks`, BE_MVP:07 `budget_ticks`).

The same in all 2 passing runs:

| Field | Value |
| --- | --- |
| alternations | 127 |
| complete_domains | 2 |
| complete_records | 146 |
| complete_wakes | 2 |
| denials_g0 | 1 |
| denials_g1 | 2 |
| exits_g0 | 162 |
| exits_g1 | 165 |
| g0 | 67 |
| g0_base | 14 |
| g0_dbcn_byte | 0 |
| g0_dbcn_read | 43 |
| g0_dbcn_write | 102 |
| g0_domain | 0 |
| g0_elapsed_ms | 1004 |
| g0_exits | 162 |
| g0_hart | 1 |
| g0_ipi | 1 |
| g0_lines | 67 |
| g0_refused | 0 |
| g0_ring_peak | 0x1420 |
| g0_sbi | 160 |
| g0_srst | 1 |
| g0_time | 0 |
| g1 | 68 |
| g1_base | 14 |
| g1_dbcn_byte | 0 |
| g1_dbcn_read | 43 |
| g1_dbcn_write | 104 |
| g1_denial2_service_ticks | 21 |
| g1_domain | 1 |
| g1_elapsed_ms | 1004 |
| g1_exits | 165 |
| g1_hart | 2 |
| g1_ipi | 1 |
| g1_lines | 68 |
| g1_refused | 0 |
| g1_ring_peak | 0x1558 |
| g1_sbi | 162 |
| g1_srst | 1 |
| g1_time | 0 |
| hart0_idle_permille | 360 |
| hart0_records | 146 |
| hart0_wakes | 2 |
| records | 146 |
| started | none |
| wakes | 2 |

Varied across them (lowest..highest):

| Field | Range |
| --- | --- |
| complete_idle_ticks | 0xdfd8a6..0xdfd9c6 |
| complete_overlap_ticks | 0x253fdb4..0x253febc |
| complete_ticks | 0x26d2e85..0x26d2f5a |
| g0_denial1_service_ticks | 37..39 |
| g0_entered | 0x6b7..0x6e7 |
| g0_ping_to_receipt_ticks | 79..81 |
| g0_receipt_to_pong_ticks | 13..18 |
| g0_run_ticks | 39204279..39204524 |
| g0_run_ticks_per_exit | 242001..242003 |
| g0_ticks | 0x2563c6e..0x2563d93 |
| g1_denial1_service_ticks | 19..21 |
| g1_entered | 0x23eba..0x23ed7 |
| g1_ping_to_receipt_ticks | 50..54 |
| g1_receipt_to_pong_ticks | 10..11 |
| g1_run_ticks | 39209765..39210168 |
| g1_run_ticks_per_exit | 237634..237637 |
| g1_ticks | 0x25889df..0x2588b8f |
| hart0_idle_ticks | 14669990..14670278 |
| hart0_run_ticks | 40709765..40709978 |
| overlap_ticks | 0x253fdb4..0x253febc |
| shorter_ticks | 0x25635b7..0x25636ac |

## Denials on K3

For each te-poc run, each of hart 0's `BE_MVP:DENY` lines (`result.json`) beside its guest's `MVPINIT 08 DENIED` report (`handoff-excerpt.log`) and the expected denial (`denials` in the run's expectation), paired as tests/check-capture.py pairs them (planning/mvp-m1-plan.md, "The denial log against the guests' reports"): for each domain, its i-th DENY line in capture order, its guest's i-th report, and the i-th expected denial; `-` marks one a run lacks. `ticks` is the exit's time since the barrier and `service` the post's time minus the exit's (planning/mvp-m1-plan.md, "Markers"). The plan records these as VU-mode accesses through Linux's VS stage, whose `htinst` M0's probe, run in VS mode with `vsatp` Bare, did not record (planning/mvp-m1-plan.md, "Platform record"). Equal and Differs sort the checker's rule 2 comparisons: `gpa`, the line's, the report's, and the expected one's; `htval`, the expected GPA >> 2; `stval=va`; and `sepc=pc`.

### `20261211T221855Z` (gcc, PASS; `mvp/scenario/te-poc/expect/te-poc.json`)

| Domain | `hart` | `seq` | `kind` | `cause` | `injected` | `gpa` | `htval` | `htinst` | `stval` | `sepc` | `vsstatus` | `vstvec` | `ticks` | `service` | Guest `n` | Guest `kind` | Guest `gpa` | Guest `va` | Guest `pc` | Guest `signo` | Guest `code` | Guest `observed` | Guest `unchanged` | Expected | Equal | Differs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 | 1 | unmapped | 0x15 | 0x5 | 0x84001000 | 0x21000400 | 0x3303 | 0x3f7f90a000 | 0x127ec | 0x200000022 | 0xffffffff800da8fc | 0x80c53 | 0x25 | 1 | load | 0x84001000 | 0x3f7f90a000 | 0x127ec | 11 | 2 | 1 | - | load unmapped 0x84001000 | `gpa`, `htval`, `stval=va`, `sepc=pc` | - |
| 1 | 2 | 1 | read-only | 0x17 | 0x7 | 0x84000ff8 | 0x210003fe | 0x3023 | 0x3fb69d1ff8 | 0x127f8 | 0x200000022 | 0xffffffff800da8fc | 0xa5749 | 0x15 | 1 | store | 0x84000ff8 | 0x3fb69d1ff8 | 0x127f8 | 11 | 2 | 1 | 1 | store read-only 0x84000ff8 | `gpa`, `htval`, `stval=va`, `sepc=pc` | - |
| 1 | 2 | 2 | unmapped | 0x15 | 0x5 | 0x90000000 | 0x24000000 | 0x3303 | 0x3fb69d0000 | 0x127ec | 0x200000022 | 0xffffffff800da8fc | 0xa5b50 | 0x15 | 2 | load | 0x90000000 | 0x3fb69d0000 | 0x127ec | 11 | 2 | 1 | - | load unmapped 0x90000000 | `gpa`, `htval`, `stval=va`, `sepc=pc` | - |

### `20261211T221939Z` (clang, PASS; `mvp/scenario/te-poc/expect/te-poc.json`)

| Domain | `hart` | `seq` | `kind` | `cause` | `injected` | `gpa` | `htval` | `htinst` | `stval` | `sepc` | `vsstatus` | `vstvec` | `ticks` | `service` | Guest `n` | Guest `kind` | Guest `gpa` | Guest `va` | Guest `pc` | Guest `signo` | Guest `code` | Guest `observed` | Guest `unchanged` | Expected | Equal | Differs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 1 | 1 | unmapped | 0x15 | 0x5 | 0x84001000 | 0x21000400 | 0x3303 | 0x3f9b2e5000 | 0x127ec | 0x200000022 | 0xffffffff800da8fc | 0x80bb9 | 0x27 | 1 | load | 0x84001000 | 0x3f9b2e5000 | 0x127ec | 11 | 2 | 1 | - | load unmapped 0x84001000 | `gpa`, `htval`, `stval=va`, `sepc=pc` | - |
| 1 | 2 | 1 | read-only | 0x17 | 0x7 | 0x84000ff8 | 0x210003fe | 0x3023 | 0x3fbf5c2ff8 | 0x127f8 | 0x200000022 | 0xffffffff800da8fc | 0xa5584 | 0x13 | 1 | store | 0x84000ff8 | 0x3fbf5c2ff8 | 0x127f8 | 11 | 2 | 1 | 1 | store read-only 0x84000ff8 | `gpa`, `htval`, `stval=va`, `sepc=pc` | - |
| 1 | 2 | 2 | unmapped | 0x15 | 0x5 | 0x90000000 | 0x24000000 | 0x3303 | 0x3fbf5c1000 | 0x127ec | 0x200000022 | 0xffffffff800da8fc | 0xa5977 | 0x15 | 2 | load | 0x90000000 | 0x3fbf5c1000 | 0x127ec | 11 | 2 | 1 | - | load unmapped 0x90000000 | `gpa`, `htval`, `stval=va`, `sepc=pc` | - |

Of the 6 DENY lines, 6 reports, and 6 expected denials in the 2 runs, 6 DENY lines have their report: `gpa` equal in 6, `htval` the expected GPA >> 2 in 6, `stval=va` in 6, and `sepc=pc` in 6. `htinst` by the guest's `kind`: `load` `0x3303` in 4; `store` `0x3023` in 2.

## The channel

Each run of a scenario with a channel (its expectation names an authority report, which must have the SHA-256 the expectation names): hart 0's `BE_MVP:03 CHANNEL_CHECKED` and `BE_MVP:05 CHANNEL_CLEARED` lines (`result.json`) and its guests' `MVPINIT 07 CHANNEL` lines (`handoff-excerpt.log`); `-` marks a line a run lacks. The report's channel, derived as tests/check-capture.py derives it (planning/mvp-m1-plan.md, "The channel and the report"): the domains of its `send` and `receive` grants; the GPA and size of its memory grants and the object's HPA; each endpoint's leaf, (HPA >> 12) << 10 with its grant's derived flags; and `identity.configuration_identity`:

| Report | `channel` | `writer` | `reader` | `gpa` | `hpa` | `bytes` | `writer_pte` | `reader_pte` | `config` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `mvp/scenario/te-poc/authority-report.json` | channel0 | 0 | 1 | 0x84000000 | 0x118000000 | 0x1000 | 0x460000d7 | 0x46000053 | 5c9678f15a7e9906b5822b7e1fe4642c7b16d53970a3e82a18f6f167af7ac551 |

Each run's `CHANNEL_CHECKED` line, and the fields that differ from its report's (every field above but `channel`, a name in the report and an index in the line):

| Run | Image | `channel` | `writer` | `reader` | `gpa` | `hpa` | `bytes` | `level0` | `writer_pte` | `reader_pte` | `config` | Differs from the report's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221855Z | te-poc | 0 | 0 | 1 | 0x84000000 | 0x118000000 | 0x1000 | 0x102039000,0x102041000 | 0x460000d7 | 0x46000053 | 5c9678f15a7e9906b5822b7e1fe4642c7b16d53970a3e82a18f6f167af7ac551 | none |
| 20261211T221939Z | te-poc | 0 | 0 | 1 | 0x84000000 | 0x118000000 | 0x1000 | 0x102039000,0x102041000 | 0x460000d7 | 0x46000053 | 5c9678f15a7e9906b5822b7e1fe4642c7b16d53970a3e82a18f6f167af7ac551 | none |
| 20261211T222200Z | reader-write | - | - | - | - | - | - | - | - | - | - | - |
| 20261211T222239Z | no-inject | 0 | 0 | 1 | 0x84000000 | 0x118000000 | 0x1000 | 0x102039000,0x102041000 | 0x460000d7 | 0x46000053 | 5c9678f15a7e9906b5822b7e1fe4642c7b16d53970a3e82a18f6f167af7ac551 | none |

Each run's `CHANNEL_CLEARED` line:

| Run | Image | `channel` | `hpa` | `bytes` | `ticks` |
| --- | --- | --- | --- | --- | --- |
| 20261211T221855Z | te-poc | 0 | 0x118000000 | 0x1000 | 0x1d |
| 20261211T221939Z | te-poc | 0 | 0x118000000 | 0x1000 | 0x17 |
| 20261211T222200Z | reader-write | - | - | - | - |
| 20261211T222239Z | no-inject | 0 | 0x118000000 | 0x1000 | 0x2c |

Each guest's `MVPINIT 07 CHANNEL` line, and whether its run's writer's and reader's digests are equal (where it has one line of each):

| Run | Domain | `role` | `gpa` | `bytes` | `digest` | `flag` | `polls` | `match` | Writer's and reader's digests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221855Z | 0 | writer | 0x84000000 | 4088 | 0xeacaea8433f5c641 | 0x42454d314348414e | - | - | equal |
| 20261211T221855Z | 1 | reader | 0x84000000 | 4088 | 0xeacaea8433f5c641 | - | 1 | 1 | equal |
| 20261211T221939Z | 0 | writer | 0x84000000 | 4088 | 0xeacaea8433f5c641 | 0x42454d314348414e | - | - | equal |
| 20261211T221939Z | 1 | reader | 0x84000000 | 4088 | 0xeacaea8433f5c641 | - | 1 | 1 | equal |
| 20261211T222200Z | - | - | - | - | - | - | - | - | - |
| 20261211T222239Z | 0 | writer | 0x84000000 | 4088 | 0xeacaea8433f5c641 | 0x42454d314348414e | - | - | equal |
| 20261211T222239Z | 1 | reader | 0x84000000 | 4088 | 0xeacaea8433f5c641 | - | 1 | 1 | equal |

Of the 3 `CHANNEL_CHECKED` lines, 3 show their report's configuration identity, and 3 differ from their report's channel in no field compared. The writer's and the reader's digests are equal in 3 of the 3 runs with one line of each.

## anchor runs

The anchor scenario's own image's runs (planning/mvp-m2-plan.md, "Scenarios and the harness"), tabled as the two-guests scenario's are, with each domain's DENY lines and its requests on hart 0 as the capture checker counts them (`mgmt_g0`, `mgmt_g1`), and each denial's and request's service ticks among its costs (the protected domain ends by termination, so only the host has a `DOMAIN_SHUTDOWN` record):

| Run | Toolchain | Verdict | `boot_hart` | `records` | `wakes` | `alternations` | `overlap_ticks` | `shorter_ticks` | `denials_g0` | `denials_g1` | `mgmt_g0` | `mgmt_g1` | `:13 ticks` | `:13 idle_ticks` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | gcc | PASS | 0 | 174 | 16 | 122 | 0x33a5217 | 0x33a5217 | 4 | 1 | 13 | 2 | 0x59b4fb4 | 0x3acde0e |
| 20261211T222112Z | clang | PASS | 0 | 174 | 16 | 122 | 0x33a52de | 0x33a52de | 4 | 1 | 13 | 2 | 0x59b507c | 0x3acdf37 |

Each domain's BE_MVP:12 record and BE_MVP:11 PING times, and its guest's `MVPINIT 04` `elapsed_ms` (`handoff-excerpt.log`):

| Run | `hart` | `domain` | `exits` | `sbi` | `ipi` | `base` | `time` | `dbcn_write` | `dbcn_read` | `dbcn_byte` | `srst` | `refused` | `lines` | `ring_peak` | `entered` | `ticks` | `elapsed_ms` | PING sent, received, answered |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | 1 | 0 | 247 | 242 | 1 | 14 | 0 | 137 | 76 | 0 | 1 | 1 | 83 | 0x1728 | 0x6c3 | 0x590699b | 1003 | 0x1ce55d, 0x1ce5b4, 0x1ce5c0 |
| 20261211T222112Z | 1 | 0 | 247 | 242 | 1 | 14 | 0 | 137 | 76 | 0 | 1 | 1 | 83 | 0x1728 | 0x6d8 | 0x5906ac6 | 1003 | 0x1ce55c, 0x1ce5b1, 0x1ce5bf |

The capture checker's costs (`BE_MVP_COSTS` in `check.txt`; recorded only, no performance claim):

| Cost | 20261211T222020Z | 20261211T222112Z |
| --- | --- | --- |
| `g0_denial1_service_ticks` | 33 | 41 |
| `g0_denial2_service_ticks` | 20 | 19 |
| `g0_denial3_service_ticks` | 15 | 15 |
| `g0_denial4_service_ticks` | 15 | 15 |
| `g0_mgmt10_service_ticks` | 239445 | 239456 |
| `g0_mgmt11_service_ticks` | 241544 | 241551 |
| `g0_mgmt12_service_ticks` | 541263 | 541272 |
| `g0_mgmt13_service_ticks` | 331374 | 331292 |
| `g0_mgmt1_service_ticks` | 2714086 | 2713798 |
| `g0_mgmt2_service_ticks` | 351417 | 351400 |
| `g0_mgmt3_service_ticks` | 366258 | 366269 |
| `g0_mgmt4_service_ticks` | 459833 | 459847 |
| `g0_mgmt5_service_ticks` | 239441 | 239453 |
| `g0_mgmt6_service_ticks` | 239422 | 239428 |
| `g0_mgmt7_service_ticks` | 239448 | 239464 |
| `g0_mgmt8_service_ticks` | 239455 | 239462 |
| `g0_mgmt9_service_ticks` | 239378 | 239379 |
| `g0_ping_to_receipt_ticks` | 87 | 85 |
| `g0_receipt_to_pong_ticks` | 12 | 14 |
| `g0_run_ticks` | 93348568 | 93348846 |
| `g0_run_ticks_per_exit` | 377929 | 377930 |
| `g1_denial1_service_ticks` | 23 | 28 |
| `g1_mgmt1_service_ticks` | 21620415 | 21619720 |
| `g1_mgmt2_service_ticks` | 1499091 | 1499100 |
| `g1_ping_in_mgmt_wait` | 1 | 1 |
| `g1_ping_mgmt_seq` | 1 | 1 |
| `g1_ping_to_receipt_ticks` | 51 | 58 |
| `g1_receipt_to_pong_ticks` | 0 | 0 |
| `g1_run_ticks` | 54153751 | 54153950 |
| `g1_run_ticks_per_exit` | 410255 | 410257 |
| `hart0_idle_permille` | 655 | 655 |
| `hart0_idle_ticks` | 61660686 | 61660983 |
| `hart0_records` | 174 | 174 |
| `hart0_run_ticks` | 94064564 | 94064764 |
| `hart0_wakes` | 16 | 16 |

- `ring_peak` 0x1728 against half the 0x8000-byte outbound ring, 0x4000 (BE_MVP:12, BE_MVP:01).
- run ticks 0x59b4fb4..0x59b507c, the longest 3.919 s at 24000000 Hz, against the budget 0x100000000 (178.957 s) (BE_MVP:13 `ticks`, BE_MVP:07 `budget_ticks`).

The same in all 2 passing runs:

| Field | Value |
| --- | --- |
| alternations | 122 |
| complete_domains | 2 |
| complete_records | 174 |
| complete_wakes | 16 |
| denials_g0 | 4 |
| denials_g1 | 1 |
| exits_g0 | 247 |
| exits_g1 | 132 |
| g0 | 83 |
| g0_base | 14 |
| g0_dbcn_byte | 0 |
| g0_dbcn_read | 76 |
| g0_dbcn_write | 137 |
| g0_denial3_service_ticks | 15 |
| g0_denial4_service_ticks | 15 |
| g0_domain | 0 |
| g0_elapsed_ms | 1003 |
| g0_exits | 247 |
| g0_hart | 1 |
| g0_ipi | 1 |
| g0_lines | 83 |
| g0_refused | 1 |
| g0_ring_peak | 0x1728 |
| g0_sbi | 242 |
| g0_srst | 1 |
| g0_time | 0 |
| g1 | 62 |
| g1_ping_in_mgmt_wait | 1 |
| g1_ping_mgmt_seq | 1 |
| g1_receipt_to_pong_ticks | 0 |
| hart0_idle_permille | 655 |
| hart0_records | 174 |
| hart0_wakes | 16 |
| mgmt_g0 | 13 |
| mgmt_g1 | 2 |
| records | 174 |
| started | none |
| wakes | 16 |

Varied across them (lowest..highest):

| Field | Range |
| --- | --- |
| complete_idle_ticks | 0x3acde0e..0x3acdf37 |
| complete_overlap_ticks | 0x33a5217..0x33a52de |
| complete_ticks | 0x59b4fb4..0x59b507c |
| g0_denial1_service_ticks | 33..41 |
| g0_denial2_service_ticks | 19..20 |
| g0_entered | 0x6c3..0x6d8 |
| g0_mgmt10_service_ticks | 239445..239456 |
| g0_mgmt11_service_ticks | 241544..241551 |
| g0_mgmt12_service_ticks | 541263..541272 |
| g0_mgmt13_service_ticks | 331292..331374 |
| g0_mgmt1_service_ticks | 2713798..2714086 |
| g0_mgmt2_service_ticks | 351400..351417 |
| g0_mgmt3_service_ticks | 366258..366269 |
| g0_mgmt4_service_ticks | 459833..459847 |
| g0_mgmt5_service_ticks | 239441..239453 |
| g0_mgmt6_service_ticks | 239422..239428 |
| g0_mgmt7_service_ticks | 239448..239464 |
| g0_mgmt8_service_ticks | 239455..239462 |
| g0_mgmt9_service_ticks | 239378..239379 |
| g0_ping_to_receipt_ticks | 85..87 |
| g0_receipt_to_pong_ticks | 12..14 |
| g0_run_ticks | 93348568..93348846 |
| g0_run_ticks_per_exit | 377929..377930 |
| g0_ticks | 0x590699b..0x5906ac6 |
| g1_denial1_service_ticks | 23..28 |
| g1_mgmt1_service_ticks | 21619720..21620415 |
| g1_mgmt2_service_ticks | 1499091..1499100 |
| g1_ping_to_receipt_ticks | 51..58 |
| g1_run_ticks | 54153751..54153950 |
| g1_run_ticks_per_exit | 410255..410257 |
| hart0_idle_ticks | 61660686..61660983 |
| hart0_run_ticks | 94064564..94064764 |
| overlap_ticks | 0x33a5217..0x33a52de |
| shorter_ticks | 0x33a5217..0x33a52de |

## The pages

Each run of a scenario with pages (planning/mvp-m2-plan.md, "Markers"): hart 0's `BE_MVP:03 PAGE_CHECKED` lines (`result.json`) beside its report's pages, derived as tests/check-capture.py derives them (a channel page's `send` and `receive` grants' domains, a secret page's one reader; its memory grants' GPA and size and its object's HPA; each end's leaf, (HPA >> 12) << 10 with its grant's derived flags; and `identity.configuration_identity`):

| Report | `page` | Name | `kind` | `writer` | `reader` | `gpa` | `hpa` | `bytes` | `writer_pte` | `reader_pte` | `config` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `mvp/scenario/anchor/authority-report.json` | 0 | request_page | channel | 0 | 1 | 0x84000000 | 0x118000000 | 0x1000 | 0x460000d7 | 0x46000053 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 |
| `mvp/scenario/anchor/authority-report.json` | 1 | response_page | channel | 1 | 0 | 0x84001000 | 0x118001000 | 0x1000 | 0x460004d7 | 0x46000453 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 |
| `mvp/scenario/anchor/authority-report.json` | 2 | secret_page | secret | - | 1 | 0x84002000 | 0x118002000 | 0x1000 | - | 0x46000853 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 |

Each run's `PAGE_CHECKED` line for each page, and the fields that differ from its report's (`-` marks a line a run lacks: a page check that refused prints none):

| Run | Image | `page` | `kind` | `writer` | `reader` | `gpa` | `hpa` | `bytes` | `writer_pte` | `reader_pte` | `config` | Differs from the report's |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | anchor | 0 | channel | 0 | 1 | 0x84000000 | 0x118000000 | 0x1000 | 0x460000d7 | 0x46000053 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 | none |
| 20261211T222020Z | anchor | 1 | channel | 1 | 0 | 0x84001000 | 0x118001000 | 0x1000 | 0x460004d7 | 0x46000453 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 | none |
| 20261211T222020Z | anchor | 2 | secret | - | 1 | 0x84002000 | 0x118002000 | 0x1000 | - | 0x46000853 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 | none |
| 20261211T222112Z | anchor | 0 | channel | 0 | 1 | 0x84000000 | 0x118000000 | 0x1000 | 0x460000d7 | 0x46000053 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 | none |
| 20261211T222112Z | anchor | 1 | channel | 1 | 0 | 0x84001000 | 0x118001000 | 0x1000 | 0x460004d7 | 0x46000453 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 | none |
| 20261211T222112Z | anchor | 2 | secret | - | 1 | 0x84002000 | 0x118002000 | 0x1000 | - | 0x46000853 | 769c374673a977e477e42d164274102052c2006ba0d4a6a1b03c40d932c610f4 | none |

Each run's `PAGE_CLEARED` and `SECRET_PLACED` lines (the secret page's address and bytes, never its contents):

| Run | Image | Line | `page` | `hpa` | `bytes` | `ticks` |
| --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | anchor | PAGE_CLEARED | 0 | 0x118000000 | 0x1000 | 0x16e |
| 20261211T222020Z | anchor | PAGE_CLEARED | 1 | 0x118001000 | 0x1000 | 0x167 |
| 20261211T222020Z | anchor | SECRET_PLACED | 2 | 0x118002000 | 0x20 | 0x16c |
| 20261211T222112Z | anchor | PAGE_CLEARED | 0 | 0x118000000 | 0x1000 | 0x111 |
| 20261211T222112Z | anchor | PAGE_CLEARED | 1 | 0x118001000 | 0x1000 | 0x10d |
| 20261211T222112Z | anchor | SECRET_PLACED | 2 | 0x118002000 | 0x20 | 0x10e |

Of the 6 `PAGE_CHECKED` lines, 6 differ from their report's page in no field compared.

## Management requests

Each of hart 0's `BE_MVP:MGMT` lines (`result.json`; planning/mvp-m2-plan.md, Q3, Q14): the requester and its state (`running`, unless one of hart 0's transitions before the line says otherwise), the function, the target as the guest named it, the result and its SBI name, the target's state the line shows after the request (`-` for none), the request's ticks since the barrier, and `service`, the answer's time minus the request's, in ticks and milliseconds; beside its guest's report of the call (`handoff-excerpt.log`; a burst line stands for its count of calls), paired in order as tests/check-capture.py pairs them; then each call its hart answered alone, which hart 0 never logs:

| Run | Image | Requester | Its state | `seq` | `fid` | `target` | `result` | SBI | `target_state` | `ticks` | `service` | ms | The guest's report |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | anchor | G1 (hart 2) | running | 1 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0xa66c5 | 0x149e6bf | 900.851 | MVPINIT 10 MGMT fid=terminate target=0 result=-4 |
| 20261211T222020Z | anchor | G1 (hart 2) | running | 2 | pause | 0 | -4 | SBI_ERR_DENIED | - | 0x154592a | 0x16dfd3 | 62.462 | MVPINIT 10 MGMT fid=pause target=0 result=-4 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 1 | pause | 0 | -4 | SBI_ERR_DENIED | - | 0x17040c0 | 0x2969e6 | 113.087 | MVPINIT 10 MGMT fid=pause target=0 result=-4 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 2 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x199ad41 | 0x55cb9 | 14.642 | MVPINIT 10 MGMT fid=terminate target=0 result=-4 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 3 | pause | 2 | -3 | SBI_ERR_INVALID_PARAM | - | 0x19f0b94 | 0x596b2 | 15.261 | MVPINIT 10 MGMT fid=pause target=2 result=-3 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 4 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1a4a48a | 0x70439 | 19.160 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 5 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1aba965 | 0x3a751 | 9.977 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 6 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1af5157 | 0x3a73e | 9.976 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 7 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1b2f91a | 0x3a758 | 9.977 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 8 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1b6a0f4 | 0x3a75f | 9.977 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 9 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1ba4920 | 0x3a712 | 9.974 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 10 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1bdf0ba | 0x3a755 | 9.977 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 11 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1c19891 | 0x3af88 | 10.064 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 12 | pause | 1 | 0 | SBI_SUCCESS | paused | 0x1c54985 | 0x8424f | 22.553 | MVPINIT 10 MGMT fid=pause target=1 result=0 |
| 20261211T222020Z | anchor | G0 (hart 1) | running | 13 | terminate | 1 | 0 | SBI_SUCCESS | terminated | 0x33c368a | 0x50e6e | 13.807 | MVPINIT 10 MGMT fid=terminate target=1 result=0 |
| 20261211T222020Z | anchor | G0 | running | - | 7 | 1 | -2 | SBI_ERR_NOT_SUPPORTED | - | - | - | - | MVPINIT 10 MGMT fid=7 target=1 result=-2 |
| 20261211T222112Z | anchor | G1 (hart 2) | running | 1 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0xa6978 | 0x149e408 | 900.822 | MVPINIT 10 MGMT fid=terminate target=0 result=-4 |
| 20261211T222112Z | anchor | G1 (hart 2) | running | 2 | pause | 0 | -4 | SBI_ERR_DENIED | - | 0x154591e | 0x16dfdc | 62.462 | MVPINIT 10 MGMT fid=pause target=0 result=-4 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 1 | pause | 0 | -4 | SBI_ERR_DENIED | - | 0x17041db | 0x2968c6 | 113.075 | MVPINIT 10 MGMT fid=pause target=0 result=-4 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 2 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x199ad4e | 0x55ca8 | 14.642 | MVPINIT 10 MGMT fid=terminate target=0 result=-4 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 3 | pause | 2 | -3 | SBI_ERR_INVALID_PARAM | - | 0x19f0b82 | 0x596bd | 15.261 | MVPINIT 10 MGMT fid=pause target=2 result=-3 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 4 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1a4a479 | 0x70447 | 19.160 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 5 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1aba958 | 0x3a75d | 9.977 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 6 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1af514d | 0x3a744 | 9.976 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 7 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1b2f905 | 0x3a768 | 9.978 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 8 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1b6a0eb | 0x3a766 | 9.978 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 9 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1ba491a | 0x3a713 | 9.974 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 10 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1bdf0ad | 0x3a760 | 9.977 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 11 | terminate | 0 | -4 | SBI_ERR_DENIED | - | 0x1c19883 | 0x3af8f | 10.065 | MVPINIT 10 MGMT burst=8 fid=terminate target=0 results=-4x8 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 12 | pause | 1 | 0 | SBI_SUCCESS | paused | 0x1c5497d | 0x84258 | 22.553 | MVPINIT 10 MGMT fid=pause target=1 result=0 |
| 20261211T222112Z | anchor | G0 (hart 1) | running | 13 | terminate | 1 | 0 | SBI_SUCCESS | terminated | 0x33c37a9 | 0x50e1c | 13.804 | MVPINIT 10 MGMT fid=terminate target=1 result=0 |
| 20261211T222112Z | anchor | G0 | running | - | 7 | 1 | -2 | SBI_ERR_NOT_SUPPORTED | - | - | - | - | MVPINIT 10 MGMT fid=7 target=1 result=-2 |

### The IPI probe in a management wait

Each anchor run's `BE_MVP:11 IPI_PROBE` lines (`result.json`) beside the capture checker's costs (`BE_MVP_COSTS` in `check.txt`; planning/mvp-m2-plan.md, Plan revision M2-A): a domain hart that waits in HS for hart 0's answer to its management request serves a PING it finds meanwhile, and its PONG shows `spv=0`; the checker admits that only where the probe's `received` lies inside `[ticks, ticks + service]` of a `BE_MVP:MGMT` line of the same hart, and then records `g<d>_ping_in_mgmt_wait=1` and that request's `g<d>_ping_mgmt_seq`, whose line gives the wait below. Ticks since the barrier, and milliseconds at the platform's timebase:

| Run | Toolchain | Domain | `sent` | `received` | `answered` | `spv` | In a wait | `seq` | `fid` | Wait `ticks` | `service` | `received` - `ticks` | `received` (ms) | Wait (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | gcc | G1 (hart 2) | 0x23596e | 0x2359a1 | 0x2359a1 | 0 | 1 | 1 | terminate | 0xa66c5 | 0x149e6bf | 0x18f2dc | 96.529 | 28.403..929.254 |
| 20261211T222020Z | gcc | G0 (hart 1) | 0x1ce55d | 0x1ce5b4 | 0x1ce5c0 | 1 | - | - | - | - | - | - | 78.909 | - |
| 20261211T222112Z | clang | G1 (hart 2) | 0x23596e | 0x2359a8 | 0x2359a8 | 0 | 1 | 1 | terminate | 0xa6978 | 0x149e408 | 0x18f030 | 96.530 | 28.432..929.253 |
| 20261211T222112Z | clang | G0 (hart 1) | 0x1ce55c | 0x1ce5b1 | 0x1ce5bf | 1 | - | - | - | - | - | - | 78.909 | - |

Observed: a probe served inside a management wait in 2 of the 2 anchor runs: `20261211T222020Z` G1 (hart 2), `received=0x2359a1` (96.529 ms) inside request 1's (`terminate`) wait, `ticks=0xa66c5` `service=0x149e6bf` (28.403..929.254 ms), its PONG `spv=0`; `20261211T222112Z` G1 (hart 2), `received=0x2359a8` (96.530 ms) inside request 1's (`terminate`) wait, `ticks=0xa6978` `service=0x149e408` (28.432..929.253 ms), its PONG `spv=0`. Of the 4 probes, 2 show `spv=1`.

## Paused and terminated

Each `BE_MVP:12 DOMAIN_PAUSED` and `DOMAIN_TERMINATED` line (`result.json`; planning/mvp-m2-plan.md, Q4, Q15), with its exit count and, for a terminated domain that was paused, whether the count is the one it had paused with:

| Run | Image | Transition | `hart` | `domain` | `by` | `exits` | `sha256` | `ticks` | ms | Exits as when paused |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | anchor | DOMAIN_PAUSED | 2 | 1 | 0 | 132 | - | 0x1cb4231 | 1254.082 | - |
| 20261211T222020Z | anchor | DOMAIN_TERMINATED | 2 | 1 | 0 | 132 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 0x33c90da | 2262.537 | equal |
| 20261211T222112Z | anchor | DOMAIN_PAUSED | 2 | 1 | 0 | 132 | - | 0x1cb4228 | 1254.082 | - |
| 20261211T222112Z | anchor | DOMAIN_TERMINATED | 2 | 1 | 0 | 132 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 0x33c91a4 | 2262.546 | equal |

## Requests and responses

Each request's digest as the requester (`MVPINIT 09 REQUEST`) and the server (`MVPINIT 09 RESPONSE`) print it (`handoff-excerpt.log`), beside the offline HMAC-SHA-256 (the expectation's `requests`; planning/mvp-m2-plan.md, Q6, Q8); `timeout=1` is the unanswered request's, `-` a line a run lacks:

| Run | Image | `n` | Requester's | Server's | Offline | All three |
| --- | --- | --- | --- | --- | --- | --- |
| 20261211T222020Z | anchor | 1 | cfa178e1a716ea360e7828e40d6d23fb0df925efc7d64693424ddfe8a0770251 | cfa178e1a716ea360e7828e40d6d23fb0df925efc7d64693424ddfe8a0770251 | cfa178e1a716ea360e7828e40d6d23fb0df925efc7d64693424ddfe8a0770251 | equal |
| 20261211T222020Z | anchor | 2 | 42c71c0db59009c19a93706addf15eff8c69c4452ed73c3abfea90b761b0aafc | 42c71c0db59009c19a93706addf15eff8c69c4452ed73c3abfea90b761b0aafc | 42c71c0db59009c19a93706addf15eff8c69c4452ed73c3abfea90b761b0aafc | equal |
| 20261211T222020Z | anchor | 3 | 6c3197da22d3a0797ae901b5b72d996e562b6a96bad43cd0173efa1e4767ea97 | 6c3197da22d3a0797ae901b5b72d996e562b6a96bad43cd0173efa1e4767ea97 | 6c3197da22d3a0797ae901b5b72d996e562b6a96bad43cd0173efa1e4767ea97 | equal |
| 20261211T222020Z | anchor | 4 | 7ab0b990238029fe6b09d19e7d2c60090327da81450136ac0a11caf89b34e12b | 7ab0b990238029fe6b09d19e7d2c60090327da81450136ac0a11caf89b34e12b | 7ab0b990238029fe6b09d19e7d2c60090327da81450136ac0a11caf89b34e12b | equal |
| 20261211T222020Z | anchor | 5 | timeout=1 | - | unanswered | - |
| 20261211T222112Z | anchor | 1 | cfa178e1a716ea360e7828e40d6d23fb0df925efc7d64693424ddfe8a0770251 | cfa178e1a716ea360e7828e40d6d23fb0df925efc7d64693424ddfe8a0770251 | cfa178e1a716ea360e7828e40d6d23fb0df925efc7d64693424ddfe8a0770251 | equal |
| 20261211T222112Z | anchor | 2 | 42c71c0db59009c19a93706addf15eff8c69c4452ed73c3abfea90b761b0aafc | 42c71c0db59009c19a93706addf15eff8c69c4452ed73c3abfea90b761b0aafc | 42c71c0db59009c19a93706addf15eff8c69c4452ed73c3abfea90b761b0aafc | equal |
| 20261211T222112Z | anchor | 3 | 6c3197da22d3a0797ae901b5b72d996e562b6a96bad43cd0173efa1e4767ea97 | 6c3197da22d3a0797ae901b5b72d996e562b6a96bad43cd0173efa1e4767ea97 | 6c3197da22d3a0797ae901b5b72d996e562b6a96bad43cd0173efa1e4767ea97 | equal |
| 20261211T222112Z | anchor | 4 | 7ab0b990238029fe6b09d19e7d2c60090327da81450136ac0a11caf89b34e12b | 7ab0b990238029fe6b09d19e7d2c60090327da81450136ac0a11caf89b34e12b | 7ab0b990238029fe6b09d19e7d2c60090327da81450136ac0a11caf89b34e12b | equal |
| 20261211T222112Z | anchor | 5 | timeout=1 | - | unanswered | - |

Of the 8 requests both sides printed, 8 show the offline digest on both.

## Console input on K3

The console tool's typing into the MVP under board policy item 8 (Plan revision S3-C; planning/mvp-m7-plan.md, D-11 and D-12), from each run's own records: diagnostic bring-up facts for this board's firmware console and the typing path, not hardware validation. The operator at the console and the typing tool are trusted inputs (the claim's required limit).

### The typed characterization

Not run in this record (M7's record holds the board's).

### The typed sessions

Each session typed into a shell image's run (tools/k3-console.sh guest-type, a fresh nonce each): its file, its steps and the keys in `typed.txt`, hart 0's `BE_MVP:15` grants, `:16` focus lines, and `:17` drops, and the capture checker's `:18` accounting (bytes read, each domain's delivered, the drops by reason), the bytes read beside the keys typed:

| Run | Image | Toolchain | Verdict | Session | SHA-256 | Steps | Keys typed | `:15` grants | `:16` lines | `:17` drops | `:18` read | Delivered | Dropped | Read and keys |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T222320Z | two-guests-shell | gcc | PASS | shell.json | 06ccc1f53a0e | 16 | 100 | g0,g1 | 5 | bad-sequence | 100 | g0=43,g1=46 | bad-sequence:1 | equal |

## The measurement log

Each run's log as the capture checker rebuilt it from hart 0's `BE_MVP:19` and `:20` lines and compared it with the image's reference manifest (`result.json`'s log; `check.txt`'s `BE_MVP_LOG` lines; mvp/docs/log-profile.md): 13 of the record's 13 runs. Each register is printed at the barrier and before the terminal line, and replayed from the records by the checker, a value labelled unprotected; the registers are software values in hart 0's memory, not PCRs, and the log is a local identity, not evidence of the bytes after the point of measurement. Per image, the values its runs show:

| Image | Toolchain | Runs | `r0` | `r1` | `r2` | `r3` |
| --- | --- | --- | --- | --- | --- | --- |
| anchor | clang | 1 | one: 8cf8e86b0f167c09 | one: cc91394b7550f609 | one: 5e09164474def54f | one: 3d803ea2a1fd16ee |
| anchor | gcc | 1 | one: 4c839143e2998af0 | one: cc91394b7550f609 | one: 5e09164474def54f | one: 3d803ea2a1fd16ee |
| no-inject | gcc | 1 | one: 313e776bf1f3d0c6 | one: c1dbf437c16c772a | one: d4a20b058b9a0f17 | one: 050a0c56f991e333 |
| probe-console-input | gcc | 1 | one: 5d8b1f71fdaaf29c | one: d8a23ef65f85d1c1 | zero | zero |
| probe-platform | gcc | 1 | one: 06fe468627ecaf1a | one: d8a23ef65f85d1c1 | zero | zero |
| probe-vmid-distinct | gcc | 1 | one: 1c9f767c6b9991df | one: d8a23ef65f85d1c1 | zero | zero |
| probe-vmid-shared | gcc | 1 | one: 969f7ed1a46a8de6 | one: d8a23ef65f85d1c1 | zero | zero |
| reader-write | gcc | 1 | zero | zero | zero | zero |
| te-poc | clang | 1 | one: c327046ec076bea8 | one: c1dbf437c16c772a | one: d4a20b058b9a0f17 | one: 050a0c56f991e333 |
| te-poc | gcc | 1 | one: 8c7121c0fc73a989 | one: c1dbf437c16c772a | one: d4a20b058b9a0f17 | one: 050a0c56f991e333 |
| two-guests | clang | 1 | one: 636da00669904fb1 | one: d8a23ef65f85d1c1 | one: 1819c2afaa5cacd6 | one: f73d6a4020b5b717 |
| two-guests | gcc | 1 | one: e17460cb55eb9c2c | one: d8a23ef65f85d1c1 | one: 1819c2afaa5cacd6 | one: f73d6a4020b5b717 |
| two-guests-shell | gcc | 1 | one: 772735d183c28c2f | one: f29a12343b3c94d3 | one: eb5ee7c1dde0a246 | one: ffd1c4ee5600a158 |

### Stream 0: the platform and monitor (R2, a self-report)

Stream 0's digests are the monitor's own report of its text and read-only data, compared offline with the reference and gating nothing: `equal`, `differs` with the ranges that do (self-report-flip's run declares its one), or `dropped` when the profile keeps no R2 record.

| Run | Image | Toolchain | R2 | At the barrier | At the terminal | Replay | Self-report |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T220722Z | probe-platform | gcc | kept | 06fe468627ecaf1a26070435f68c65bc3080e0fd144202a4d9672c2ff7a9ee9f | 06fe468627ecaf1a26070435f68c65bc3080e0fd144202a4d9672c2ff7a9ee9f | 06fe468627ecaf1a26070435f68c65bc3080e0fd144202a4d9672c2ff7a9ee9f | equal |
| 20261211T221405Z | probe-vmid-distinct | gcc | kept | 1c9f767c6b9991df9b39b1d850525d9541bfd694e737806ca7692b5b7cb72d8e | 1c9f767c6b9991df9b39b1d850525d9541bfd694e737806ca7692b5b7cb72d8e | 1c9f767c6b9991df9b39b1d850525d9541bfd694e737806ca7692b5b7cb72d8e | equal |
| 20261211T221446Z | probe-vmid-shared | gcc | kept | 969f7ed1a46a8de672144c378bef3183f1c7d7f9f6923b67417bc54931ae08a4 | 969f7ed1a46a8de672144c378bef3183f1c7d7f9f6923b67417bc54931ae08a4 | 969f7ed1a46a8de672144c378bef3183f1c7d7f9f6923b67417bc54931ae08a4 | equal |
| 20261211T221556Z | probe-console-input | gcc | kept | 5d8b1f71fdaaf29c74034d9eb9a19a46ebf6ccec1c9647f6c04e00ee4e127dee | 5d8b1f71fdaaf29c74034d9eb9a19a46ebf6ccec1c9647f6c04e00ee4e127dee | 5d8b1f71fdaaf29c74034d9eb9a19a46ebf6ccec1c9647f6c04e00ee4e127dee | equal |
| 20261211T221718Z | two-guests | gcc | kept | e17460cb55eb9c2c73074c8a0de516ba62abe5687ae1ac314718697193bf3628 | e17460cb55eb9c2c73074c8a0de516ba62abe5687ae1ac314718697193bf3628 | e17460cb55eb9c2c73074c8a0de516ba62abe5687ae1ac314718697193bf3628 | equal |
| 20261211T221759Z | two-guests | clang | kept | 636da00669904fb1a85ce55a8e1b844589e07af70a4b4f7b16d1c66e99f32882 | 636da00669904fb1a85ce55a8e1b844589e07af70a4b4f7b16d1c66e99f32882 | 636da00669904fb1a85ce55a8e1b844589e07af70a4b4f7b16d1c66e99f32882 | equal |
| 20261211T221855Z | te-poc | gcc | kept | 8c7121c0fc73a989a1764cb51225612f9637a51ef37cd60052ccc11547c3603f | 8c7121c0fc73a989a1764cb51225612f9637a51ef37cd60052ccc11547c3603f | 8c7121c0fc73a989a1764cb51225612f9637a51ef37cd60052ccc11547c3603f | equal |
| 20261211T221939Z | te-poc | clang | kept | c327046ec076bea865b6d4d3301d446fae821e1f64de2d238179f7b7774d658f | c327046ec076bea865b6d4d3301d446fae821e1f64de2d238179f7b7774d658f | c327046ec076bea865b6d4d3301d446fae821e1f64de2d238179f7b7774d658f | equal |
| 20261211T222020Z | anchor | gcc | kept | 4c839143e2998af047fc2c48653f4e847334adb2606b12441eb0f7bad30cc43f | 4c839143e2998af047fc2c48653f4e847334adb2606b12441eb0f7bad30cc43f | 4c839143e2998af047fc2c48653f4e847334adb2606b12441eb0f7bad30cc43f | equal |
| 20261211T222112Z | anchor | clang | kept | 8cf8e86b0f167c09dfdfde45ce55b4e39b7d2f066bb2ac9a4e4d3977f45c120a | 8cf8e86b0f167c09dfdfde45ce55b4e39b7d2f066bb2ac9a4e4d3977f45c120a | 8cf8e86b0f167c09dfdfde45ce55b4e39b7d2f066bb2ac9a4e4d3977f45c120a | equal |
| 20261211T222200Z | reader-write | gcc | kept | - | - | 0000000000000000000000000000000000000000000000000000000000000000 | equal |
| 20261211T222239Z | no-inject | gcc | kept | 313e776bf1f3d0c6a76cfc4fd9d49e4cc559f71e248c3f3cfdf101b13895d2b6 | 313e776bf1f3d0c6a76cfc4fd9d49e4cc559f71e248c3f3cfdf101b13895d2b6 | 313e776bf1f3d0c6a76cfc4fd9d49e4cc559f71e248c3f3cfdf101b13895d2b6 | equal |
| 20261211T222320Z | two-guests-shell | gcc | kept | 772735d183c28c2fdec2f41587ca70250bbf82ef2ee7cbe6681c9238edfef996 | 772735d183c28c2fdec2f41587ca70250bbf82ef2ee7cbe6681c9238edfef996 | 772735d183c28c2fdec2f41587ca70250bbf82ef2ee7cbe6681c9238edfef996 | equal |

### Stream 1: the configuration (R3)

The core identity and the console grants, measured, and the build's identities, informational, are this stream's records.

| Run | Image | Toolchain | At the barrier | At the terminal | Replay |
| --- | --- | --- | --- | --- | --- |
| 20261211T220722Z | probe-platform | gcc | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 |
| 20261211T221405Z | probe-vmid-distinct | gcc | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 |
| 20261211T221446Z | probe-vmid-shared | gcc | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 |
| 20261211T221556Z | probe-console-input | gcc | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 |
| 20261211T221718Z | two-guests | gcc | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 |
| 20261211T221759Z | two-guests | clang | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 | d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 |
| 20261211T221855Z | te-poc | gcc | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 |
| 20261211T221939Z | te-poc | clang | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 |
| 20261211T222020Z | anchor | gcc | cc91394b7550f609b0efa684f1c7d480d808e553baf88e30a89e9c0646c97743 | cc91394b7550f609b0efa684f1c7d480d808e553baf88e30a89e9c0646c97743 | cc91394b7550f609b0efa684f1c7d480d808e553baf88e30a89e9c0646c97743 |
| 20261211T222112Z | anchor | clang | cc91394b7550f609b0efa684f1c7d480d808e553baf88e30a89e9c0646c97743 | cc91394b7550f609b0efa684f1c7d480d808e553baf88e30a89e9c0646c97743 | cc91394b7550f609b0efa684f1c7d480d808e553baf88e30a89e9c0646c97743 |
| 20261211T222200Z | reader-write | gcc | - | - | 0000000000000000000000000000000000000000000000000000000000000000 |
| 20261211T222239Z | no-inject | gcc | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 | c1dbf437c16c772a5c261c3c22c023d7548fe1fe01646b297937bec516e46525 |
| 20261211T222320Z | two-guests-shell | gcc | f29a12343b3c94d3d40681a301da73b917691179618903351ac2cfa86f9a22a7 | f29a12343b3c94d3d40681a301da73b917691179618903351ac2cfa86f9a22a7 | f29a12343b3c94d3d40681a301da73b917691179618903351ac2cfa86f9a22a7 |

### Streams 2 and 3: each domain's launch register (R4)

Each launched domain's `BE_MVP:06 LAUNCH` register beside its stream's register at the barrier and the terminal, the replay, and its `DOMAIN_TERMINATED` digest where it was terminated (the stored register read again, not a second hash; `-` for none):

| Run | Image | Toolchain | Domain | LAUNCH | At the barrier | At the terminal | Replay | `DOMAIN_TERMINATED` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221718Z | two-guests | gcc | 0 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | - |
| 20261211T221718Z | two-guests | gcc | 1 | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | - |
| 20261211T221759Z | two-guests | clang | 0 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | 1819c2afaa5cacd63e8034802ff4f8cbce4a6458ebbe8c436b00d7dba434fec7 | - |
| 20261211T221759Z | two-guests | clang | 1 | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | f73d6a4020b5b71757f7491af1dc91b01c438916ec5d070a3e9748161f2c353b | - |
| 20261211T221855Z | te-poc | gcc | 0 | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | - |
| 20261211T221855Z | te-poc | gcc | 1 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | - |
| 20261211T221939Z | te-poc | clang | 0 | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | - |
| 20261211T221939Z | te-poc | clang | 1 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | - |
| 20261211T222020Z | anchor | gcc | 0 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | - |
| 20261211T222020Z | anchor | gcc | 1 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 |
| 20261211T222112Z | anchor | clang | 0 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | 5e09164474def54f7644a55485c3a1860d71473bd2860e2481789877330429d8 | - |
| 20261211T222112Z | anchor | clang | 1 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 | 3d803ea2a1fd16ee84aaae561885b7fb25fbe9242e7efab4df6053133ba61185 |
| 20261211T222200Z | reader-write | gcc | 0 | - | - | - | 0000000000000000000000000000000000000000000000000000000000000000 | - |
| 20261211T222200Z | reader-write | gcc | 1 | - | - | - | 0000000000000000000000000000000000000000000000000000000000000000 | - |
| 20261211T222239Z | no-inject | gcc | 0 | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | d4a20b058b9a0f17a1ab30bb152c5bd6906204293a593713d3b6fe2e6a99d35e | - |
| 20261211T222239Z | no-inject | gcc | 1 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | 050a0c56f991e333a6797785c607657dcba8baa494a0139fd5173919135db580 | - |
| 20261211T222320Z | two-guests-shell | gcc | 0 | eb5ee7c1dde0a2466e6f3b87dad919e56e5e4955fe3457a977245dc200550778 | eb5ee7c1dde0a2466e6f3b87dad919e56e5e4955fe3457a977245dc200550778 | eb5ee7c1dde0a2466e6f3b87dad919e56e5e4955fe3457a977245dc200550778 | eb5ee7c1dde0a2466e6f3b87dad919e56e5e4955fe3457a977245dc200550778 | - |
| 20261211T222320Z | two-guests-shell | gcc | 1 | ffd1c4ee5600a158c56fec049e083aa159a8356c1c7c5ab50a04ffdfe1a88976 | ffd1c4ee5600a158c56fec049e083aa159a8356c1c7c5ab50a04ffdfe1a88976 | ffd1c4ee5600a158c56fec049e083aa159a8356c1c7c5ab50a04ffdfe1a88976 | ffd1c4ee5600a158c56fec049e083aa159a8356c1c7c5ab50a04ffdfe1a88976 | - |

### The hashing time and the console volume

Hart 0's hashing ticks before the barrier (the barrier's total, saturated at `0xffffffff`, and each domain's LAUNCH line's), recorded and judged by their form alone, in milliseconds at the platform's timebase, and the log's lines and bytes:

| Run | Image | Toolchain | Barrier `ticks` | ms | Domain 0 | ms | Domain 1 | ms | Lines | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T220722Z | probe-platform | gcc | 0x4ba8 | 0.807 | - | - | - | - | 12 | 3220 |
| 20261211T221405Z | probe-vmid-distinct | gcc | 0x43ff | 0.725 | - | - | - | - | 12 | 3220 |
| 20261211T221446Z | probe-vmid-shared | gcc | 0x43e3 | 0.724 | - | - | - | - | 12 | 3220 |
| 20261211T221556Z | probe-console-input | gcc | 0x488f | 0.774 | - | - | - | - | 12 | 3220 |
| 20261211T221718Z | two-guests | gcc | 0x1b7179 | 74.938 | 0xd89bd | 36.968 | 0xd93b7 | 37.074 | 16 | 4273 |
| 20261211T221759Z | two-guests | clang | 0x1ba358 | 75.470 | 0xda58c | 37.264 | 0xda592 | 37.265 | 16 | 4273 |
| 20261211T221855Z | te-poc | gcc | 0x1bc3d2 | 75.817 | 0xdb3df | 37.417 | 0xdb7eb | 37.460 | 17 | 4557 |
| 20261211T221939Z | te-poc | clang | 0x1a2dbe | 71.485 | 0xcebae | 35.282 | 0xcebad | 35.282 | 17 | 4557 |
| 20261211T222020Z | anchor | gcc | 0x1aba6f | 72.986 | 0xd2cd3 | 35.977 | 0xd3402 | 36.053 | 18 | 4818 |
| 20261211T222112Z | anchor | clang | 0x1bec83 | 76.251 | 0xdc268 | 37.572 | 0xdc9bf | 37.651 | 18 | 4818 |
| 20261211T222200Z | reader-write | gcc | - | - | - | - | - | - | 0 | 0 |
| 20261211T222239Z | no-inject | gcc | 0x1b21f5 | 74.090 | 0xd66c4 | 36.595 | 0xd6790 | 36.603 | 17 | 4557 |
| 20261211T222320Z | two-guests-shell | gcc | 0x1b64e4 | 74.804 | 0xd857e | 36.923 | 0xd8b98 | 36.988 | 16 | 4273 |

### The loader observation, beside the log

U-Boot's digest of the loaded boot image (`md5` on the board, `crc32` in the rehearsal, none in a direct QEMU boot) and the run's attribution, as the run's facts give them: attribution of the run to its image and nothing more, never in the log; and the boot image the checker bound to the reference:

| Run | Image | Toolchain | Digest kind | Digest | Attribution | Boot image |
| --- | --- | --- | --- | --- | --- | --- |
| 20261211T220722Z | probe-platform | gcc | md5 | d8575d9cf49129fbff65c6519cf4bca1 | PASS | nominal |
| 20261211T221405Z | probe-vmid-distinct | gcc | md5 | 8a99a21be06b6ee514cfadf1b26ce8f5 | PASS | nominal |
| 20261211T221446Z | probe-vmid-shared | gcc | md5 | d310ba544e43070cb678110a2218d5a8 | PASS | nominal |
| 20261211T221556Z | probe-console-input | gcc | md5 | 80135cab15fe9ba3f1712b2eb83cd1e8 | PASS | nominal |
| 20261211T221718Z | two-guests | gcc | md5 | df05ba5588d94c402ed97a6d977c5bf8 | PASS | nominal |
| 20261211T221759Z | two-guests | clang | md5 | 2adcbb449a58804bceeb86fae9fcd1e5 | PASS | nominal |
| 20261211T221855Z | te-poc | gcc | md5 | 1d2a0fc2fe52142d705a76aeccfcb50f | PASS | nominal |
| 20261211T221939Z | te-poc | clang | md5 | 68bceb46c39e90f103e7da3557176447 | PASS | nominal |
| 20261211T222020Z | anchor | gcc | md5 | df5ac74cc54c1cb81241c457d9077322 | PASS | nominal |
| 20261211T222112Z | anchor | clang | md5 | 7f1f5662349fceb8c05100083eb2317c | PASS | nominal |
| 20261211T222200Z | reader-write | gcc | md5 | cbefbd4524ce4ca4cdec2c4f56f69288 | PASS | nominal |
| 20261211T222239Z | no-inject | gcc | md5 | 0bb1aab96d23fff7d47f80defe9ad3f5 | PASS | nominal |
| 20261211T222320Z | two-guests-shell | gcc | md5 | fa834878590a484dfcc850490bda69f9 | PASS | nominal |

## Other runs

| Run | Image | Toolchain | Image SHA-256 | Verdict | Stop | Result | Last two hart 0 lines |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221556Z | probe-console-input | gcc | f612a43845a4 | PASS | none | PASS terminal=shutdown-requested | BE_MVP:20 REGISTERS at=terminal r0=5d8b1f71fdaaf29c74034d9eb9a19a46ebf6ccec1c9647f6c04e00ee4e127dee r1=d8a23ef65f85d1c1c5071e53d01c555c94d96848dfdff096cb9d09c6c3e7eb87 r2=0000000000000000000000000000000000000000000000000000000000000000 r3=0000000000000000000000000000000000000000000000000000000000000000 / BE_MVP:14 SHUTDOWN type=0 reason=0 |
| 20261211T222200Z | reader-write | gcc | bc68e3486c26 | PASS | none | PASS terminal=fail-marker | BE_MVP:FAIL gstage / BE_MVP:DETAIL channel=0 domain=1 hart=2 walked=0x460000d7 declared=0x46000053 |
| 20261211T222239Z | no-inject | gcc | 9a2b747c0cd1 | PASS | none | PASS terminal=fail-marker | BE_MVP:FAIL guest-page-fault / BE_MVP:DETAIL domain=0 hart=1 cause=0x15 pc=0x127ec tval=0x3f82fe5000 htval=0x21000400 htinst=0x3303 spvp=0 vsatp=0x8000200000080922 exits=94 |
| 20261211T222320Z | two-guests-shell | gcc | 7ba49d981dc8 | PASS | none | PASS terminal=shutdown-requested | BE_MVP:20 REGISTERS at=terminal r0=772735d183c28c2fdec2f41587ca70250bbf82ef2ee7cbe6681c9238edfef996 r1=f29a12343b3c94d3d40681a301da73b917691179618903351ac2cfa86f9a22a7 r2=eb5ee7c1dde0a2466e6f3b87dad919e56e5e4955fe3457a977245dc200550778 r3=ffd1c4ee5600a158c56fec049e083aa159a8356c1c7c5ab50a04ffdfe1a88976 / BE_MVP:14 SHUTDOWN type=0 reason=0 |

Each other run's `BE_MVP:FAIL` and `BE_MVP:DETAIL` lines among hart 0's (`result.json`, as the capture checker splits the capture, where a domain hart's own fallback lines would count too: planning/mvp-m1-plan.md, Plan revision M1-B), its first FAIL and the DETAIL after it, each domain's lines the checker counted (`g0`, `g1` in `BE_MVP_COUNTS`, `check.txt`), and the domains' lines after the first FAIL (`handoff-excerpt.log`):

| Run | Image | FAIL lines | DETAIL lines | First FAIL | The DETAIL after it | `g0` | `g1` | Domain lines after the first FAIL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T221556Z | probe-console-input | 0 | 0 | - | - | 0 | 0 | - |
| 20261211T222200Z | reader-write | 1 | 1 | BE_MVP:FAIL gstage | BE_MVP:DETAIL channel=0 domain=1 hart=2 walked=0x460000d7 declared=0x46000053 | 0 | 0 | 0 |
| 20261211T222239Z | no-inject | 1 | 1 | BE_MVP:FAIL guest-page-fault | BE_MVP:DETAIL domain=0 hart=1 cause=0x15 pc=0x127ec tval=0x3f82fe5000 htval=0x21000400 htinst=0x3303 spvp=0 vsatp=0x8000200000080922 exits=94 | 54 | 54 | 0 |
| 20261211T222320Z | two-guests-shell | 0 | 0 | - | - | 63 | 63 | - |

## Resets

The reset that launched each run (`mvp/resets/<run>.txt`, the run's `reset.txt`, tools/k3-console.sh's record; planning/mvp-m5-plan.md, "Resets and the dongle"): `k3ctl` when the tools reset the board through the pinned client, `human` when a human did; the reason is the port-open rule's condition that held. The replies are the dongle firmware's as the client relays them; an `OK` acknowledges a command, and the SPL and U-Boot banners after the reply, at the log offsets shown, are the evidence of the board's new boot. Protocol versions in the `status` replies: none.

| Run | Method | Reason | Outcome | Client SHA-256 | `status` before | `reset` reply | `status` after | Reset (UTC) | Banner (UTC) | Log offset | SPL banner offset | U-Boot banner offset |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261211T220722Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:07:23.330Z | 2026-12-11T22:13:19.178Z | 3942926 | 3943033 | 3943195 |
| 20261211T221405Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:14:06.808Z | 2026-12-11T22:14:11.117Z | 3969797 | 3969904 | 3970066 |
| 20261211T221446Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:14:48.245Z | 2026-12-11T22:14:52.250Z | 3996009 | 3996116 | 3996278 |
| 20261211T221556Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:15:58.153Z | 2026-12-11T22:16:02.088Z | 4022211 | 4022318 | 4022480 |
| 20261211T221718Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:17:19.626Z | 2026-12-11T22:17:23.476Z | 4048349 | 4048456 | 4048618 |
| 20261211T221759Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:18:00.957Z | 2026-12-11T22:18:19.027Z | 4086909 | 4087016 | 4087178 |
| 20261211T221855Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:18:57.189Z | 2026-12-11T22:19:01.347Z | 4125437 | 4125544 | 4125706 |
| 20261211T221939Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:19:40.429Z | 2026-12-11T22:19:44.234Z | 4165971 | 4166078 | 4166240 |
| 20261211T222020Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:20:21.789Z | 2026-12-11T22:20:30.066Z | 4206515 | 4206622 | 4206784 |
| 20261211T222112Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:21:13.744Z | 2026-12-11T22:21:19.008Z | 4251292 | 4251399 | 4251561 |
| 20261211T222200Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:22:01.790Z | 2026-12-11T22:22:05.439Z | 4296104 | 4296211 | 4296373 |
| 20261211T222239Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:22:40.721Z | 2026-12-11T22:22:44.825Z | 4318307 | 4318414 | 4318576 |
| 20261211T222320Z | human | idle-prompt | reset | - | - | asked-the-human | - | 2026-12-11T22:23:22.318Z | 2026-12-11T22:23:26.268Z | 4356056 | 4356163 | 4356325 |

Each `status` reply's fields:

| Run | When | `rst` | `fcrec` | `pwr` | `k3` | `up` | `ver` |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Sources

| Section | File | SHA-256 |
| --- | --- | --- |
| console input | `20261211T222320Z/session.txt` | 45fa65f746a22034626b32cd957990d6d84bf0cc72c0d6f485d96bae44e15516 |
| console input | `20261211T222320Z/typed.txt` | 7dae07118f154da48d4cc8a71926f7ceddb3baefd3428450c5183eae6a14bf24 |
| preflight | `<repo>/mvp/results/20261025-com260/preflight.txt` | 6f6eb0b850d658e7859e662eae24dc6a6fc9e36162db583a2bfe1625377c639f |
| preflight | `mvp/preflight-after.txt` | de07ddccaad19c26131093012bc2c2a18ffd66d87b3facef1ba572c533c21cbc |
| preflight | `preflight.txt` | ff11d5ec3ff1d8f924b40985ea1436061306e792ac7e2890882cd6ea9f91c352 |
| probes | `<repo>/mvp/results/20261025-com260/platform-record.json` | 064b0af4abf543612c78c637c917733b5d80b6da9436ea64237e31777200e1aa |
| qemu | `<repo>/build/mvp/qemu/suite/attempts.tsv` | 907e6ff451b26c8a3e271b45956bf120adfeef90d4f8c099791f0180653a76f4 |
| qemu | `<repo>/build/mvp/qemu/suite/clang-probe-platform.2.check.txt` | 335a43f03a3adeaa2d39045271c1b8c9b29ccd829ba96941383f4ed79566804c |
| qemu | `<repo>/build/mvp/qemu/suite/clang-probe-vmid-distinct.1.check.txt` | 9221fdf16f0c28bbe3c957a507f64ab00393248487ab8d2ee390e1f567007687 |
| qemu | `<repo>/build/mvp/qemu/suite/clang-probe-vmid-shared.1.check.txt` | d9ebcc852d7bace711435aef9e8407449f3244994669a28f56b2f6f4efae4406 |
| qemu | `<repo>/mvp/tests/fixtures/qemu-probe-platform-gcc.log` | b94ca4b7cefc0dfcf4f04d25331d692c753b20255590742a15ad023b76cd10b7 |
| qemu | `<repo>/mvp/tests/fixtures/qemu-probe-vmid-distinct-gcc.log` | b4524be4110549a38d0e26325057d4dd509434c7b1479d60a9f58e4da138d8f8 |
| qemu | `<repo>/mvp/tests/fixtures/qemu-probe-vmid-shared-gcc.log` | f2f24a7ff2c2bddc663eb714b4ba6a80b79dcff36ff85b1c38d1a801e7c7784d |
| qemu | `mvp/scenario/expect/probe-platform.json` | 94f1577b07918c14abb9f3face7e8f458dbf6f6e7fa11b480a6700e79a7c0ee4 |
| qemu | `mvp/scenario/expect/probe-vmid-distinct.json` | d7c411785466bf974d3363f175020251743fdf7dc142fd789141238ad071b670 |
| qemu | `mvp/scenario/expect/probe-vmid-shared.json` | 2b78788cedf0d19ff912233c69cde88d7c95ffdb61bf7264b720279458453ed8 |
| resets | `mvp/resets/20261211T220722Z.txt` | 0b665f3c54492422ea658c7ab369a8fad2f8b5db44b33fb9102b40009ca1cf1c |
| resets | `mvp/resets/20261211T221405Z.txt` | f3eda85d4a70e4ad9bb191cfc779a794e47b9d32dbf89db0ba8861f019df30c2 |
| resets | `mvp/resets/20261211T221446Z.txt` | a38215d2a43f76ca816bbe88d51f72e978c83cf3e43e2aa3063cc16e11f757e6 |
| resets | `mvp/resets/20261211T221556Z.txt` | ce1e64e0171fde8aae297307ff970c672216eb8413a92cb3b6f20318969abe6d |
| resets | `mvp/resets/20261211T221718Z.txt` | dbbd17f3e9fbbb98b554c78cca5c74ff2972d5ec401cde100d5f5667304372b2 |
| resets | `mvp/resets/20261211T221759Z.txt` | bd4492dd283cb047fa31f91fea0fcb5b14ad1a79ff31ef1c104d369ae669f0a2 |
| resets | `mvp/resets/20261211T221855Z.txt` | 398b39bd2bd2008c1892f086614ef3559637d813010e460c78ab7e2072ee3fd5 |
| resets | `mvp/resets/20261211T221939Z.txt` | 348264f74895aec457bad4ffaa0bc836cdde06c312f357be5ce8a9a20c6bd0ed |
| resets | `mvp/resets/20261211T222020Z.txt` | 19d7cfae39726d062a6544e363b86db695fa9b596d7592954c112f71d10e21fa |
| resets | `mvp/resets/20261211T222112Z.txt` | 34a38ffa35eac67eaa935212258dee3ff3b4befb619813be31ef89101c23f182 |
| resets | `mvp/resets/20261211T222200Z.txt` | c261c0deee986c119be65309bc21b7a7c05415e90db47ea62b258a938a76ef71 |
| resets | `mvp/resets/20261211T222239Z.txt` | 1b5649eef56acdc56ca59d53f4e57427fd205d0f4b70fb9b45085333d107be14 |
| resets | `mvp/resets/20261211T222320Z.txt` | 38d9d4bff0c361db05c275ad5ce05a9f518de6dc7ae9bea06a3411559d280f40 |
| runs | `20261211T220722Z/check.txt` | e363e852d0fd47f9b16df2459a40e8a53fbf452eb9993b8be1557d3264541ac2 |
| runs | `20261211T220722Z/handoff-excerpt.log` | eeb03e5ff83c3234b61c2784abd6a5a702cd89309277c567a3bc3315da59dc53 |
| runs | `20261211T220722Z/result.json` | 11f5dbb891f28c8128766c06ae57c8762d2848c5c2d0030fccac10a6385b8e5b |
| runs | `20261211T220722Z/run.txt` | d76dbf2706e5c2ba38add85123fed556d711dc5590b4013833066f3b7a595f61 |
| runs | `20261211T221405Z/check.txt` | 55ea7554fddef4c8662a0d49a88066e25ddf1da2d4b9c11f85a3aa8364ccf6b3 |
| runs | `20261211T221405Z/handoff-excerpt.log` | a8129ae0bf6e4186746becfee4a87f3e5d91ff9ea4e7bbfd73e54e50434e8ede |
| runs | `20261211T221405Z/result.json` | f43a6026dedb258fa08b69bc2a11a9b25376ba2625790fa6ae181953105f89b7 |
| runs | `20261211T221405Z/run.txt` | d64ea6d31fcdb3cba750e7d3c14f1a7a2c24bc3229cd54be4f42a8b9fcaa445c |
| runs | `20261211T221446Z/check.txt` | 623a2b1b32e08414905138d3916e27b60d894adab23b7feedd56209d2cbcea27 |
| runs | `20261211T221446Z/handoff-excerpt.log` | a2d3d76767c263b1e92ca23d22235f8ca103b7b0930172ca5c0e4450d599a6da |
| runs | `20261211T221446Z/result.json` | b871ea29bb24845d74c4b7cdcd79f1179e7eebf928e8bfd98f0fc362be2ef020 |
| runs | `20261211T221446Z/run.txt` | 4523e24c8da39d63816ab8f15461ece14e7d140dcbd41d8d0eea2f654ea449d2 |
| runs | `20261211T221556Z/check.txt` | 44f19da6de5624e6135d90051d7b5252b1e2997d193bdde2f0c5b65d0307496c |
| runs | `20261211T221556Z/handoff-excerpt.log` | 928fdff4a2c5f6b4e82fc20654edd5fae5be6d52face49c0e78fbc0b19ca40a1 |
| runs | `20261211T221556Z/result.json` | b1c434528f91b619d719965428e241da6fbf72ed6303a8a53ee7e73eb5ac595a |
| runs | `20261211T221556Z/run.txt` | 3a5577edac8ec2caae79cf5a2f1ca64a43ab28ea86004cb0be47ee585682a448 |
| runs | `20261211T221718Z/check.txt` | 71ea02ccc2736e7a989548146f5c8caaff463d729ea460eb40c22f3725d38f17 |
| runs | `20261211T221718Z/handoff-excerpt.log` | 91f73fc0efb9e42fec6d2515c2986e621a801b28516a38c6a4b0f73367ac29af |
| runs | `20261211T221718Z/result.json` | 6a4309196699cd7331d048fb66b0f95d4b8c4e16675c65e736b2ecc236dc9dc1 |
| runs | `20261211T221718Z/run.txt` | 6aeb3ae2476581b96bfd913422d37e208bfb854f463f803b7896b03ebde43c33 |
| runs | `20261211T221759Z/check.txt` | 7b53a4362b36e9629a5f024924f1b8982f016692bc2f8e6880fac66fbddc2888 |
| runs | `20261211T221759Z/handoff-excerpt.log` | 4b97bdeacdeca84b1ed269b33c50b0e0181a31bcfacf6a33f5840f4babed28b6 |
| runs | `20261211T221759Z/result.json` | 2742c72fcdd9f4e7cf2a892010a4d8ac5518b71ec0fcc81261a4bae27bf1c849 |
| runs | `20261211T221759Z/run.txt` | 7ff5b5f427270cb847e4861ffeb5b18ddfdad2469b96070d54d4e70593596d24 |
| runs | `20261211T221855Z/check.txt` | 4abdf9b366567b6ec2f699bd64148faf463df95c77002fd1d517598842852cc2 |
| runs | `20261211T221855Z/handoff-excerpt.log` | f09c87af108bafe0f85a6e7f538353417b630af5077bd60e5db69c75d8a80704 |
| runs | `20261211T221855Z/result.json` | b617d00c1f5dfb95764b37f6cf37414e59875bc985531922db6e87ba9969e255 |
| runs | `20261211T221855Z/run.txt` | b13a299f489794b45c8032ac586e3443ad95aca681ee5d4cd9abe9b87f1e4219 |
| runs | `20261211T221939Z/check.txt` | 545877c7314bafcb0d4f81a3bf3f8c3ca24bf71009f3ad042214778a1e55d8e6 |
| runs | `20261211T221939Z/handoff-excerpt.log` | cf90fdde5dfe24bb863dd598233a3aa05ebbd8574d050bee762636ae43b332c9 |
| runs | `20261211T221939Z/result.json` | 0c27a88ed3e99a2eb775ba5031b38433947b97e7d1287618e2d312fc085d4a1b |
| runs | `20261211T221939Z/run.txt` | fdb764f7cacc5e9d30d6ed5e3aa5aae316c42a439f2443845ec51798de752bb5 |
| runs | `20261211T222020Z/check.txt` | a9dd8d9d033df5d63c132971752a78d3c50848d1baa9711a6aa05a05e984ce36 |
| runs | `20261211T222020Z/handoff-excerpt.log` | cfd630769a72000944c1dc47441b0d1ee0077cc5d9dc0523c336f50e139aaaa6 |
| runs | `20261211T222020Z/result.json` | 576ae8152b5001086e06018cf2b59058572eaef01b668694a516e7679b776172 |
| runs | `20261211T222020Z/run.txt` | 82b501ca37cbd9fc556d1f664967447a56d050b3624cb149c5060cf985c88cb5 |
| runs | `20261211T222112Z/check.txt` | 1c29f5a8825216598dc7e54c299cdf08fa3148670eaa89cb69d53d76a01afc10 |
| runs | `20261211T222112Z/handoff-excerpt.log` | aac690d836582b3fab7d92d81a34e6703d341412b32fafe19e24d1d98fcd47bd |
| runs | `20261211T222112Z/result.json` | 00813ca84a8a0c4668f278cdffdb4e72f6cc05579e98b10139eb5fa177f214a3 |
| runs | `20261211T222112Z/run.txt` | 8790abb5c7f2e9be1c28482320aa26861ffe2489eb1d2ffbc376d2e055515301 |
| runs | `20261211T222200Z/check.txt` | f1d5e478a6009368c01b54e78a055f7b892a635d98ea0fce5573e7afe3903fa5 |
| runs | `20261211T222200Z/handoff-excerpt.log` | cd6aa69477b53e75a16b06ecca91628afddf3429bdd7d259f24fec0cbfbc4c90 |
| runs | `20261211T222200Z/result.json` | 5cf2b1b9959b5d86652d54224bb394560f05445a24ff46add96b59df0ddebb1b |
| runs | `20261211T222200Z/run.txt` | fd0be36b25cebb3ca8e7002dd9c05f283a735a21937de1287a40f31881468089 |
| runs | `20261211T222239Z/check.txt` | 1d18277cdbb2425a8bfc3bf7cb8e36fbe4e8243acb2a0324047bba3a880aa191 |
| runs | `20261211T222239Z/handoff-excerpt.log` | 549b63089f5f5e52e37fe35b908e74da430af6e24ceb01fb74b8bbb70b18a40b |
| runs | `20261211T222239Z/result.json` | 92c2c6706a6dc3bc42e918a8c74e5126110a5adbce9b915872ed70b1c117ee41 |
| runs | `20261211T222239Z/run.txt` | bf4aa7190e4580a7d695cf7ee4cb46e8c141e71333da603358d75d10f050d152 |
| runs | `20261211T222320Z/check.txt` | f1f93f997ef97d8d2050a80008c9c1cad2c5abdd24fe8b3cbb7bbb1d5736b7c8 |
| runs | `20261211T222320Z/handoff-excerpt.log` | 3f4849dc5098a78efb2c1172ad582d756abbf37baf60dd850ac0a2e61763db00 |
| runs | `20261211T222320Z/result.json` | 095260bbc8ad2c65b3685870143d06873ed363dc3ae5834060146e6a57d01c79 |
| runs | `20261211T222320Z/run.txt` | dbdf99e3b9a182f8c82509ffea2a2f6fc267001f7d5713887328f990d9ee83b5 |
| runs | `mvp/bundle.txt` | f985c95ea1e0b2db5d5649e145ac967655012d9988f086bda1cc42ae2f750bbc |
| runs | `mvp/images.sha256` | 47dafe71d3b2f74e5ba81f3062df683bead9cfc651b349cfd919d2e64fd07914 |
| runs | `mvp/runs.tsv` | 166dbe60a329ba7bc27a8b6c203cd14b1fecb55bb45baa86cdb90a7fd74b3a1f |
| scenario | `mvp/scenario/anchor/authority-report.json` | 9a1645ab67b98260e7731184086b1c023bf8c8ad17a5edc4c2dcfd8130feffdb |
| scenario | `mvp/scenario/anchor/expect/anchor.json` | 94f89bcb2d7a3ae17f2919086ba078ee74cf08c36b4ae81379adaf56e06c6569 |
| scenario | `mvp/scenario/te-poc/authority-report.json` | a7b2a39acdcc1b078951ab8bbe4726ffc41415208f9e03cbbb8ee097ea826963 |
| scenario | `mvp/scenario/te-poc/expect/no-inject.json` | 6224df6ec8830758bae894ae29644dc558ffdc09f002b4264ef5eaffa411a31b |
| scenario | `mvp/scenario/te-poc/expect/reader-write.json` | 233b282957c8033cb8e6b94a26552e3c36f707ff7e8c65a672a8a4f305d6b804 |
| scenario | `mvp/scenario/te-poc/expect/te-poc.json` | e9671176b1d0ea6b442946780bc003b3d8143dbf553d5cc128d56b72583c3654 |
| serial | `mvp/serial-log-note.txt` | d5756895e369f4382ecc71a2d48bd3baa07bbfaedff291f50134cd4905296a49 |
