# Paper-wide comparison: ndnADC on the available ndnSIM implementation

**Status:** comparative evaluation with incomplete baseline coverage. The available results do **not** reproduce the paper's reported performance. They show a substantial gap that should be investigated before claiming replication.

## Executive result

The 16-point parameter experiment was repeated with three ns-3 random streams per point on the paper's six-node small topology. The current implementation's total throughput marginal means were **0.147–0.193 Mbps**, while the paper reports **3.131 Mbps** for the selected \(\gamma=0.15\) level and **3.136 Mbps** for the selected \(M_{soft}=1.5\) level. The local values are roughly 94–95% lower. The local parameter trends also do not select the paper's parameter set: the measured throughput marginal is highest at \(D_{soft}=0.975\), while \(\gamma=0.10\) has the highest throughput among the four gamma levels.

In the 40-node Nakagami scenario, local ndnADC averaged **1.0901 Mbps** over three seeds (sample SD 0.0560). The one completed same-seed CBR 200 pps run produced **1.4163 Mbps**. On that seed, ndnADC produced 1.1502 Mbps versus CBR's 1.4163 Mbps. This is opposite the paper's statement that ndnADC improves throughput by 4.05% over CBR200. Since only one CBR200 seed was completed, this is an indicative mismatch, not a statistically conclusive baseline estimate.

**Conclusion:** the equations and scenario code execute, but this paper-wide comparison does not support a paper replication claim. Tracing found an extra timeout-driven rate decrease and a very small active soft-window threshold. Removing the timeout-driven decrease from the default improved the results, but a large gap remains.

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
| γ = 0.05 | 0.1614 | 0.0305 | 0.4072 | 0.0021 | 2.9581 |
| γ = 0.10 | 0.1667 | 0.0208 | 0.3767 | 0.0020 | 2.8949 |
| γ = 0.15 | 0.1593 | 0.0174 | 0.3766 | 0.0032 | 2.8986 |
| γ = 0.20 | 0.1596 | 0.0181 | 0.3832 | 0.0022 | 2.9156 |
| Msoft = 1.00 | 0.1576 | 0.0192 | 0.3839 | 0.0022 | 2.9102 |
| Msoft = 1.25 | 0.1594 | 0.0194 | 0.3988 | 0.0023 | 2.9347 |
| Msoft = 1.50 | 0.1610 | 0.0201 | 0.3784 | 0.0022 | 2.9063 |
| Msoft = 1.75 | 0.1688 | 0.0282 | 0.3827 | 0.0028 | 2.9160 |
| Dsoft = 0.900 | 0.1481 | 0.0123 | 0.3920 | 0.0022 | 2.8894 |
| Dsoft = 0.925 | 0.1471 | 0.0085 | 0.4067 | 0.0030 | 2.9376 |
| Dsoft = 0.950 | 0.1590 | 0.0113 | 0.3925 | 0.0022 | 2.9349 |
| Dsoft = 0.975 | 0.1927 | 0.0135 | 0.3526 | 0.0019 | 2.9054 |

The paper states that \(\gamma=0.15\) gives a 3.131 Mbps average total throughput and 0.845 s average full delay; \(\gamma=0.20\) gives 3.193 Mbps. It states that \(M_{soft}=1.5\) gives 3.136 Mbps, compared with 3.191 Mbps at 1.25. Local throughput remains far below those values and does not show the same selected-level ordering. The paper's \(D_{soft}=0.9\) is reported as best for latency; locally, \(D_{soft}=0.975\) has both the highest throughput and lowest full delay marginal.

The current example reports throughput from delivered 1200-byte payloads divided by each consumer's configured active duration. Its delay and transmission-count summaries are averages of per-consumer means. This may not be identical to the paper's metric aggregation. That definition difference is a limitation, but it does not explain away the approximately 24-fold throughput gap by itself.

## Small-topology comparisons available locally

Three random streams were run for each available scheme. Values are means across the three runs.

| Scheme | Throughput (Mbps) | Full delay (s) | Last delay (s) | Tx count |
|---|---:|---:|---:|---:|
| ndnADC | 0.1488 | 0.3755 | 0.0031 | 2.8629 |
| ndnADC-nosoft | 0.8073 | 0.2802 | 0.0023 | 3.0009 |
| ndnADC-cwnd | 0.9721 | 0.4296 | 0.0372 | 2.9708 |
| ConsumerWindow (AIMD-like) | 0.3627 | 0.9130 | 0.0272 | 2.7258 |
| ConsumerPcon | 0.2146 | 0.5135 | 0.0090 | 3.0604 |
| CBR 200 pps | 1.3672 | 0.5842 | 0.0148 | 3.8647 |
| CBR 500 pps | 0.9588 | 4.4756 | 0.4227 | 5.4648 |

The no-soft ablation now has much higher throughput than ndnADC, consistent with the paper's qualitative direction, but its full delay is lower here rather than higher. ndnADC still falls well below the paper's reported throughput and CBR200 in this local setup. The high-rate CBR setting raises delay and retransmissions while lowering goodput relative to CBR200. No-share and no-router-control remain unavailable.

## 40-node wireless results

| Scheme / channel | Seeds | Total throughput mean (Mbps) | Across-seed SD |
|---|---:|---:|---:|
| ndnADC, Nakagami | 3 | 1.0901 | 0.0560 |
| CBR 200 pps, Nakagami | 1 | 1.4163 | — |
| ndnADC, Jakes | 3 | 1.0182 | 0.0506 |

The three-seed ndnADC mean under Jakes is about 6.6% below its Nakagami mean. With only three seeds per condition and no paired confidence interval, this is a limited robustness observation. The paper's Fig. 12 competitor set includes algorithms absent from this checkout, so this is not a full Fig. 12 reproduction.

## What tracing uncovered

The small-topology trace records the consumer's current rate, BANC-derived base/upper rates, smoothed RTT, soft-window threshold and activation, in-flight Interests, and timeout count. In the paper-aligned seed-1 trace, current rate reaches the configured lower bound of roughly 110–135 kbps, and 247 timeout events are recorded across the two consumers. Once the smoothed RTT settles near 2 ms, the \(M_{soft}\cdot BDP\) threshold is typically about 2–3 Interests. The soft window activates for about 27% of consumer 1's run and 43% of consumer 2's run.

There was also a code path that converted every Interest timeout into a synthetic delay ratio of −1 and applied the multiplicative rate decrease from Equation (20). The paper describes this update as using the delay ratio carried by a received Data packet; RTO is separately used for retransmission. The default now leaves the sending rate unchanged on timeout, while retaining an explicit diagnostic option to restore the old behavior. In a same-seed A/B run, disabling timeout backoff changed throughput from 0.1280 to 0.1375 Mbps with the soft window enabled. With timeout backoff disabled, the no-soft run reached 0.8170 Mbps. This shows the timeout backoff contributed to the poor result, especially in the no-soft case, but the soft-window behavior and other differences still leave a large gap to the paper.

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
