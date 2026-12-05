# Log Curves — Encoding Comparison

Where the curves put their middle gray, how far they reach above and below it, and what a stop costs in 10-bit code values at middle gray. Same method for all of them: middle gray is a linear value of 0.18, code values are normalised so that 1.0 is 1023, and the toe is the linear breakpoint of the encoder.

| Curve | Middle gray code | Clip, linear at code 1.0 | Stops above middle gray | Stops below, to the toe | Log span | Codes/stop at middle gray |
| --- | --- | --- | --- | --- | --- | --- |
| OSD Log8P413 | 0.41300 | 185.390 | +10.01 | −5.00 | 15.01 | 60.0 constant |
| ACEScct | 0.41359 | 222.861 | +10.27 | −4.53 | 14.80 | 58.4 constant |
| DaVinci Intermediate | 0.33604 | 100.000 | +9.12 | −6.10 | 15.22 | 72.0 varies |
| Apple Log | 0.48827 | 12.000 | +6.06 | −4.17 | 10.23 | 83.0 varies |
| ARRI LogC3 (EI 800) | 0.39101 | 55.080 | +8.26 | −4.09 | 12.34 | 72.3 varies |
| ARRI LogC4 | 0.27840 | 469.800 | +11.35 | none | 11.35 \* | 57.2 varies |
| BMD Film Gen 5 | 0.38356 | 222.861 | +10.27 | −5.17 | 15.44 | 59.8 varies |
| Canon Log2 | 0.37986 | 30.345 | +7.40 | none | 7.40 \* | 81.6 varies |
| Canon Log3 | 0.33096 | 16.298 | +6.50 | −3.84 | 10.34 | 82.5 varies |
| DJI D-Log | 0.39876 | 41.999 | +7.87 | −4.53 | 12.39 | 74.5 varies |
| DJI D-Log2 | 0.30499 | 475.000 | +11.37 | −2.64 | 14.00 | 60.8 varies |
| Fujifilm F-Log | 0.45932 | 7.281 | +5.34 | −7.66 | 13.00 | 97.0 varies |
| Fujifilm F-Log2 | 0.39101 | 58.251 | +8.34 | −7.66 | 16.00 | 70.9 varies |
| RED Log3G10 | 0.33333 | 184.322 | +10.00 | none | 10.00 \* | 63.3 varies |
| Sony S-Log3 | 0.41056 | 38.421 | +7.74 | −4.00 | 11.74 | 74.6 varies |

\* No toe: the log segment runs below code 0, so the span is open-ended and the figure given is the distance from middle gray to the top of the encoding.

Only OSD Log8P413 and ACEScct hold a constant rate: both encode log2 of the linear value with no additive offset. Everywhere else the rate drifts across the segment, so the figure describes middle gray and nothing above or below it.

The script under `derivations/` holds the formulas and reproduces the table, and also measures the rate at the bottom and at the top of the log segment.
