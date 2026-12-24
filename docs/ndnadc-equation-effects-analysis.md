# ndnADC Equation Effects: Simulation Analysis

## Executive summary

This report examines whether selected equation-driven behaviors are visible in the current ndnSIM implementation. Controlled delay-feedback runs show the consumer rate falling under low feedback, rising under high feedback, and falling under negative feedback. A four-node Wi-Fi run shows the BANC allocation responding to the number of active neighbors and its activity ramp. The optional congestion-window comparison grows quickly below its threshold and more slowly after crossing it.

These results demonstrate selected code paths and their direction of effect. They do **not** establish that every paper equation is implemented exactly or that the paper's reported performance has been reproduced. The consumer example also has BANC-derived rate bounds, and timeouts can change the rate; the observed rate is the combined controller behavior. The wireless measurements are from one run, not a seed sweep.

## Experiment setup

### Consumer rate response

The `ndn-ndnadc` example uses a consumer, an intermediate NDN router, and a producer over two point-to-point links configured at 5 Mb/s and 10 ms per link. The consumer runs for 5 seconds in a 6-second simulation and uses 1200-byte Data payloads. `UseInjectedDelayRatio=true` provides a fixed feedback value for each run. Initial rate is 1 Mb/s unless stated otherwise.

Commands:

```bash
cd /home/pratick/ndnSIM/ns-3
./waf --run 'ndn-ndnadc --delayRatio=0.8'
./waf --run 'ndn-ndnadc --delayRatio=1.0'
./waf --run 'ndn-ndnadc --delayRatio=1.2'
./waf --run 'ndn-ndnadc --delayRatio=-1.0'
```

Each command completed with exit code 0. Captured traces are in [`consumer-low.log`](../analysis/raw/consumer-low.log), [`consumer-neutral.log`](../analysis/raw/consumer-neutral.log), [`consumer-high.log`](../analysis/raw/consumer-high.log), and [`consumer-negative.log`](../analysis/raw/consumer-negative.log). The parsed summary is [`consumer-summary.json`](../analysis/raw/consumer-summary.json).

### BANC allocation and window comparison

The `ndn-ndnadc-wifi` example uses four Wi-Fi nodes, a configured 24 Mb/s data mode, and two CBR interferers. The BANC trace was captured with:

```bash
cd /home/pratick/ndnSIM/ns-3
NS_LOG='ndn.NetDeviceTransport=info' ./waf --run 'ndn-ndnadc-wifi --initialRateMbps=10'
```

The optional window comparison and Modified-SIRC initialization modes were also run:

```bash
./waf --run 'ndn-ndnadc-wifi --cwndComparison=1'
./waf --run 'ndn-ndnadc-wifi --modifiedSircInitialization=1'
```

The raw output is in [`wifi-banc.log`](../analysis/raw/wifi-banc.log), [`wifi-cwnd.log`](../analysis/raw/wifi-cwnd.log), and [`wifi-sirc-init.log`](../analysis/raw/wifi-sirc-init.log). Parsed wireless summaries are in [`wireless-summary.json`](../analysis/raw/wireless-summary.json).

## Results

### Consumer rate response: Eqs. 20, 22, 23, and 26

| Injected delay ratio | Rate updates | First traced rate | Lowest traced rate | Highest traced rate | Last traced rate | Observed response |
|---:|---:|---:|---:|---:|---:|---|
| 0.8 | 62 | 995,098 bit/s | 215,826 bit/s | 995,098 bit/s | 225,000 bit/s | Rate fell under below-one feedback. The final update is after most rate decrease had occurred. |
| 1.0 | 1 | 800,000 bit/s | 800,000 bit/s | 800,000 bit/s | 800,000 bit/s | The only recorded rate change occurred at a timeout at 5.2 s. Eq. 22's increase term is zero at a ratio of 1; this run does not provide a clean neutral-feedback trace because the timeout invokes Eq. 20. |
| 1.2 | 218 | 1,032,680 bit/s | 1,032,680 bit/s | 6,750,000 bit/s | 5,400,000 bit/s | Rate rose under above-one feedback, then changed with the soft-window and rate-bound logic. |
| -1.0 | 13 | 800,000 bit/s | 66,812 bit/s | 800,000 bit/s | 66,812 bit/s | Negative feedback invoked multiplicative decrease; subsequent rate behavior also includes timing, timeout, and bound effects. |

The direction of the low and high feedback responses is consistent with Eqs. 22–23. The negative-feedback trace is consistent with Eq. 20's multiplicative decrease.

The same runs include `InFlight` trace events. The first four observed send gaps are 9.6 ms in all four runs. With 1200-byte initial Data and a 1 Mb/s initial rate, Eq. 26 predicts 9.6 ms plus 1 ns. The median of the last ten observed gaps is 89.91 ms for ratio 0.8, 12.25 ms for ratio 1.0, 2.575 ms for ratio 1.2, and 191.84 ms for ratio -1.0. This pacing trend is consistent with the rate moving down or up, but those late intervals also include changing Data size estimates, feedback, timeout events, and outstanding packets. The neutral run's only rate update is a timeout at 5.2 s; Eq. 22 has zero increase at ratio 1, so the neutral run is not a clean controller-only baseline.

The final rate values should not be read as isolated single-equation outputs: Eqs. 18–19 and 24–25, timeout handling, and BANC updates can affect the same consumer.

### BANC allocation: Eqs. 10–17

The Wi-Fi capture contains 6,203 BANC log records. In that run:

- The logged active-neighbor count (`Nf`) changes from 1 to 2 and later to 4.
- At `Nf=1`, the first logged fair share (`rAllo`) is 2.4 Mb/s. At `Nf=2`, it is initially 1.2 Mb/s, as expected from sharing the 2.4 Mb/s constrained allocation across two active neighbors.
- The activity factor `delta` increases from 0.1 to 0.9, showing the configured ramp in Eq. 17.
- Estimated throughput `Tpnow` ranges from 0 to 6.764 Mb/s; available bandwidth `Bava` ranges from 0.196 to 5.397 Mb/s in this run.
- `queueBytes` reaches 41,052 bytes, but `queueDelayMs` remains at the 1 ms floor for every record. This run therefore shows allocation and activity changes, but does not demonstrate a changing queue-delay estimate or an above-floor congestion signal.

The BANC trace supports that the allocation logic responds to changes in the active-neighbor count and measured traffic. It does not validate all terms independently: the log has no direct trace for every internal ratio, and the one run does not show queue-delay variation.

### Optional congestion-window comparison: Eq. 28 observed; Eq. 29 not demonstrated

The `--cwndComparison=1` run records 1,987 window updates. The trace starts at 2 Interests, reaches the configured slow-start threshold of 14 at about 0.173 s, and reaches 64.3858 by 9.996 s. Growth becomes much smaller after the threshold, consistent with the two branches of Eq. 28. The window does not decrease in this run, so it does **not** demonstrate Eq. 29's decrease branch.

### Modified-SIRC initialization: Eq. 1 not directly measured here

The initialization option completed, but this example does not trace Interest send timestamps or the selected initialization interval. Its rate trace cannot establish the Eq. 1 pacing interval. Eq. 1 therefore remains unverified by this analysis run.

## Interpretation and limits

The observed outputs support a behavioral claim: the implementation's rate, BANC allocation, and optional window paths respond in the expected directions for the tested conditions. They are useful implementation evidence for the equations noted above.

This is not a full paper replication analysis. In particular:

1. Each scenario was run once. There are no multi-seed means, confidence intervals, or statistical significance claims.
2. The consumer experiment injects a fixed feedback ratio and uses a small point-to-point topology. It isolates feedback direction better than it represents a mobile ad hoc network.
3. BANC values come from one four-node Wi-Fi scenario; the queue-delay estimate stayed at its floor.
4. Eq. 1 and Eq. 29's decrease branch were not observed in these runs. Eq. 9 also remains a partial implementation because its smoothing weight is fixed at 0.8, as documented in the equation map.
5. The paper-scale 40-node example is not used for these results. Its output is not needed to establish these controlled equation behaviors, and no repeated paper-scale comparison is claimed.

For a claim that the paper is fully replicated, the next evidence should add direct traces for Eq. 1 pacing, Eq. 9 neighbor smoothing, queue delay above the floor, Eq. 29 decrease, and a repeated-seed paper-scale comparison using the paper's metric definitions.

## Reproducibility files

Raw simulator output and machine-readable summaries are included under [`analysis/raw/`](../analysis/raw/README.md). The earlier equation-to-code map remains the index for source locations: [`ndnadc-equation-evidence.md`](ndnadc-equation-evidence.md).
