#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OSD Log8P413 - reference calculations, and cross-encoding comparison.

WHAT THIS FILE IS
    One self-contained source for every number published about OSD Log8P413,
    and for the comparison figures used against other log encodings.  It is
    not a library: run it and it prints its tables.

WHY IT EXISTS
    Every constant is transcribed from a published specification.  Before any
    table is printed, those constants are ASSERTED against values the vendor
    published (or against integers already printed in the OSD whitepaper).
    A wrong constant, or a wrong method, fails loudly instead of producing a
    plausible-looking table.

SOURCES
    [OSD] OSD Working Color Space - White Paper, "Constants" + Appendix A.
          ../docs/OSD Working Color Space - White Paper.md
    [DI]  Blackmagic Design, "DaVinci Resolve 17 - Wide Gamut Intermediate",
          v1.1 (2021-07-31), "DaVinci Intermediate (OETF)" + "Mapping Values".
    [C4]  ARRI, "ARRI LogC4 - Specification", 2022-05: eq. 2/2a/2b/2c, 3, 4;
          Appendix A (reference CTL); Appendices B, C, D (conversion tables).
    [C3]  ARRI, "ALEXA Log C Curve", 2017-03: LogC V3 EI 800 exposure-value
          parameters; black / clipping level table.
    [CT]  ACES, "ACEScct - A Quasi-Logarithmic Encoding of ACES Data",
          Academy S-2016-001, eq. 1 and eq. 3.
    [CN]  Eastman Kodak, "Cineon - A Digital Film System" (1995), and the same
          function as implemented in Nuke (Cineon / REDlogFilm) and in
          colour-science (colour.models.log_encoding_Cineon).

HOW TO CHECK THIS SCRIPT
    1. Every constant carries its source tag.
    2. Every ANCHORS entry is a vendor-published value, or an integer printed
       in the OSD whitepaper appendix.  Compare them by eye against the source.
    3. Nothing is quoted from memory: delete a constant and the asserts fail.

Requires Python 3.8+.  No third-party packages.

    python3 osd_log8p413_transfer_calc_v1_261024-1752.py
"""

from math import log, log2, log10

LN2 = log(2)
LG2 = log10(2)
MID = 0.18          # relative scene linear middle grey, all encodings
B10 = 1023          # 10-bit full-range maximum
B12 = 4095          # 12-bit full-range maximum


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# [OSD] whitepaper, section "Constants"
OSD_A = 0.058651026393            # normalised delta per stop, = 60 / 1023
OSD_B = 0.413                     # encoded middle grey
OSD_C = 15.042763541364           # toe gradient
OSD_D = 0.005625                  # LinToeThreshold, = -5.000 stops
OSD_E = 0.119744868035            # LogToeThreshold

# [DI] Blackmagic Design parameter table
DI_A = 0.0075
DI_B = 7.0
DI_C = 0.07329248
DI_M = 10.44426855
DI_LIN_CUT = 0.00262409
DI_LOG_CUT = 0.02740668

# [C4] ARRI LogC4, eq. 2a / 2b / 2c (identical to Appendix A CTL lines 3-7)
C4_A = (2.0 ** 18 - 16.0) / 117.45
C4_B = (1023.0 - 95.0) / 1023.0
C4_C = 95.0 / 1023.0
C4_S = (7 * LN2 * 2.0 ** (7 - 14 * C4_C / C4_B)) / (C4_A * C4_B)
C4_T = (2.0 ** (14.0 * (-C4_C / C4_B) + 6.0) - 64.0) / C4_A

# [C3] ARRI LogC V3, EI 800, parameters for linear scene exposure factor
C3_CUT = 0.010591
C3_A, C3_B, C3_C, C3_D = 5.555556, 0.052272, 0.247190, 0.385537
C3_E, C3_F = 5.367655, 0.092809

# [CT] ACEScct, Academy S-2016-001 eq. 1
CT_A = 10.5402377416545
CT_B = 0.0729055341958355
CT_XBREAK = 0.0078125             # linear break point  (2 ** -7)

# [CN] Cineon.  Code values are defined by the 1995 Kodak document:
#      reference black 95, reference white 685, 0.002 density per code,
#      and "each stop in exposure offsets the digital negative by 90 code
#      values".  Expressed as a base-10 log of the linear magnitude.
CN_BLACK, CN_WHITE = 95.0, 685.0
CN_DENSITY_PER_CODE = 0.002
CN_REF_LINEAR = 0.18              # 18% grey maps to code 470 in the Kodak
CN_REF_CODE = 470.0               # convention (95 + log10(0.18/0.002))


# ---------------------------------------------------------------------------
# Encoding functions
# ---------------------------------------------------------------------------

def osd(L):
    """[OSD] whitepaper "Encoding Function"."""
    if L >= OSD_D:
        return log2(L / MID) * OSD_A + OSD_B
    return OSD_C * (L - OSD_D) + OSD_E


def osd_inv(V):
    """[OSD] whitepaper "Decoding Function"."""
    if V >= OSD_E:
        return 2.0 ** ((V - OSD_B) / OSD_A) * MID
    return (V - OSD_E) / OSD_C + OSD_D


def di(L):
    """[DI] forward OETF."""
    if L > DI_LIN_CUT:
        return (log2(L + DI_A) + DI_B) * DI_C
    return L * DI_M


def lc4(L):
    """[C4] eq. 2 / Appendix A CTL."""
    if L < C4_T:
        return (L - C4_T) / C4_S
    return (log2(C4_A * L + 64.0) - 6.0) / 14.0 * C4_B + C4_C


def lc4_inv(V):
    """[C4] eq. 3 / Appendix A CTL  (note the -64.0, it is load bearing)."""
    if V < 0.0:
        return V * C4_S + C4_T
    return (2.0 ** (14.0 * (V - C4_C) / C4_B + 6.0) - 64.0) / C4_A


def lc3(L):
    """[C3] (x > cut) ? c*log10(a*x + b) + d : e*x + f."""
    if L > C3_CUT:
        return C3_C * log10(C3_A * L + C3_B) + C3_D
    return C3_E * L + C3_F


def cct(L):
    """[CT] eq. 1."""
    if L <= CT_XBREAK:
        return CT_A * L + CT_B
    return (log2(L) + 9.72) / 17.52


def cineon(L, ref_code=CN_REF_CODE):
    """[CN] base-10 log centred on the chosen 18%-grey code."""
    if L <= 0:
        return float("-inf")
    return (ref_code + log10(L / MID) / CN_DENSITY_PER_CODE) / 1023.0


# ---------------------------------------------------------------------------
# Encoding-agnostic helpers
# ---------------------------------------------------------------------------

def stops(L):
    """Exposure of a scene-linear value, in stops relative to 18% grey."""
    return log2(L / MID)


def L_at(stop):
    return MID * 2.0 ** stop


def cv10(V):
    return int(round(V * B10))


def cv12(V):
    return int(round(V * B12))


# ---------------------------------------------------------------------------
# Published anchors.  (label, computed, published, tolerance, source)
# ---------------------------------------------------------------------------

def build_anchors():
    A = []

    # ---- OSD whitepaper Appendix A, reproduced integer for integer ----
    wp = [
        # stops, L,            V,            10-bit, 12-bit
        ("Black", 0.0,          0.03512932,   36,   144),
        (-8,      0.000703125,  0.04570627,   47,   187),
        (-7,      0.00140625,   0.05628321,   58,   230),
        (-6,      0.0028125,    0.07743710,   79,   317),
        (-5,      0.005625,     0.11974487,  122,   490),
        (-4,      0.01125,      0.17839589,  182,   731),
        (-3,      0.0225,       0.23704692,  242,   971),
        (-2,      0.045,        0.29569795,  302,  1211),
        (-1,      0.09,         0.35434897,  362,  1451),
        (0,       0.18,         0.41300000,  422,  1691),
        (1,       0.36,         0.47165103,  482,  1931),
        (2,       0.72,         0.53030205,  542,  2172),
        (3,       1.44,         0.58895308,  602,  2412),
        (4,       2.88,         0.64760411,  662,  2652),
        (5,       5.76,         0.70625513,  722,  2892),
        (6,       11.52,        0.76490616,  782,  3132),
        (7,       23.04,        0.82355718,  842,  3372),
        (8,       46.08,        0.88220821,  902,  3613),
        (9,       92.16,        0.94085924,  962,  3853),
        (10,      184.32,       0.99951026, 1022,  4093),
    ]
    for name, L, V, a, b in wp:
        A.append((f"[OSD] Appendix A row {name!s:>5}  V", osd(L), V, 1e-8, "OSD"))
        A.append((f"[OSD] Appendix A row {name!s:>5}  10-bit", cv10(osd(L)), a, 0, "OSD"))
        A.append((f"[OSD] Appendix A row {name!s:>5}  12-bit", cv12(osd(L)), b, 0, "OSD"))

    # ---- OSD whitepaper prose ----
    A.append(("[OSD] encoded middle grey = B", osd(MID), OSD_B, 1e-12, "OSD"))
    A.append(("[OSD] delta per stop = 60/1023", OSD_A, 60.0 / B10, 1e-12, "OSD"))
    A.append(("[OSD] delta per printer light", 7.5 / B10, 0.007331378299, 1e-12, "OSD"))
    A.append(("[OSD] log below mid-grey, stops", stops(OSD_D), -5.000, 1e-9, "OSD"))
    A.append(("[OSD] above mid-grey, stops", stops(osd_inv(1.0)), 10.00835, 5e-5, "OSD"))
    A.append(("[OSD] toe is slope-matched at D", OSD_A, OSD_C * OSD_D * LN2, 1e-12, "OSD"))

    # ---- [DI] Blackmagic "Mapping Values" ----
    di_map = [(0.0, 0.000000), (MID, 0.336043), (1.0, 0.513837),
              (10.0, 0.756599), (40.0, 0.903125), (100.0, 1.000000),
              (-0.01, -0.104443)]
    for L, V in di_map:
        A.append((f"[DI] mapping L={L:<7}", di(L), V, 1e-6, "DI"))
    A.append(("[DI] above mid-grey, stops", stops(100.0), 9.1178, 5e-5, "DI"))

    # ---- [C4] ARRI published tables ----
    A.append(("[C4] (0.18) sec 4 / App B", lc4(MID), 0.2784, 5e-5, "C4"))
    A.append(("[C4] App D 0 stops -> 10-bit", cv10(lc4(MID)), 285, 0, "C4"))
    A.append(("[C4] App D +1 stop -> 10-bit", cv10(lc4(0.36)), 344, 0, "C4"))
    A.append(("[C4] App D -3 stops -> 10-bit", cv10(lc4(0.0225)), 150, 0, "C4"))
    A.append(("[C4] App D -6 stops -> 10-bit", cv10(lc4(L_at(-6))), 104, 0, "C4"))
    A.append(("[C4] App B hardware max = 469.80", lc4_inv(1.0), 469.80, 5e-3, "C4"))
    A.append(("[C4] App C 18% IRE -> 10-bit", cv10(lc4(L_at(-2.03))), 184, 0, "C4"))
    A.append(("[C4] App D 100% IRE, stops", stops(lc4_inv(1.0)), 11.35, 5e-3, "C4"))
    A.append(("[C4] threshold t, eq 2c", C4_T, -0.0181, 5e-5, "C4"))
    A.append(("[C4] decode(0) = t, App B", (2.0 ** (14.0 * (0.0 - C4_C) / C4_B + 6.0) - 64.0) / C4_A, -0.0181, 5e-5, "C4"))
    A.append(("[C4] App D top, 10-bit", cv10(lc4(lc4_inv(1.0))), 1023, 0, "C4"))

    # ---- [C3] ARRI published ----
    A.append(("[C3] (0.18) = 400/1023", lc3(MID), 400.0 / 1023.0, 2e-6, "C3"))
    A.append(("[C3] junction e*cut+f", C3_E * C3_CUT + C3_F, 0.149658, 1e-6, "C3"))
    A.append(("[C3] black (L=0) value", lc3(0.0), 0.0928, 5e-5, "C3"))

    # ---- [CT] ACES published ----
    A.append(("[CT] Y_break = f(0.0078125)", cct(CT_XBREAK), 0.155251141552511, 1e-15, "CT"))
    A.append(("[CT] (0.18)", cct(MID), 0.4135884, 5e-7, "CT"))

    return A


def run_anchors():
    print("=" * 78)
    print("1.  ANCHOR VALIDATION  -  computed vs published")
    print("=" * 78)
    bad = 0
    for label, got, want, tol, src in build_anchors():
        ok = abs(got - want) <= tol
        if not ok:
            bad += 1
        mark = "ok  " if ok else "FAIL"
        print(f"  {mark} [{src}] {label:<34} computed {got:>14.9f}   published {want:>14.9f}")
    print()
    print(f"  {len(build_anchors())} anchors, {bad} failure(s)")
    if bad:
        raise SystemExit("ANCHOR FAILURE - do not trust any table below")
    return True


# ---------------------------------------------------------------------------
# 2. Whitepaper appendix, extended deeper
# ---------------------------------------------------------------------------

def appendix(extra_stops=(-8, -7, -6)):
    print()
    print("=" * 78)
    print("2.  OSD Log8P413 REFERENCE TABLE")
    print("    (rows marked * are the proposal to extend Appendix A below -5)")
    print("=" * 78)
    print(f"  {'Stops':>6}  {'Scene Linear':>14}  {'OSD Log8P413':>13}  "
          f"{'10-bit Full':>11}  {'12-bit Full':>11}")
    rows = [("Black", 0.0)] + [(f"{s}", L_at(s)) for s in extra_stops]
    rows += [(f"{s}", L_at(s)) for s in (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5,
                                          6, 7, 8, 9, 10, 11)]
    for name, L in rows:
        V = osd(L)
        star = "*" if name in {str(s) for s in extra_stops} else " "
        print(f" {star}{name:>6}  {L:>14.9f}  {V:>13.8f}  "
              f"{cv10(V):>11d}  {cv12(V):>11d}")
    print("    note: 12-bit column is round(V * 4095), as in the existing table")


# ---------------------------------------------------------------------------
# 3. Where the logarithmic segment ends
# ---------------------------------------------------------------------------

CURVES = [
    # name, log->linear break in scene linear (None = pure log), source
    ("OSD Log8P413", OSD_D,       "OSD"),
    ("ACEScct",     CT_XBREAK,    "CT"),
    ("Log C3 EI800", C3_CUT,      "C3"),
    ("DaVinci Intermediate", DI_LIN_CUT, "DI"),
    ("ARRI LogC4",  None,         "C4"),
    ("Cineon (Nuke/REDlogFilm)", None, "CN"),
]

ENC_AT_BREAK = {
    "OSD Log8P413": (OSD_E, "LogToeThreshold E"),
    "ACEScct": (CT_XBREAK * CT_A + CT_B, "Y_break"),
    "Log C3 EI800": (C3_E * C3_CUT + C3_F, "e*cut+f"),
    "DaVinci Intermediate": (DI_LOG_CUT, "DI_LOG_CUT"),
}


def segments():
    print()
    print("=" * 78)
    print("3.  WHERE THE PURE-LOG SEGMENT ENDS   (definition: the exposure at")
    print("    which the encoding leaves the log branch for its linear segment;")
    print("    'pure log' = no segment transition above zero light)")
    print("=" * 78)
    for name, brk, src in CURVES:
        if brk is None:
            print(f"  [{src}] {name:<24} pure log  (no segment transition)")
            continue
        v = ENC_AT_BREAK[name][0]
        print(f"  [{src}] {name:<24} break at L = {brk:<12.9f}  "
              f"= {stops(brk):+7.3f} stops below mid-grey  "
              f"(encoded {v:.8f} = code {cv10(v)})")


# ---------------------------------------------------------------------------
# 4. Code values per stop
# ---------------------------------------------------------------------------

SLOPE = {
    "OSD Log8P413": lambda L: (OSD_A if L >= OSD_D else OSD_C * L * LN2) * B10,
    "ACEScct":     lambda L: (1 / 17.52 if L > CT_XBREAK else CT_A * L * LN2) * B10,
    "DaVinci Intermediate": lambda L: (DI_C * L / (L + DI_A) if L > DI_LIN_CUT
                                       else DI_M * L * LN2) * B10,
    "Log C3 EI800": lambda L: (C3_C * LG2 * C3_A * L / (C3_A * L + C3_B)
                               if L > C3_CUT else C3_E * L * LN2) * B10,
    "LogC4":       lambda L: (C4_B / 14 * (C4_A * L / (C4_A * L + 64.0))
                              if L >= C4_T else (1 / C4_S) * L * LN2) * B10,
    # Nuke's Cineon.  The 1995 Kodak document instead defines 0.002 density per
    # code, which works out to 150.51 code values per stop -- a different
    # convention.  The two disagree, so both are named rather than blended.
    "Cineon (Nuke)": lambda L: 300.0 * LG2,
}


def slopes():
    print()
    print("=" * 78)
    print("4.  CODE VALUES (10-bit) PER STOP OF EXPOSURE")
    print("=" * 78)
    names = list(SLOPE)
    print("  stops  " + "".join(f"{n:>15}" for n in names))
    for s in (11, 10, 5, 2, 1, 0, -1, -2, -3, -4, -5, -6, -7, -8, -9, -10):
        row = "".join(f"{SLOPE[n](L_at(s)):>15.2f}" for n in names)
        print(f"  {s:>5}  {row}")
    print()
    print("  printer-light points per stop (divide by 7.5):")
    for s in (0, -5, -6, -7):
        print(f"    {s:>3} stops: " + "".join(
            f"{n} {SLOPE[n](L_at(s)) / 7.5:5.2f}   " for n in names))


def depth_at(threshold, curve):
    """Deepest exposure at which `curve` still resolves `threshold` code
    values per stop.  Bisection: the slope is monotonic in L for all curves
    that have a linear toe, and for the pure-log ones as well."""
    lo, hi = -20.0, 0.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if SLOPE[curve](L_at(mid)) >= threshold:
            hi = mid
        else:
            lo = mid
    return hi


def depths():
    print()
    print("=" * 78)
    print("5.  DEPTH  -  deepest exposure still resolving N code values per stop")
    print("=" * 78)
    print("  CV/stop" + "".join(f"{n:>22}" for n in SLOPE))
    for t in (20, 15, 10, 5, 2, 1):
        row = "".join(f"{depth_at(t, n):>22.2f}" for n in SLOPE)
        print(f"  {t:>7}{row}")


def continuity():
    print()
    print("=" * 78)
    print("6.  SLOPE CONTINUITY AT THE LOG -> LINEAR HANDOFF  (C1 check)")
    print("=" * 78)
    for name, brk in (("OSD Log8P413", OSD_D), ("ACEScct", CT_XBREAK),
                      ("Log C3 EI800", C3_CUT),
                      ("DaVinci Intermediate", DI_LIN_CUT)):
        a = SLOPE[name](brk * (1 + 1e-9))   # log branch
        b = SLOPE[name](brk * (1 - 1e-9))   # linear branch
        rel = abs(a - b) / max(a, b)
        flag = "matched" if rel < 1e-5 else f"JUMP ({rel:.2e})"
        print(f"  {name:<24} log {a:9.4f} CV/st   linear {b:9.4f} CV/st   {flag}")


# ---------------------------------------------------------------------------
# 5. Decoding checks and published-value cross-checks
# ---------------------------------------------------------------------------

def misc():
    print()
    print("=" * 78)
    print("7.  DECODE / ROUND-TRIP  AND  PUBLISHED CROSS-CHECKS")
    print("=" * 78)
    worst = 0.0
    for s in range(-10, 12):
        L = L_at(s)
        r = abs(osd_inv(osd(L)) - L)
        worst = max(worst, r)
    print(f"  OSD round trip, -10..+11 stops: max |L_decoded - L| = {worst:.3e}")
    print(f"  scene linear at encoded unity (OSD) : {osd_inv(1.0):.4f} "
          f"(= {10.008:.3f} stops above mid-grey)")
    print(f"  scene linear at encoded unity (DI)  : "
          f"{2.0 ** (1.0 / DI_C - DI_B) - DI_A:.4f}")
    print(f"  Cineon, 18% at code 470 : {cineon(MID) * B10:.2f}  "
          f"-> -{470 / (300 * LG2):.2f} stops below")
    print(f"  Cineon, 18% at code 445 : "
          f"{cineon(MID, 445.0) * B10:.2f}  -> "
          f"-{445 / (300 * LG2):.2f} stops below")
    print(f"  Cineon, Nuke 18% value  : {cineon(MID, 468.0):.7f} "
          f"(colour-science doctest 0.4573196 -> code "
          f"{0.4573196 * B10:.2f})")
    print(f"  Cineon code values per stop: {300 * LG2:.2f} = "
          f"{300 * LG2 / 7.5:.2f} printer-light points")
    print(f"  Log C3 EI800 above mid-grey, to clip 0.9539: "
          f"{-(stops((10.0 ** ((0.9539 - C3_D) / C3_C) - C3_B) / C3_A)):.3f} stops")
    print(f"  LogC4 hardware max, decoded : {lc4_inv(1.0):.3f} "
          f"(ARRI App B prints 469.80)")
    print(f"  LogC4 top of 10-bit table   : {stops(lc4_inv(1.0)):+.3f} "
          f"stops above mid-grey  (ARRI prints 11.35)")


if __name__ == "__main__":
    run_anchors()
    appendix()
    segments()
    slopes()
    depths()
    continuity()
    misc()
    print()
    print("=" * 78)
    print("end")
    print("=" * 78)
