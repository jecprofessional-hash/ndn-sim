# Raw analysis outputs

The logs are simulator stdout/stderr captured from the commands listed in `docs/ndnadc-equation-effects-analysis.md`.

- `consumer-low.log`, `consumer-neutral.log`, `consumer-high.log`, and `consumer-negative.log`: fixed-delay-ratio consumer runs at the example's default initial rate of 1 Mb/s.
- `consumer-summary.json`: parsed counts and rate extrema for those runs.
- `wifi-banc.log`: BANC trace from the four-node Wi-Fi scenario; 6,203 BANC records.
- `wifi-cwnd.log`: window comparison trace.
- `wifi-sirc-init.log`: optional Modified-SIRC initialization example trace. It does not trace Interest send intervals, so it cannot validate Eq. 1's interval directly.
- `wireless-summary.json`: parsed summaries for BANC and cwnd traces.
- `exploratory-low-load/`: extra runs with a 0.1 Mb/s initial rate. They are retained for transparency but are not used for the report's main table because the changing BANC bounds and end-of-run timeout behavior complicate interpretation.
