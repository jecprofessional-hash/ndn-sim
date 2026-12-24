# ndnADC Implementation Notes

## Scope

This repository contains D2Con consumer control, BANC transport pacing, CSIS fields, and Wi-Fi queue measurements for the protocol described in:

`Congestion Control/A_Congestion_Control_Protocol_for_NDN-Based_Ad_Hoc_Networks.pdf`

The implementation is a standalone ndnSIM application named `ns3::ndn::ConsumerNdnAdc`.

## Files Added

- `ns-3/src/ndnSIM/apps/ndn-consumer-ndnadc.hpp`
- `ns-3/src/ndnSIM/apps/ndn-consumer-ndnadc.cpp`
- `ns-3/src/ndnSIM/examples/ndn-ndnadc.cpp`
- `ns-3/src/traffic-control/model/ndnadc-banc-queue-disc.h`
- `ns-3/src/traffic-control/model/ndnadc-banc-queue-disc.cc`
- `ns-3/src/traffic-control/wscript`
- `ns-3/src/ndnSIM/model/ndn-net-device-transport.hpp`
- `ns-3/src/ndnSIM/model/ndn-net-device-transport.cpp`
- `ns-3/src/ndnSIM/ndn-cxx/ndn-cxx/lp/tlv.hpp`
- `ns-3/src/ndnSIM/ndn-cxx/ndn-cxx/lp/field-decl.hpp`
- `ns-3/src/ndnSIM/ndn-cxx/ndn-cxx/lp/fields.hpp`

## Equation Status

Status markers:

- `[x]` implemented and active in the current code.
- `[~]` approximated, configurable, or implemented only at the queue-disc layer.
- `[ ]` still requires implementation.

### D2Con Consumer Equations

- `[x]` Equation (1): optional Modified-SIRC initialization interval (`UseModifiedSircInitialization`, `ModifiedSircRate`). The sample count before leaving initialization is configurable because the paper does not specify a fixed count.
- `[x]` Equations (2)-(3): the ndnSIM mean-deviation estimator uses `SRTT + 4 * RTTvar`, applies the bounded multiplier, and is configured with the paper's 200 ms / 200 s limits and multiplier cap of 2.
- `[x]` Equation (18): `Rbase` is discovered as the minimum live allocation across local NDN transports, with the configured rate as startup fallback.
- `[x]` Equation (19): `Rup` is discovered as the maximum live allocation across local NDN transports, with the configured rate as startup fallback.
- `[x]` Equation (20): multiplicative decrease limited by smoothed RTT.
- `[x]` Equation (21): smoothed RTT update.
- `[x]` Equation (22): additive rate increase.
- `[x]` Equation (23): additive decrease includes the separate `gamma^2` branch for zero in-flight Interests.
- `[x]` Equation (24): soft-window BDP estimate.
- `[x]` Equation (25): soft-window rate reduction.
- `[x]` Equation (26): Interest pacing interval.
- `[x]` Consumer rate bounds `[0.1 * Rbase, 3 * Rup]`.
- `[x]` In-flight accounting and retransmission timeout tracking. A separate timeout-triggered rate decrease is available only as a diagnostic option and is disabled by default.
- `[x]` Atomic `CurrentRate` tracing after feedback and bounds are applied.
- `[x]` Equations (28)-(29): optional `UseCwndComparison` mode applies the paper's modified window update, with `InitialCwnd` and `SlowStartThreshold` attributes. This mode replaces D2Con consumer control for the cwnd ablation.

## BANC Queue Discipline

`NdnAdcBancQueueDisc` implements the queue-side BANC equations:

- `[x]` Equation (4): queue delay from queued bits and estimated dequeuing rate.
- `[x]` Equations (5)-(6): instantaneous and EWMA dequeuing-rate estimation.
- `[x]` Equation (7): Wi-Fi MAC queue overflow/drop counters compute the queue loss ratio using the queue capacity. PHY receive failures are tracked separately and do not mark queue congestion.
- `[x]` Equation (8): signed delay-ratio LP packet field.
- `[~]` Equation (9): live per-interface neighbor delay-ratio EWMA is maintained in node-shared channel state; the EWMA weight is fixed at 0.8 rather than exposed as a parameter.
- `[x]` Equation (10): allocated rate `Rfallo = delta * Bf / Nf`.
- `[x]` Equation (11): queue-level available-bandwidth sampling in the live NDN transport path.
- `[x]` Equation (12): byte counters and variable measurement windows are shared by all transports of a node on the same Wi-Fi channel.
- `[x]` Equation (13): throughput-ratio calculation.
- `[x]` Equations (14)-(15): rate allocation uses a node-shared per-channel active MAC table and per-interface neighbor delay-ratio entries. Entries are learned from received Wi-Fi PSDUs (including management traffic) and expire after the configured neighbor lifetime.
- `[x]` Equation (16): packet transmission gap/pacing in the live NDN transport path.
- `[x]` Equation (17): dynamic `delta` ramp from `0.1` to `0.9`, with idle reset.

The standalone queue discipline exposes `QueueDelay`, `DequeuingRate`, `AllocatedRate`, and `DelayRatio` traces. Its `NeighborCount` and `NeighborDelayRatio` are configurable stand-ins; the live NDN transport path maintains expiring node-shared channel and per-interface neighbor state.
- Configurable parameters for `Rinit`, `Rbase`, `Rup`, `Bmax`, `gamma`, `Msoft`, `Dsoft`, `alpha`, and estimated Data size.

## Trace Sources

`ConsumerNdnAdc` exposes:

- `CurrentRate`: current Interest rate in bits per second.
- `DelayRatio`: delay-ratio feedback used by D2Con.
- `InFlight`: current number of outstanding Interests.

## Feedback Representation

The implementation carries a signed delay-ratio field in NDNLP packets. `ConsumerNdnAdc` consumes that field when present, then falls back to an LP congestion mark or the configured `DelayRatio` attribute. The small `ndn-ndnadc` example enables `UseInjectedDelayRatio` so its `--delayRatio` runs isolate the D2Con equation branches rather than being overwritten by packet-carried feedback.

The BANC queue discipline remains installable through `TrafficControlHelper`, and the live NDN face path now applies the same BANC pacing in `NetDeviceTransport::doSend()`. This is necessary because ndnSIM's NDN transport sends frames directly through `NetDevice::Send()` rather than through ns-3's IP traffic-control layer.

CSIS metadata is carried in registered NDNLP fields. The transport also maps a negative delay ratio to an existing LP congestion mark scaled by `1000`; `ConsumerNdnAdc` decodes that mark back into numeric negative feedback.

### Remaining Integration Work

- `[x]` Add CSIS MAC-address and signed delay-ratio metadata to the NDN LP packet path.
- `[x]` Calculate packet-loss ratios from Wi-Fi MAC queue drops. PHY reception failures are accounted separately as wireless losses.
- `[x]` Maintain expiring neighbor and interface delay-ratio entries in node-shared per-channel state.
- `[x]` Implement dynamic `delta` ramping and idle-state detection.
- `[x]` Connect BANC pacing to `NetDeviceTransport::doSend()`.
- `[x]` Discover `Rbase` and `Rup` from live interface allocations.

### Evaluation equations

- `[x]` Equation (27): node movement angle is used in `ndn-ndnadc-multi-node`.
- `[x]` Equation (1) can be enabled for the Modified-SIRC initialization phase. Its post-initialization SIRC algorithm is a separate comparison scheme and is outside ndnADC's control loop.

## Build Validation

The `ndn-ndnadc`, `ndn-ndnadc-wifi`, and `ndn-ndnadc-multi-node` targets have built successfully in this checkout. The equation-to-code map, build commands, captured output excerpts, and known qualifications are in [`doc/ndnadc-equation-evidence.md`](../ns-3/doc/ndnadc-equation-evidence.md).
