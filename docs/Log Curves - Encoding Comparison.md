# Log Curves — Encoding Comparison

Where the log curves I work with put their middle gray, how far they reach above and below it, and how many code values a stop costs. The point is to compare OSD Log8P413 against the working spaces it competes with and against the camera logs that come into the grade.

Sixteen curves, all measured the same way, from the encoder and decoder functions published in OSD Transform v2.5.2.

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
| FilmLight T-Log | 0.39657 | 128.000 | +9.47 | none | 9.47 \* | 63.5 | 50.9 | 65.5 |
| Fujifilm F-Log | 0.45932 | 7.281 | +5.34 | −7.66 | 13.00 | 97.0 | 57.3 | 105.9 |
| Fujifilm F-Log2 | 0.39101 | 58.251 | +8.34 | −7.66 | 16.00 | 70.9 | 47.7 | 75.5 |
| RED Log3G10 | 0.33333 | 184.322 | +10.00 | none | 10.00 \* | 63.3 | 37.9 | 69.1 |
| Sony S-Log3 | 0.41056 | 38.421 | +7.74 | −4.00 | 11.74 | 74.6 | 52.5 | 78.7 |

\* No toe. The log segment continues below code 0, so the span is open-ended; the figure given is the distance from middle gray to the top of the encoding.

DJI D-Log M is left out: the DCTL marks it as work in progress and inaccurate.

## How the figures are obtained

Everything comes from the linear-to-log and log-to-linear functions of OSD Transform v2.5.2, with code values normalised so that 1.0 is 1023 in 10-bit. The script under `derivations/` reproduces the table.

- **Middle gray code**: the encoder evaluated at a linear value of 0.18.
- **Clip**: the decoder evaluated at code 1.0. This is the linear value the curve can still carry at the top of a full-range container.
- **Stops above middle gray**: log2 of clip divided by 0.18.
- **Toe**: the linear breakpoint in the encoder, read backwards from the log segment. Stops below is log2 of 0.18 divided by that breakpoint. A curve with no breakpoint is marked none.
- **Log span**: stops above plus stops below.
- **Codes/stop**: 1023 times the derivative of the encoder with respect to log2 of the linear value, at the stated point. It is the reciprocal of the slope expressed in stops per code value.

The three codes/stop columns are sampled rather than swept because the rate is not constant on most of these curves. At middle gray is exactly 0.18. At the bottom of the log segment is 0.02, or the breakpoint itself when the log segment starts higher. At the top is the clip value.

## Reading the table

**Only two curves hold a constant rate.** OSD Log8P413 and ACEScct both encode log2 of the linear value with no additive offset, so a stop always costs the same number of code values, at any exposure. Everything else drifts, and the drift is not a defect: it is the cost of the offset each design uses to keep the low end well behaved.

**DaVinci Intermediate is not a pure log in its log segment.** Its curve is `(log2(x + 0.0075) + 7) * 0.07329248`, so what it encodes is log2 of x plus an offset. The rate is 75.0 code values per stop near the top and 54.5 at the bottom of the segment; the usual 75 figure only describes the highlights.

**Shadow reach is where the curves disagree most.** From −3.84 stops at the toe for Canon Log3 to −7.66 for F-Log and F-Log2, with no floor at all on the four curves marked none.

**Headroom is not the same thing as span.** DJI D-Log2 carries more stops above middle gray than ARRI LogC4 (+11.37 against +11.35) while its toe sits only 2.64 stops down, so it gives up total range to buy highlight protection. DaVinci Intermediate does the opposite.

**Middle gray is all over the place.** From 0.27840 for LogC4 to 0.48827 for Apple Log. Two curves happen to land on the same value: ARRI LogC3 and Fujifilm F-Log2, both at 0.39101.

## Caveats

- **Canon Log2** is normalised differently in the DCTL: code 1.0 decodes to 30.3 times middle gray, while Canon's own reference puts 800 % reflectance at code 0.837. Its clip column is therefore not comparable to the others as it stands.
- **DJI D-Log2** has two log segments around middle gray, with a different rate above and below. The middle gray figure falls in the lower one.
- **Curves with no toe** are not directly comparable on span. Their feet run under code 0 and into negative linear values: code 0 decodes to −0.0181 on LogC4, −0.0100 on Log3G10, −0.0046 on T-Log and −0.0038 on Canon Log2. No published figure here describes what those curves do below the container floor.
- Code 0 does not always mean a linear value of zero. DaVinci Intermediate is the only curve in the table where it does.

## What this means for OSDwcs

OSD Log8P413 sits at the generous end of the working spaces without paying for it in precision. Its span of 15.01 stops is within half a stop of the three widest curves here (F-Log2 16.00, BMD Film Gen 5 15.44, DaVinci Intermediate 15.22), and it holds 60 code values per stop over the whole segment, where DaVinci Intermediate loses more than a quarter of its rate at the bottom and ACEScct gives up 1.6 code values per stop to buy 0.26 more stops of highlight.

That trade came out of the design targets in the white paper, not out of this comparison, but the comparison is where the numbers can be checked.
