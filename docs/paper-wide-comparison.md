# Paper-wide comparison: ndnADC on the available ndnSIM implementation

**Status:** comparative evaluation with incomplete baseline coverage. The available results do **not** reproduce the paper's reported performance. They show a substantial gap that should be investigated before claiming replication.

## Executive result

The 16-point parameter experiment was repeated with three ns-3 random streams per point on the paper's six-node small topology. The current implementation's total throughput marginal means were around **0.127–0.131 Mbps**, while the paper reports **3.131 Mbps** for the selected \(\gamma=0.15\) level and **3.136 Mbps** for the selected \(M_{soft}=1.5\) level. The local values are roughly 96% lower. The local parameter trends also do not select the paper's parameter set: the measured throughput marginal is highest at \(M_{soft}=1.75\), and the lowest mean full delay is at \(\gamma=0.10\) and \(D_{soft}=0.925\), rather than the paper's selected values.

In the 40-node Nakagami scenario, local ndnADC averaged **0.9442 Mbps** over three seeds (sample SD 0.0923). The one completed same-seed CBR 200 pps run produced **1.4163 Mbps**. On that seed, ndnADC produced 1.0507 Mbps versus CBR's 1.4163 Mbps. This is opposite the paper's statement that ndnADC improves throughput by 4.05% over CBR200. Since only one CBR200 seed was completed, this is an indicative mismatch, not a statistically conclusive baseline estimate.

**Conclusion:** the equations and scenario code execute, but this paper-wide comparison does not support a paper replication claim. The measured outcomes differ materially from the paper.

## What was compared

| Paper evaluation component | Local coverage | Runs |
|---|---|---:|
| Table VIII small-topology orthogonal parameter design | All 16 exact \((\gamma,M_{soft},D_{soft})\) rows; 3 `RngRun` values per row | 48 |
| Fig. 10 small-topology ablations | ndnADC, ndnADC-nosoft, ndnADC-cwnd | 3 seeds each |
| Fig. 11 small-topology schemes | stock ndnSIM ConsumerWindow used as the AIMD approximation; stock ConsumerPcon; CBR 200 and 500 pps | 3 seeds each |
| Fig. 12 40-node Nakagami comparison | ndnADC (3 seeds); CBR200 (1 seed) | 4 |
| Fig. 13 Jakes robustness check | ndnADC under Jakes fading | 3 seeds |
| Paper-only schemes and ablations | SIRC, full Modified-SIRC, FleCom, AMM-CC, AECCF, ndnADC-noshare, ndnADC-norouterCC | Not implemented in this checkout |
| Remaining CBR rates | CBR1000/2000 in small topology and CBR500/1000/2000 in 40-node topology | Not completed; high event load made runs slow |

The stock ConsumerWindow run is an available AIMD-like implementation, not a verified copy of the paper's exact AIMD setup. PCON likewise uses ndnSIM's built-in ConsumerPcon. These results must not be presented as the paper's missing competitor implementations.

## Parameter experiment

Each value below averages the 12 runs belonging to that factor level (four orthogonal-array rows times three seeds). Throughput is the sum of the two consumer throughput values printed by the example. Delays and transmission counts are means of the two per-consumer means. SD is across run-level values, not the paper's packet-level standard deviation.

| Factor level | Throughput mean (Mbps) | Across-run SD | Full delay mean (s) | Last delay mean (s) | Tx count mean |
|---|---:|---:|---:|---:|---:|
| γ = 0.05 | 0.1288 | 0.0074 | 0.4623 | 0.0035 | 2.9376 |
| γ = 0.10 | 0.1307 | 0.0067 | 0.4337 | 0.0022 | 2.9221 |
| γ = 0.15 | 0.1270 | 0.0056 | 0.4906 | 0.0019 | 2.9947 |
| γ = 0.20 | 0.1284 | 0.0058 | 0.4852 | 0.0028 | 2.9660 |
| Msoft = 1.00 | 0.1254 | 0.0063 | 0.4873 | 0.0035 | 2.9803 |
| Msoft = 1.25 | 0.1297 | 0.0060 | 0.4566 | 0.0022 | 2.9544 |
| Msoft = 1.50 | 0.1288 | 0.0063 | 0.4594 | 0.0025 | 2.9484 |
| Msoft = 1.75 | 0.1309 | 0.0062 | 0.4684 | 0.0022 | 2.9373 |
| Dsoft = 0.900 | 0.1251 | 0.0047 | 0.4891 | 0.0034 | 2.9866 |
| Dsoft = 0.925 | 0.1297 | 0.0057 | 0.4518 | 0.0020 | 2.9356 |
| Dsoft = 0.950 | 0.1306 | 0.0060 | 0.4599 | 0.0024 | 2.9385 |
| Dsoft = 0.975 | 0.1296 | 0.0079 | 0.4709 | 0.0026 | 2.9598 |

The paper states that \(\gamma=0.15\) gives a 3.131 Mbps average total throughput and 0.845 s average full delay; \(\gamma=0.20\) gives 3.193 Mbps. It states that \(M_{soft}=1.5\) gives 3.136 Mbps, compared with 3.191 Mbps at 1.25. The local throughput values are not close to these values and do not show the same selected-level ordering. The paper's \(D_{soft}=0.9\) is reported as best for latency; the local lowest marginal full delay is at 0.925.

The current example reports throughput from delivered 1200-byte payloads divided by each consumer's configured active duration. Its delay and transmission-count summaries are averages of per-consumer means. This may not be identical to the paper's metric aggregation. That definition difference is a limitation, but it does not explain away the approximately 24-fold throughput gap by itself.

## Small-topology comparisons available locally

Three random streams were run for each available scheme. Values are means across the three runs.

| Scheme | Throughput (Mbps) | Full delay (s) | Last delay (s) | Tx count |
|---|---:|---:|---:|---:|
| ndnADC | 0.1231 | 0.4872 | 0.0019 | 3.0117 |
| ndnADC-nosoft | 0.1297 | 0.4837 | 0.0023 | 3.0151 |
| ndnADC-cwnd | 0.9721 | 0.4296 | 0.0372 | 2.9708 |
| ConsumerWindow (AIMD-like) | 0.3627 | 0.9130 | 0.0272 | 2.7258 |
| ConsumerPcon | 0.2146 | 0.5135 | 0.0090 | 3.0604 |
| CBR 200 pps | 1.3672 | 0.5842 | 0.0148 | 3.8647 |
| CBR 500 pps | 0.9588 | 4.4756 | 0.4227 | 5.4648 |

This local small-topology result does not match the paper's qualitative claim that ndnADC is the leading scheme. It also shows that the high-rate CBR setting raises delay and retransmissions while lowering goodput relative to CBR200 in this local setup. ndnADC-nosoft is only a partial ablation; no-share and no-router-control were unavailable.

## 40-node wireless results

| Scheme / channel | Seeds | Total throughput mean (Mbps) | Across-seed SD |
|---|---:|---:|---:|
| ndnADC, Nakagami | 3 | 0.9442 | 0.0923 |
| CBR 200 pps, Nakagami | 1 | 1.4163 | — |
| ndnADC, Jakes | 3 | 0.9323 | 0.1238 |

The three-seed ndnADC mean under Jakes is about 1.3% below its Nakagami mean. With only three seeds per condition and no paired confidence interval, this is a limited robustness observation. The paper's Fig. 12 competitor set includes algorithms absent from this checkout, so this is not a full Fig. 12 reproduction.

## Main gaps to investigate

1. **Throughput and rate behavior:** the local ndnADC small-topology throughput is far below the paper's Table VIII numbers. Verify the rate units, actual Interest send intervals, producer payload, consumer active periods, and whether the paper counts offered or received payload throughput.
2. **Scenario and schedule equivalence:** cross-check the exact consumer start/stop times, content-change intervals, router mobility, strategy choices, cache behavior, propagation parameters, and random stream assignment against Tables VI–VII and Fig. 9.
3. **Metric definitions:** use the paper's precise averaging and packet inclusion rules. The current output averages consumer means and treats `retxCount + 1` as transmission count.
4. **Missing schemes:** full paper-wide performance reproduction requires implementations or verified source for the paper's omitted algorithms and ablations. They cannot be inferred from stock application names.
5. **Long-running baselines:** finish CBR1000/2000 and the remaining multi-node CBR frequencies with repeated seeds after resolving runtime cost; do not fill missing cells with estimates.

## Build and repeat

From `/home/pratick/ndnSIM/ns-3`:

```bash
./waf --out=build-opt build --target=ndn-ndnadc-small-scale -j4
./waf --out=build-opt build --target=ndn-ndnadc-multi-node -j4
```

The completed matrix can be rerun with:

```bash
cd /home/pratick/ndnSIM/ndn-sim-review
python3 analysis/run_paper_wide.py /home/pratick/ndnSIM/ns-3
python3 analysis/summarize_paper_wide.py
```

The runner uses explicit `--RngRun=1,2,3` streams. The high-event CBR settings take substantially longer than ndnADC. Raw stdout for each completed run is in [`analysis/paper-wide/raw/`](../analysis/paper-wide/raw/); machine-readable runs and summaries are `runs.csv`, `parameter-experiments.csv`, `parameter-factor-marginals.csv`, `small-comparisons.csv`, and `multi-node-comparisons.csv` in that directory.

## Build/runtime issue fixed during evaluation

The first optimized 40-node run crashed inside NFD `Strategy::sendData`, whose `bool` function fell through without returning a value on the no-PIT-token path. The function now returns the result of `onOutgoingData`. The updated NFD source patch must be included with this evidence if sharing the results. The optimized build then succeeded, and the scenario completed.
