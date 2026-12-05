# Log Curves — Encoding Comparison

Where the curves put their middle gray, how far they reach above and below it, and what a stop costs in 10-bit code values. Same method for all of them: middle gray is a linear value of 0.18, code values are normalised so that 1.0 is 1023, and the toe is the linear breakpoint of the encoder.

| Curve | Middle gray code | Clip, linear at code 1.0 | Stops above middle gray | Stops below, to the toe | Log span | Codes/stop at middle gray | Codes/stop at the bottom of the log segment | Codes/stop at the top |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OSD Log8P413 | 0.41300 | 185.390 | +10.01 | −5.00 | 15.01 | 60.0 | 60.0 | 60.0 |
| ACEScct | 0.41359 | 222.861 | +10.27 | −4.53 | 14.80 | 58.4 | 58.4 | 58.4 |
| DaVinci Intermediate | 0.33604 | 100.000 | +9.12 | −6.10 | 15.22 | 72.0 | 54.5 | 75.0 |
| Apple Log | 0.48827 | 12.000 | +6.06 | −4.17 | 10.23 | 83.0 | 59.0 | 87.4 |
| ARRI LogC3 (EI 800) | 0.39101 | 55.080 | +8.26 | −4.09 | 12.34 | 72.3 | 51.8 | 76.1 |
| ARRI LogC4 | 0.27840 | 469.800 | +11.35 | none | 11.35 \* | 57.2 | 27.2 | 66.3 |
| BMD Film Gen 5 | 0.38356 | 222.861 | +10.27 | −5.17 | 15.44 | 59.8 | 48.4 | 61.6 |
| Canon Log2 | 0.37986 | 30.345 | +7.40 | none | 7.40 \* | 81.6 | 55.1 | 86.8 |
| Canon Log3 | 0.33096 | 16.298 | +6.50 | −3.84 | 10.34 | 82.5 | 26.1 | 112.6 |
| DJI D-Log | 0.39876 | 41.999 | +7.87 | −4.53 | 12.39 | 74.5 | 51.1 | 79.0 |
| DJI D-Log2 | 0.30499 | 475.000 | +11.37 | −2.64 | 14.00 | 60.8 | 60.8 | 62.8 |
| Fujifilm F-Log | 0.45932 | 7.281 | +5.34 | −7.66 | 13.00 | 97.0 | 57.3 | 105.9 |
| Fujifilm F-Log2 | 0.39101 | 58.251 | +8.34 | −7.66 | 16.00 | 70.9 | 47.7 | 75.5 |
| RED Log3G10 | 0.33333 | 184.322 | +10.00 | none | 10.00 \* | 63.3 | 37.9 | 69.1 |
| Sony S-Log3 | 0.41056 | 38.421 | +7.74 | −4.00 | 11.74 | 74.6 | 52.5 | 78.7 |

\* No toe: the log segment runs below code 0, so the span is open-ended and the figure given is the distance from middle gray to the top of the encoding.

The script under `derivations/` holds the formulas and reproduces the table.
