# Paper-wide comparison of ndnADC

**Status:** corrected and rerun comparison; useful evidence of equation behavior, but not a complete replication of every paper figure. The results below come from the corrected local source and are reproducible with the commands later in this report.

## Main finding

The first comparison was misleading because a local transport parameter blocked the feedback loop. Queue delay has a 1 ms floor in this scenario, while `NetDeviceTransport` also used a 1 ms BANC reference delay. The local ratio was therefore at most 1 when the queue was clear, and the consumer's `min(carried ratio, local ratio)` update could not receive the ratio above 1 needed to increase its rate under Equation (22). The paper does not state a numeric BANC reference delay. I set it to **5 ms** as an explicit working assumption, consistent with the paper's initial ratio of 5 and the 1 ms queue-delay floor; this is not a paper-confirmed parameter.

With that correction and timeout rate reduction disabled by default (the paper applies Equation (20) on received Data feedback, while timeouts trigger retransmission), ndnADC's small-topology throughput rose from about **0.15 Mbps to 1.614 Mbps** over three seeds. In the 40-node Nakagami scenario it averaged **1.617 Mbps** over three seeds. This is a large, expected response to the feedback equations becoming operative. It does not establish exact reproduction: the reference delay is inferred, not specified, and several paper baselines and ablations are absent from this checkout.

## Comparison coverage

| Paper component | Local coverage | Completed runs |
|---|---|---:|
| Table VIII parameter design | All 16 orthogonal-array settings, 3 random streams each | 48 |
| Fig. 10 ablations | ndnADC, no-soft-window, and cwnd variants, 3 streams each | 9 |
| Fig. 11 available schemes | ndnADC, stock ConsumerWindow (AIMD-like), stock ConsumerPcon, CBR 200/500 pps; 3 streams each | 21 |
| Fig. 12 40-node Nakagami | ndnADC and CBR200; 3 streams each | 6 |
| Fig. 13 Jakes check | ndnADC, 3 streams | 3 |
| Paper-specific missing schemes | SIRC, full Modified-SIRC, FleCom, AMM-CC, AECCF, no-share, no-routerCC | Not available |
| Other CBR rates | Small CBR1000/2000 and multi-node CBR500/1000/2000 | Not run |

The stock ConsumerWindow and ConsumerPcon applications are comparison substitutes, not verified reproductions of the paper's customized AIMD and PCON configurations. Results for them cannot be labeled as exact implementations of the paper baselines.

## Parameter experiment

Each marginal averages 12 run-level observations (four design rows × three random streams). The standard deviation is across those 12 run-level means. Throughput is the sum of the two consumer goodput values printed by the example.

| Factor level | Throughput mean (Mbps) | Across-run SD | Full delay mean (s) | Last delay mean (s) | Tx count mean |
|---|---:|---:|---:|---:|---:|
| γ = 0.05 | 1.931 | 0.261 | 0.354 | 0.0038 | 3.311 |
| γ = 0.10 | 1.924 | 0.262 | 0.355 | 0.0039 | 3.315 |
| γ = 0.15 | 1.904 | 0.255 | 0.362 | 0.0036 | 3.335 |
| γ = 0.20 | 1.930 | 0.251 | 0.357 | 0.0039 | 3.321 |
| Msoft = 1.00 | 1.917 | 0.246 | 0.357 | 0.0037 | 3.328 |
| Msoft = 1.25 | 1.921 | 0.257 | 0.358 | 0.0037 | 3.322 |
| Msoft = 1.50 | 1.924 | 0.264 | 0.356 | 0.0038 | 3.318 |
| Msoft = 1.75 | 1.926 | 0.261 | 0.356 | 0.0039 | 3.315 |
| Dsoft = 0.900 | 1.626 | 0.018 | 0.293 | 0.0027 | 3.099 |
| Dsoft = 0.925 | 1.776 | 0.030 | 0.318 | 0.0030 | 3.185 |
| Dsoft = 0.950 | 2.014 | 0.037 | 0.354 | 0.0036 | 3.325 |
| Dsoft = 0.975 | 2.272 | 0.019 | 0.462 | 0.0059 | 3.674 |

The paper identifies γ=0.15 and Msoft=1.5 as selected settings, reporting total throughput around 3.13 Mbps for those cases; the corrected local marginals are around 1.90 and 1.92 Mbps. The local Dsoft trend is clear: higher Dsoft increases throughput and delay. It does not match the paper's stated preference for Dsoft=0.9 when minimizing latency, because the local Dsoft=0.9 case has the lowest delay but also the lowest throughput. This is partial qualitative agreement with a throughput/latency tradeoff, not a numeric match.

## Available small-topology scheme comparison

Three random streams per scheme; values are run means.

| Scheme | Throughput (Mbps) | Full delay (s) | Last delay (s) | Tx count |
|---|---:|---:|---:|---:|
| ndnADC | 1.614 | 0.295 | 0.0025 | 3.107 |
| ndnADC no soft window | 2.324 | 0.468 | 0.0072 | 3.688 |
| ndnADC cwnd | 1.186 | 1.002 | 0.0351 | 5.015 |
| ConsumerWindow (AIMD-like) | 0.258 | 1.410 | 0.0644 | 2.686 |
| ConsumerPcon | 0.173 | 0.717 | 0.0078 | 3.445 |
| CBR 200 pps | 1.196 | 0.748 | 0.0025 | 4.241 |
| CBR 500 pps | 1.537 | 2.129 | 0.517 | 4.542 |

In this setup the no-soft variant has higher goodput and delay than ndnADC, which supports the expected role of the soft window as a delay-control mechanism. The cwnd ablation has lower goodput and substantially higher delay and retransmission count. These are local observations; paper figure-level numerical equivalence depends on matching topology, traffic schedules, and metric definitions.

## 40-node wireless results

The corrected ndnADC mean under Nakagami is **1.617 Mbps** (3 seeds; SD 0.092 Mbps). CBR200 averaged **1.666 Mbps** (3 seeds; SD 0.216 Mbps). Under Jakes, ndnADC averaged **1.018 Mbps** (3 seeds; SD 0.051 Mbps), about 37% below the Nakagami mean in these runs. These are three-seed descriptive comparisons; they are not paired confidence tests.

The paper reports ndnADC throughput 4.05% higher than CBR200 in its 40-node comparison. Here, the ndnADC mean is about **2.9% lower** than CBR200. That is a clear mismatch in the direction of the reported result. Different rate, fading, schedule, or metric settings may account for the difference, but the current evidence does not determine which one.

## Evidence that the equations affect runtime behavior

The trace includes current rate, BANC-derived base and upper rates, smoothed RTT, soft-window threshold and activation, in-flight Interests, and timeout count. With the 5 ms reference, the carried/local ratio can exceed 1 and Equation (22) raises the sending rate: a seed-1 control trace reached a median current rate around 2.19 Mbps and a maximum around 4.05 Mbps, compared with the previous run's rate falling to roughly 0.11–0.14 Mbps. The soft-window ablation also increased throughput (2.324 versus 1.614 Mbps) while increasing full delay (0.468 versus 0.295 s), showing a visible control effect.

Timeouts remain a limitation: the old code applied Equation (20) with a synthetic ratio of −1 on every timeout. That behavior is now off by default because the paper's rate update is based on ratio feedback carried by received Data, with timeout used for retransmission. An optional diagnostic switch retains the old behavior for comparison. This interpretation is based on the paper's algorithm description and should be checked against any additional text or author code if available.

## Limits on the replication claim

1. The 5 ms reference delay is an informed local assumption; the paper does not provide its numeric value. This is the main remaining parameter uncertainty and must be disclosed.
2. Paper-specific SIRC, Modified-SIRC, FleCom, AMM-CC, AECCF and two ablations are absent, so the full competitor table cannot be recreated from this repository.
3. The current scenario output averages consumer means and counts retransmission attempts as `retxCount + 1`. The paper's exact aggregation and packet inclusion rules may differ.
4. The exact consumer schedules, content changes, cache settings, stream assignments, channel parameters, and mobility need a line-by-line check against the paper's tables and figures.
5. Higher CBR traffic rates are expensive to simulate. They are omitted rather than estimated.

Therefore, the defensible claim is: **the ndnADC equations are active in the simulator and produce measurable control effects; after correcting a feedback-floor issue, the results moved substantially toward the paper's expected behavior. The current evidence is not yet a complete or exact paper replication.**

## Reproduce

From the review repository:

```bash
python3 analysis/run_paper_wide.py /home/pratick/ndnSIM/ns-3
python3 analysis/summarize_paper_wide.py
```

The runner uses `RngRun=1,2,3` for the matrix and writes each run's full output under [`analysis/paper-wide/raw/`](../analysis/paper-wide/raw/). Summaries are in `runs.csv`, `parameter-experiments.csv`, `parameter-factor-marginals.csv`, `small-comparisons.csv`, and `multi-node-comparisons.csv`.

## Build/runtime issue recorded

The first optimized 40-node run crashed because NFD `Strategy::sendData` could fall through without returning a boolean on the no-PIT-token path. That function now returns the result of `onOutgoingData`. Include the NFD source patch with the simulator changes when sharing this evidence.
