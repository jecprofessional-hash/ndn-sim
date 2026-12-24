# ndnADC Equation-to-Code Evidence

**Purpose:** give a reviewer a short route from each numbered equation in *A Congestion Control Protocol for NDN-Based Ad Hoc Networks* to the implementation and a reproducible way to observe it.

**Checkout:** ndnSIM/ns-3 at `/home/pratick/ndnSIM/ns-3`.  
**Evidence level:** build and example runs were performed in this checkout. Output excerpts below are captured from one run and are evidence that code paths execute; they are not statistical reproduction of the paper's reported results.  
**Paper:** cite the paper and equation numbers in the review. Do not redistribute its PDF unless you have permission.

## Important GitHub packaging note

In the outer ns-3 checkout, `.gitignore` ignores `src/ndnSIM` (line 87), and `git ls-files src/ndnSIM` reports zero tracked files. `src/ndnSIM` is itself a separate Git checkout (`named-data-ndnSIM/ndnSIM`), with NFD and ndn-cxx as nested submodules. The ndnADC work also changes those two submodules, while Wi-Fi and traffic-control changes live in the outer `named-data-ndnSIM/ns-3-dev` checkout. A complete GitHub review therefore spans **four repositories**: ns-3, ndnSIM, NFD, and ndn-cxx. A branch made only in the outer repository would omit most of the implementation. No GitHub branch or upload has been made.

## Equation map

Status key: **Implemented** means an active code path exists. **Partial** means there is a known approximation or configurable interpretation. **Comparison/scenario** means the equation supports a baseline, ablation, or test topology rather than the core ndnADC controller.

| Eq. | Role and status | Implementation location | How to observe |
|---|---|---|---|
| (1) | **Comparison initialization, implemented as an option.** Fixed-rate initial Interest interval. The optional initialization sample count is configurable; the paper does not give a fixed count in this equation. The rest of Modified-SIRC normal mode is not implemented. | [`ConsumerNdnAdc::ScheduleNextPacket`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L330), attribute registration in [`GetTypeId`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L81). | `./waf --run 'ndn-ndnadc-wifi --modifiedSircInitialization=1'` |
| (2)-(3) | **Implemented via ndnSIM's mean-deviation estimator**, configured by the consumer with the paper's RTO bounds and multiplier cap. | [`RttMeanDeviation::RetransmitTimeout`](../src/ndnSIM/utils/ndn-rtt-mean-deviation.cpp#L106); consumer configuration in [`StartApplication`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L130). | Trigger losses/timeouts in a scenario and enable `ndn.RttMeanDeviation` debug logging; compare timeout values with the estimator formula. |
| (4) | **Implemented** in Wi-Fi MAC queue measurement: queued bits divided by estimated dequeue rate, with a 1 ms floor. | [`WifiMacQueue::DoDequeue`](../src/wifi/model/wifi-mac-queue.cc#L580). | Wi-Fi BANC log prints `queueDelayMs`; queue delay rises when queued bytes build up. |
| (5)-(6) | **Implemented** using FIFO dequeue time/size samples and an EWMA. The EWMA weight is currently fixed at 0.8. | [`WifiMacQueue::DoDequeue`](../src/wifi/model/wifi-mac-queue.cc#L590). | Build/run Wi-Fi example and observe BANC logs as the queue becomes active. Queue dequeue-rate trace is also registered on `WifiMacQueue`. |
| (7) | **Implemented for local Wi-Fi MAC queue losses** as losses divided by losses plus queue capacity, over the implementation's loss window. PHY reception failures are counted separately and do not directly mark local queue congestion. | [`WifiMacQueue::RecordNdnAdcLoss` and `GetNdnAdcLossRatio`](../src/wifi/model/wifi-mac-queue.cc#L678); use in packet marking in [`runBancQueue`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L528). | Stress a Wi-Fi queue and inspect packet marks / queue loss traces. The ordinary 4-node example may not overflow its queue in every run. |
| (8) | **Implemented with an inferred reference parameter:** the signed NDNLP delay-ratio field combines local and carried absolute ratios, with the negative sign handled by CSIS rules. The local BANC reference delay is set to 5 ms because the paper does not state its numeric value; 5 ms is a working assumption, not a paper-specified constant. | [`NetDeviceTransport::runBancQueue`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L528); `m_bancReferenceDelay` initialization in [`NetDeviceTransport`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L89). | Enable transport logging and inspect returned feedback in the consumer. At a 1 ms queue-delay floor, a 1 ms reference caps the clear-queue ratio at 1 and prevents Equation (22)'s increase path from receiving ratio >1. |
| (9) | **Partial.** Per-interface neighbor delay ratios are stored and EWMA-smoothed in node-shared channel state. The smoothing coefficient is hard-coded to 0.8 rather than exposed as the paper's weighted parameter. | Receive-side update in [`NetDeviceTransport::receiveFromNetDevice`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L635); shared table in [`NdnAdcNodeState`](../src/ndnSIM/model/ndn-net-device-transport.hpp#L47). | Use a multi-node Wi-Fi scenario; inspect `rMinAvg` effects in BANC logs. A dedicated per-neighbor trace would make this equation easier to audit. |
| (10) | **Implemented:** fair-share rate from bandwidth constraint, channel capacity, and active MAC count. | [`NetDeviceTransport::updateBancRate`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L354). | BANC log field `rAllo`. |
| (11) | **Implemented:** available bandwidth from constrained channel capacity minus measured channel throughput, divided by active MAC count; paper's negative-capacity ramp fallback is included. | [`NetDeviceTransport::updateBancRate`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L387). | BANC log fields `Bava`, `Tpnow`, `delta`, and `Nf`. |
| (12) | **Implemented with a shared node/channel byte counter** and randomized 10–30 ms measurement windows. Capacity is estimated from configured Wi-Fi DataMode where available, otherwise from supported PHY modes. | [`NetDeviceTransport::updateThroughput`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L296); node-shared state in [`NdnAdcNodeState::BandState`](../src/ndnSIM/model/ndn-net-device-transport.hpp#L57). | BANC log field `Tpnow`; inspect it after the measurement window has accumulated traffic. |
| (13) | **Implemented:** throughput ratio calculated from allocated share and available capacity. | [`NetDeviceTransport::updateBancRate`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L393). | BANC log fields `Bava`, `rAllo`, and resulting `Ri`; the ratio itself can be added to logs if a reviewer needs direct display. |
| (14)-(15) | **Implemented with a cap:** adjusted node/interface rate uses the smaller throughput and minimum neighbor delay-ratio factors; factor is capped at 1.5. | [`NetDeviceTransport::updateBancRate`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L396). | BANC log fields `rAllo` and `Ri`; vary queue delay or active neighbors. |
| (16) | **Implemented:** transport schedules the next NDN frame using the paper's transmission-gap expression. | [`NetDeviceTransport::runBancQueue`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L605). | Transport logs and observed send spacing in the Wi-Fi scenario. |
| (17) | **Implemented:** δ ramps from 0.1 to 0.9, with idle reset behavior. | Activity trigger and ramp calculation in [`NetDeviceTransport::recordNodeActivity` / `updateBancRate`](../src/ndnSIM/model/ndn-net-device-transport.cpp#L274). | BANC log field `delta` changes over the ramp period. |
| (18)-(19) | **Implemented:** consumer derives `Rbase` and `Rup` from minimum and maximum BANC fair shares and `Bmax` from the largest interface capacity; configured rates are fallbacks. | [`ConsumerNdnAdc::UpdateInterfaceRates`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L191); transport accessors in [`ndn-net-device-transport.hpp`](../src/ndnSIM/model/ndn-net-device-transport.hpp#L108). | BANC allocation logs plus consumer rate response. These values are not currently emitted as dedicated consumer traces. |
| (20) | **Implemented:** multiplicative decrease on negative delay-ratio feedback, at most once per smoothed RTT. By default, Interest timeouts trigger retransmission handling but do not synthesize a negative Data ratio; this follows the paper's description of rate updates from received Data. | [`ConsumerNdnAdc::UpdateRate`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L285) and timeout handling in [`OnTimeout`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L453). | Inject negative feedback to test this branch. Set the diagnostic `TimeoutRateDecrease` attribute only to compare the previous timeout-backoff behavior. |
| (21) | **Implemented:** smoothed RTT update from accepted samples below `RTOmin`. | [`ConsumerNdnAdc::UpdateRate`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L267). | Run with Data responses and inspect/debug the smoothed RTT. No dedicated RTT trace is currently exposed. |
| (22) | **Implemented:** additive rate increase for delay ratio ≥ 1, scaled by in-flight count or γ. | [`ConsumerNdnAdc::UpdateRate`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L286). | `./waf --run 'ndn-ndnadc --delayRatio=1.2'`; inspect `rate-bps`. |
| (23) | **Implemented:** additive decrease, including the separate γ² branch when no Interests are in flight. | [`ConsumerNdnAdc::UpdateRate`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L297). | `./waf --run 'ndn-ndnadc --delayRatio=0.8'`; inspect `rate-bps`. |
| (24)-(25) | **Implemented:** BDP-based soft-window estimate and rate reduction when in-flight Interests exceed the soft threshold. | [`ConsumerNdnAdc::UpdateRate`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L309). | Raise the initial rate or lower `SoftWindowFactor`; inspect the `CurrentRate` trace and `InFlight`. |
| (26) | **Implemented:** Interest interval from average Data size and current rate, with the paper's 1 ns adjustment and fallback interval. | [`ConsumerNdnAdc::ScheduleNextPacket`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L330). | Compare send timestamps and `CurrentRate` under the injected-feedback run. |
| (27) | **Scenario equation implemented:** node movement angle in the 40-node topology. | [`ndn-ndnadc-multi-node.cpp`](../src/ndnSIM/examples/ndn-ndnadc-multi-node.cpp#L133). | `./waf --run 'ndn-ndnadc-multi-node --scheme=ndnADC'`. |
| (28)-(29) | **Comparison algorithm implemented as an optional cwnd mode**, separate from default D2Con. | [`ConsumerNdnAdc::UpdateComparisonWindow`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L242); mode attributes in [`GetTypeId`](../src/ndnSIM/apps/ndn-consumer-ndnadc.cpp#L69). | `./waf --run 'ndn-ndnadc-wifi --cwndComparison=1'`; inspect `cwnd` trace lines. |

## Build record

Successful build commands in this checkout:

```bash
./waf build --target=ndn-ndnadc --target=ndn-ndnadc-wifi --target=ndn-ndnadc-multi-node
```

All targets completed with exit code 0 and Waf reported `build finished successfully`. The final all-target build output is saved in [`ndnadc-build-log.txt`](ndnadc-build-log.txt); earlier builds compiled and linked the changed consumer, transport, and examples. For an external review, rerun the commands in clean checkouts with the matching submodule revisions.

## Reproduction commands and captured output

Run from `/home/pratick/ndnSIM/ns-3`.

### Isolated consumer feedback

This example sets `UseInjectedDelayRatio=true`, so the controlled `--delayRatio` value is not overwritten by CSIS packet fields.

```bash
./waf --run 'ndn-ndnadc --delayRatio=0.8'
./waf --run 'ndn-ndnadc --delayRatio=1.2'
```

Captured `rate-bps` excerpts from one run:

```text
# delayRatio=0.8
0.0538048 rate-bps 995098
0.0921392 rate-bps 993115
4.84807 rate-bps 225000

# delayRatio=1.2
0.0538048 rate-bps 1.03268e+06
0.0921392 rate-bps 1.04449e+06
5.2 rate-bps 5.4e+06
```

These show the decrease and increase code paths. They are one example run, not the paper's aggregate performance result.

### BANC and CSIS transport path

```bash
NS_LOG='ndn.NetDeviceTransport=info' ./waf --run 'ndn-ndnadc-wifi --initialRateMbps=10'
```

Captured log excerpt:

```text
BANC delta=0.1 channel=65572 Bf=2.4e+07 Nf=1 Tpnow=0 Bava=2.4e+06 rAllo=2.4e+06 Ri=2.4e+06 queueBytes=0 queueDelayMs=1 delayRatio=1
BANC delta=0.1 channel=65572 Bf=2.4e+07 Nf=2 Tpnow=0 Bava=1.2e+06 rAllo=1.2e+06 Ri=1.2e+06 queueBytes=0 queueDelayMs=1 delayRatio=1
```

The example shows a neighbor-count change from 1 to 2 and the fair share changing from 2.4 Mb/s to 1.2 Mb/s. This excerpt does not show queue congestion; use a stronger offered load or a queue stress scenario to observe nonzero queue delay.

### Cwnd comparison mode

```bash
./waf --run 'ndn-ndnadc-wifi --cwndComparison=1'
```

Captured trace excerpt:

```text
0.00197333 cwnd 2
0.00995067 cwnd 3
0.025334 cwnd 4
0.0390787 cwnd 5
```

### Paper-scale topology

```bash
./waf --run 'ndn-ndnadc-multi-node --scheme=ndnADC'
./waf --run 'ndn-ndnadc-multi-node --scheme=CBR'
```

One captured `ndnADC` run ended with:

```text
Consumer | Packets | Throughput(Mbps) | Full Delay (s) | Last Delay (s) | Tx Count Mean
C1      |     177 |           0.2236 |         0.0696 |         0.0578 |        2.0339
C2      |     198 |           0.2837 |         0.2413 |         0.2165 |        2.0404
C3      |      51 |           0.0830 |         0.2081 |         0.1344 |        2.1176
C4      |     288 |           0.3038 |         0.2265 |         0.2247 |        2.0069
C5      |     137 |           0.1566 |         0.0854 |         0.0249 |        2.1898
Total Average Throughput: 1.0507 Mbps
```

This single run is a smoke/performance example. Reproduce paper claims only with repeated runs, the paper's exact configuration and seeds, and matching metric definitions.

## Known qualifications for reviewers

1. Equation (8)'s numeric reference delay is not specified in the paper. The implementation currently assumes 5 ms; comparisons must disclose this assumption.
2. Equation (9) uses a fixed EWMA coefficient of 0.8; this is marked **Partial** above.
3. Equation (1) implements the stated Modified-SIRC initialization interval only. The separate Modified-SIRC normal mode is not included.
4. Wi-Fi channel capacity under adaptive rate control is an estimate: configured fixed `DataMode` is used when available; otherwise the maximum supported PHY mode is used.
5. The small Wi-Fi topology is useful for observing feedback but is not the paper's exact evaluation topology. The 40-node example supplies the closest available performance scenario.
6. Example output can vary with random streams, compiler/build configuration, and code revision. The captured values above are illustrative outputs tied to this checkout, not guaranteed constants.

## Source inclusion before sharing

Before pushing a GitHub review, create coordinated branches/commits in the four repositories above, update submodule pointers, and run the build from those exact revisions. The existing remotes are the `named-data-ndnSIM` organization remotes; no branch has been pushed.
