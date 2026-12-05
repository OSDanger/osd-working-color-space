# Offset and Printer Light

How DaVinci Resolve's printer-light step is sized, and how OSD Log8P413 is built around it.

Date: 2026-10-24

The 7.5 code-value step was first measured on 7 December 2024.

---

## The step size

One printer-light point (offset value of 1.00) in DaVinci Resolve moves the 10-bit signal by **7.5 code values**, out of a full-range maximum of 1023.

$$1023 / 7.5 = 136.4$$

The full range therefore holds about 136.4 printer-light points, and one point is

$$1 / 136.4 = 0.007331378299\ldots$$

of the normalised $[0,1]$ range.

This figure is a measurement taken in DaVinci Resolve, not a published specification. It is reproduced by moving the offset wheel by a number of points and then reading the change in code values.



---

## Relation to the film convention

The classical film statement is that one printer light is **1/12 of a stop**. That is 12 points to the stop, which implies the encoding it was measured against spent about

$$12 \times 7.5 = 90$$

code values per stop in 10-bit.

The 90 is the Cineon convention rather than an estimate. Kodak's Cineon encoding puts reference black at code 95 and reference white at code 685, at 0.002 density per code value, against a negative gamma of 0.6. One scene stop moves the negative by $0.30103 \times 0.6 = 0.18062$ of density, and at 0.002 density per code value that is $0.18062 / 0.002 \approx 90$ code values.

OSD Log8P413 instead sets the photographic stop to **8** printer-light points. With the step fixed at 7.5 code values, one stop is therefore

$$8 \times 7.5 = 60$$

code values, against 90 for the twelve-point reference.

Per code value, OSD Log8P413 consequently resolves exposure more coarsely: one code value is 1/60 of a stop against 1/90. That is the price of the dynamic range. Spending 60 code values per stop is what fits more stops into the same 1023 — the logarithmic segment covers 15.01 stops, 10.01 above middle gray and 5.00 below.

---

## What this gives

| Exposure change | Printer lights | ΔCV (10-bit) | Δ normalised |
| --- | --- | --- | --- |
| 1/8 stop | 1 | 7.5 | 0.00733138 |
| 1 stop | 8 | 60 | 0.05865103 |

**Confirmation.** Middle gray sits at 0.413, which is scene linear 0.18. Eight points is $8 \times 7.5 / 1023 = 0.05865103$ of the normalised range, so one stop below middle gray lands at $0.413 - 0.05865103 = 0.35435$, code 362 in 10-bit. If a measurement in Resolve does not land there, the step size above is wrong.

The step behaves as a fixed increment of the encoded signal rather than of exposure. That is what makes both statements true at once: the same step is 1/12 of a stop against a 90-code-per-stop encoding, and 1/8 of a stop against a 60-code-per-stop encoding. The eight-point check above tests this reading.

---

## Notes on the logarithmic scales

With a linear signal $x$, multiplying by 2 is one stop.

In base 10,

$$\log_{10}(x) + 0.30103 = \text{one stop}$$

In base 2,

$$\log_2(x) + 1 = \text{one stop}$$

---

## Reference

- Printer lights in DaVinci Resolve — Blackmagic Design forum thread: <https://forum.blackmagicdesign.com/viewtopic.php?f=21&t=33337>
- Cineon encoding conventions (Kodak): reference black 95, reference white 685, 0.002 density per code value, negative gamma 0.6 — <https://en.wikipedia.org/wiki/Cineon>
- Transfer functions, constants, and the printer-light step recomputed from them: [`derivations/log8p413_reference-calc_v1_261024-1752.py`](../derivations/log8p413_reference-calc_v1_261024-1752.py)
