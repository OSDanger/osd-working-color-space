# OSD Working Color Space - Design Notes

Date: 2026-10-24

Companion to the [white paper](OSD%20Working%20Color%20Space%20-%20White%20Paper.md). The white paper specifies the space. These notes record what I set out to achieve, what landed, and how OSDwcs measures against the working spaces I did not use.

The figures below come from the encoding functions themselves. For OSD Log8P413 I used the constants in the white paper. For DaVinci Intermediate I used the parameters published by Blackmagic Design in the DaVinci Resolve 17 Wide Gamut Intermediate specification (v1.1), and I reproduced their published mapping table before running any comparison. Code values are 10-bit (0 to 1023).

---

## Design targets: OSD Log8P413

The targets I set before writing the curve, in the order they matter to me.

| # | Target | Outcome |
| --- | --- | --- |
| 1 | Linear exposure control with printer lights and offset, and intuitive LGGO grading | Met |
| 2 | One stop equal to a whole number of printer-light points, a multiple of two, and 8 or more | Met, at exactly 8 |
| 3 | An exposure response more linear than ACEScct, and at least as good as OSDlog(1) | Met |
| 4 | Around 17 to 18 stops of total range | Not met. 15 stops in the log section |
| 5 | Middle gray at 0.435 | Close. 0.413 |
| 6 | A whole number of 10-bit code values per stop | Met, 60 |

Notes on the outcomes:

- **Target 2, exactly 8 points.** One printer-light point is 7.5 code values in 10-bit, so eight points is 60 code values, and 60 code values is one stop by construction. The full 0 to 1023 range holds about 136.4 points.
- **Target 4.** The curve encodes 15.008 stops in the log section: 5.000 below middle gray down to the linear toe threshold, and 10.008 above it up to unity. The original target was more generous, but the trade against targets 1 and 2 was worth it.
- **Target 5.** 0.413 against a target of 0.435, and above DaVinci Wide Gamut's 0.336. Moving to 0.435 would cost headroom at the top, which I use more.
- **Target 6.** 60, which is also why the normalized step is 0.058651026393.

---

## Design targets: OSD Wide Gamut

| Target | Outcome |
| --- | --- |
| A good base for memory colours, such as skintones and foliage | Not formally assessed. Skintones do not lean yellow the way ACES AP1 does |
| A good base for high-chroma light, such as neon | Not assessed technically, but it holds up in real-world grades |
| D65 white point | Met |
| Encompass ARRI Wide Gamut 3 | Met |
| Encompass ARRI Wide Gamut 4 | Met |
| Encompass Sony S-Gamut3.Cine | Met |
| Encompass ACES AP1, Rec.2020, Rec.709 and P3 | Met |

The containment claims are checked geometrically against the published primaries, not by eye.

---

## Comparison with DaVinci Wide Gamut Intermediate

### Headline figures

| | OSDwcs | DWGI |
| --- | --- | --- |
| Middle gray (scene linear 0.18) | 0.413, code 422 | 0.336043, code 344 |
| Scene linear value at code 1.0 | 185.39 | 100.00 |
| Log section, stops above middle gray | **+10.008** | **+9.118** |
| Log section, stops below middle gray | −5.000 | −6.100 |
| Log section total | 15.008 stops | 15.218 stops |
| Code values per stop | **60, constant in the log segment** | 32 to 75, varies |
| Printer-light points per stop | **8.00, constant** | 4.28 to 10.00 |
| Linear toe occupies | codes 36 to 122 | codes 0 to 28 |
| Zero light sits at | code 36 | code 0 |

### Where the range sits, rather than how much there is

Neither figure is a total dynamic range, and I do not think one can exist. Both curves end in a linear toe that reaches zero light, and as the signal approaches zero the ratio to middle gray goes to infinity. A linear segment has no finite stop count. The only comparable quantity is the log section, and on that measure the two spaces are close: **15.008 stops against 15.218**.

The difference that matters to me is distribution. DWGI spends more of its log range in the shadows (−6.10 stops against −5.00) and less above middle gray (+9.12 against +10.01). The tools I use, printer lights and offset, work above middle gray, so I took the headroom and gave up the shadow depth. That is a deliberate trade, not an oversight.

### The exposure response

This is the larger difference. DWGI's slope depends on where you are, because the curve adds a constant to the linear light before taking the logarithm. The consequence is that a fixed offset, or a printer-light point, means a different amount of exposure at every level.

| Exposure | DWGI code values per stop | DWGI printer-light points per stop |
| ---: | ---: | ---: |
| +9.12 stops | 74.97 | 10.00 |
| +5.8 stops | 74.92 | 9.99 |
| +2.47 stops | 74.42 | 9.92 |
| +1 stop | 73.45 | 9.79 |
| middle gray | 71.98 | 9.60 |
| −1 stop | 69.21 | 9.23 |
| −2 stops | 64.27 | 8.57 |
| −3 stops | 56.23 | 7.50 |
| −4 stops | 44.99 | 6.00 |
| −5 stops | 32.13 | 4.28 |

OSDwcs is 60 code values and 8 printer-light points per stop at every level of its log segment, by construction. Below the break the linear toe takes over and the step halves with each further stop: 30 code values at −6, 15 at −7, 7.5 at −8. That is what target 1 and target 2 buy together, and it is the reason printer lights behave like a calibrated density scale rather than an approximation.

Over the log section DWGI's slope varies by a factor of about 2.3, from 75 code values per stop at the top to 32 at 5 stops down.

### DaVinci Intermediate parameters used

| Parameter | Value |
| --- | --- |
| DI_A | 0.0075 |
| DI_B | 7.0 |
| DI_C | 0.07329248 |
| DI_M | 10.44426855 |
| DI_LIN_CUT | 0.00262409 |
| DI_LOG_CUT | 0.02740668 |

Source: Blackmagic Design, *DaVinci Resolve 17 Wide Gamut Intermediate*, 31 July 2021 (v1.1). Their own published figures agree with the ones above: middle gray at 0.336043, and 9.12 stops above it at the top of the encoding.

---

## Open items

- **Stops available in the linear toe.** I had this as a to-do. It does not have an answer in stops: the toe is linear down to zero light, so it has no finite stop count. What it does have is a fixed cost in code values. For OSDwcs the toe runs from code 36 to code 122, and codes 0 to 36 are reserved for negative scene linear. For DWGI the toe runs from code 0 to code 28.
- **OSDwcs as an intermediate format.** Handing OSDwcs-encoded images to another person, the way ACES2065-1 or a camera log is used. Written into a bounded container such as ProRes, everything past unity clips, and the ARRI ALEXA 35 at a high exposure index can push scene highlights past that point. A linear EXR handoff, with the log converted back to linear, is a different question and may behave differently. Untested.
- **OCIO.** The transfer function maps onto OCIO's log transforms without needing a custom transform, but no config has been written.
- **Formal evaluation of memory colours and high-chroma behaviour.** Both are currently judged from real grades rather than measured.
