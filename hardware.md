# Hardware baseline

Last updated: 2026-12-05. Owner-provided configuration; no remote inspection or measurement.

| GPU | Architecture | VRAM | Host PCIe | Owner baseline, theoretical GiB/s per direction |
|---|---|---:|---|---:|
| AMD Radeon AI PRO R9700 | RDNA 4 | 32 GiB | PCIe 5.0 x16 CPU-direct (expected) | 58.69 |
| NVIDIA RTX 5060 Ti | Blackwell | 16 GiB | PCIe 3.0 x4 OCuLink eGPU | 3.67 |
| NVIDIA Quadro RTX 4000 | Turing | 8 GiB | PCIe 3.0 x1 (expected) | 0.92 |

The PCIe values are owner-specified theoretical planning figures, not payload throughput measurements; the Quadro has also been seen at Gen1 x1. Don't assume expected negotiation, direct AMD–NVIDIA peer access, or no chipset contention. GPU-local memory bandwidth is distinct from host PCIe. The 56 GiB aggregate is not a single pool.

AMD Ryzen 7 7700 (8C/16T), GIGABYTE B650E EAGLE WIFI6E, 128 GiB (4×32 GiB DDR5 at 3600 MT/s), NVMe, CachyOS, KDE Plasma and displays on the integrated GPU only. All discrete GPUs are for compute. Prefer R9700 orchestration/inference, 5060 Ti independent generation or secondary inference, and Quadro small auxiliary models when utilization justifies it.

Example planning check: moving 8 MiB/token in one direction at 50 tok/s requires 0.39 GiB/s of payload, before latency, protocol overhead, contention or host staging. Small synchronous transfers can still dominate; split-model comparisons must record placement, transfer volume, and p50/p95 latency. Independent services are the default alternative to splitting.
