#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
    OSD Log8P413 - reference tables

    by Olivier Seguin-Dang
    Log8P413 as of November 2024

    v01 - 2026-10-24


    Prints the OSD Log8P413 reference table and the comparison figures used
    against the other log encodings.

    Every constant is transcribed from a published specification, and the tag
    in front of it names the source:

        [osd-log8p413]  OSD Working Color Space - White Paper
        [acescct]       ACES, ACEScct, Academy S-2016-001
        [arri-logc3]    ARRI, ALEXA Log C Curve
        [arri-logc4]    ARRI, ARRI LogC4 Specification
        [bmd-di]        Blackmagic Design, DaVinci Resolve 17 Wide Gamut Intermediate.  bmd-di is DaVinci Intermediate; the short form is used here for consistency only.
        [cineon]        Eastman Kodak, Cineon, 1995
        [ploglin]       Joshua Pines, printing density transform, in the form used by the legacy OSDlog.

    Requires Python 3.8+.  No third-party packages.

        python3 log8p413_reference-calc_v1_261024-1752.py
"""

from math import log, log2, log10


# Generic ####################################################################
# ############################################################################

mid_gray = 0.18        # relative scene linear middle grey, 0 stop, all curves
full_range_10 = 1023   # 10-bit full-range maximum
full_range_12 = 4095   # 12-bit full-range maximum

ln2 = log(2)
log10_2 = log10(2)

printer_light_step = 7.5   # code values in 10-bit, measured in DaVinci Resolve


# osd-log8p413 ###############################################################
# ############################################################################

# [osd-log8p413] whitepaper, "Constants"
osd_log8p413_a = 0.058651026393   # delta per stop, = 60 / 1023
osd_log8p413_b = 0.413            # encoded middle grey
osd_log8p413_c = 15.042763541364  # toe gradient
osd_log8p413_d = 0.005625         # LinToeThreshold, -5 stops under middle grey
osd_log8p413_e = 0.119744868035   # LogToeThreshold


# Linear to osd-log8p413
def osd_log8p413(scene_linear):
    if scene_linear >= osd_log8p413_d:
        return log2(scene_linear / mid_gray) * osd_log8p413_a + osd_log8p413_b
    return osd_log8p413_c * (scene_linear - osd_log8p413_d) + osd_log8p413_e


# osd-log8p413 to linear
def osd_log8p413_inv(encoded):
    if encoded >= osd_log8p413_e:
        return 2.0 ** ((encoded - osd_log8p413_b) / osd_log8p413_a) * mid_gray
    return (encoded - osd_log8p413_e) / osd_log8p413_c + osd_log8p413_d


# acescct ####################################################################
# ############################################################################

# [acescct] Academy S-2016-001, eq. 1
acescct_a = 10.5402377416545
acescct_b = 0.0729055341958355
acescct_linear_break = 0.0078125   # 2 ** -7


# Linear to acescct
def acescct(scene_linear):
    if scene_linear <= acescct_linear_break:
        return acescct_a * scene_linear + acescct_b
    return (log2(scene_linear) + 9.72) / 17.52


# arri-logc3 #################################################################
# ############################################################################

# [arri-logc3] ALEXA Log C Curve, exposure value parameters, EI 800
arri_logc3_linear_cut = 0.010591
arri_logc3_a, arri_logc3_b = 5.555556, 0.052272
arri_logc3_c, arri_logc3_d = 0.247190, 0.385537
arri_logc3_e, arri_logc3_f = 5.367655, 0.092809


# Linear to arri-logc3
def arri_logc3(scene_linear):
    if scene_linear > arri_logc3_linear_cut:
        return arri_logc3_c * log10(arri_logc3_a * scene_linear + arri_logc3_b) + arri_logc3_d
    return arri_logc3_e * scene_linear + arri_logc3_f


# arri-logc4 #################################################################
# ############################################################################

# [arri-logc4] eq. 2a / 2b / 2c, as used by the Appendix A reference CTL
arri_logc4_a = (2.0 ** 18 - 16.0) / 117.45
arri_logc4_b = (1023.0 - 95.0) / 1023.0
arri_logc4_c = 95.0 / 1023.0
arri_logc4_s = (7 * ln2 * 2.0 ** (7 - 14 * arri_logc4_c / arri_logc4_b)) / (arri_logc4_a * arri_logc4_b)
arri_logc4_t = (2.0 ** (14.0 * (-arri_logc4_c / arri_logc4_b) + 6.0) - 64.0) / arri_logc4_a


# Linear to arri-logc4
def arri_logc4(scene_linear):
    if scene_linear < arri_logc4_t:
        return (scene_linear - arri_logc4_t) / arri_logc4_s
    return (log2(arri_logc4_a * scene_linear + 64.0) - 6.0) / 14.0 * arri_logc4_b + arri_logc4_c


# arri-logc4 to linear
def arri_logc4_inv(encoded):
    # note : the -64.0 is load bearing
    if encoded < 0.0:
        return encoded * arri_logc4_s + arri_logc4_t
    return (2.0 ** (14.0 * (encoded - arri_logc4_c) / arri_logc4_b + 6.0) - 64.0) / arri_logc4_a


# bmd-di #####################################################################
# ############################################################################

# [bmd-di] parameter table
bmd_di_a = 0.0075
bmd_di_b = 7.0
bmd_di_c = 0.07329248
bmd_di_m = 10.44426855
bmd_di_linear_cut = 0.00262409
bmd_di_log_cut = 0.02740668


# Linear to bmd-di
def bmd_di(scene_linear):
    if scene_linear > bmd_di_linear_cut:
        return (log2(scene_linear + bmd_di_a) + bmd_di_b) * bmd_di_c
    return scene_linear * bmd_di_m


# bmd-di to linear
def bmd_di_inv(encoded):
    if encoded > bmd_di_log_cut:
        return 2.0 ** (encoded / bmd_di_c - bmd_di_b) - bmd_di_a
    return encoded / bmd_di_m


# cineon #####################################################################
# ############################################################################

# [cineon] Kodak 1995.  Reference black 95, reference white 685, 0.002 density
# per code, 18% grey at code 470.  One stop of exposure puts 0.18 of printing
# density on the negative, which is 0.18 / 0.002 = 90 code values.
cineon_density_per_code = 0.002
cineon_density_per_stop = 0.18
cineon_black, cineon_white = 95.0, 685.0
cineon_18_code = 470.0
cineon_code_values_per_stop = cineon_density_per_stop / cineon_density_per_code


# Linear to cineon
def cineon(scene_linear):
    if scene_linear <= 0:
        return float("-inf")
    return (cineon_18_code
            + cineon_code_values_per_stop * log2(scene_linear / mid_gray)) / full_range_10


# ploglin ####################################################################
# ############################################################################

# [ploglin] Joshua Pines, printing density transform.  Reads the code as a
# base-10 log of exposure, 300 code values per decade, 18% grey at code 445.
# Same order of magnitude as cineon above, different encoding: the two must
# not be merged.
ploglin_18_code = 445.0
ploglin_code_values_per_decade = 300.0
ploglin_code_values_per_stop = ploglin_code_values_per_decade * log10_2


# Linear to ploglin
def ploglin(scene_linear):
    if scene_linear <= 0:
        return float("-inf")
    return (ploglin_18_code
            + log10(scene_linear / mid_gray) * ploglin_code_values_per_decade) / full_range_10


# Encoding-agnostic helpers ##################################################
# ############################################################################

# Exposure in stops relative to 18% grey, and its inverse
def stops(scene_linear):
    return log2(scene_linear / mid_gray)


def scene_linear_at(stop):
    return mid_gray * 2.0 ** stop


def code_value_10(encoded):
    return int(round(encoded * full_range_10))


def code_value_12(encoded):
    return int(round(encoded * full_range_12))


# 1. Constants vs the published value ########################################
# ############################################################################

def build_anchors():
    anchors = []

    # osd-log8p413, whitepaper Appendix A, reproduced integer for integer
    appendix_a = [
        # stops, scene_linear,  encoded,     10-bit,  12-bit
        ("Black",  0.0,          0.03512932,      36,     144),
        (     -8,  0.000703125,  0.04570627,      47,     187),
        (     -7,  0.00140625,   0.05628321,      58,     230),
        (     -6,  0.0028125,    0.07743710,      79,     317),
        (     -5,  0.005625,     0.11974487,     122,     490),
        (     -4,  0.01125,      0.17839589,     182,     731),
        (     -3,  0.0225,       0.23704692,     242,     971),
        (     -2,  0.045,        0.29569795,     302,    1211),
        (     -1,  0.09,         0.35434897,     362,    1451),
        (      0,  0.18,         0.41300000,     422,    1691),
        (      1,  0.36,         0.47165103,     482,    1931),
        (      2,  0.72,         0.53030205,     542,    2172),
        (      3,  1.44,         0.58895308,     602,    2412),
        (      4,  2.88,         0.64760411,     662,    2652),
        (      5,  5.76,         0.70625513,     722,    2892),
        (      6,  11.52,        0.76490616,     782,    3132),
        (      7,  23.04,        0.82355718,     842,    3372),
        (      8,  46.08,        0.88220821,     902,    3613),
        (      9,  92.16,        0.94085924,     962,    3853),
        (     10,  184.32,       0.99951026,    1022,    4093),
    ]
    for name, scene_linear, encoded, code_10, code_12 in appendix_a:
        row = f"Appendix A row {str(name):>5}"
        anchors.append((f"{row}  encoded", osd_log8p413(scene_linear), encoded, 1e-8, "osd-log8p413"))
        anchors.append((f"{row}  10-bit", code_value_10(osd_log8p413(scene_linear)), code_10, 0, "osd-log8p413"))
        anchors.append((f"{row}  12-bit", code_value_12(osd_log8p413(scene_linear)), code_12, 0, "osd-log8p413"))

    # osd-log8p413, whitepaper prose
    anchors.append(("encoded middle grey = B", osd_log8p413(mid_gray), osd_log8p413_b, 1e-12, "osd-log8p413"))
    anchors.append(("delta per stop = 60 / 1023", osd_log8p413_a, 60.0 / full_range_10, 1e-12, "osd-log8p413"))
    anchors.append(("delta per printer light", printer_light_step / full_range_10, 0.007331378299, 1e-12, "osd-log8p413"))
    anchors.append(("log section below middle grey, stops", stops(osd_log8p413_d), -5.000, 1e-9, "osd-log8p413"))
    anchors.append(("log section above middle grey, stops", stops(osd_log8p413_inv(1.0)), 10.00835, 5e-5, "osd-log8p413"))
    anchors.append(("toe is slope matched at D", osd_log8p413_a, osd_log8p413_c * osd_log8p413_d * ln2, 1e-12, "osd-log8p413"))

    # bmd-di, "Mapping Values"
    bmd_di_map = [(0.0, 0.000000), (mid_gray, 0.336043), (1.0, 0.513837),
                  (10.0, 0.756599), (40.0, 0.903125), (100.0, 1.000000),
                  (-0.01, -0.104443)]
    for scene_linear, encoded in bmd_di_map:
        anchors.append((f"mapping scene linear = {scene_linear:<7}", bmd_di(scene_linear), encoded, 1e-6, "bmd-di"))
    anchors.append(("log section above middle grey, stops", stops(100.0), 9.1178, 5e-5, "bmd-di"))

    # arri-logc4, published tables
    anchors.append(("0.18 on the curve (sec. 4 / App. B)", arri_logc4(mid_gray), 0.2784, 5e-5, "arri-logc4"))
    anchors.append(("App. D, 0 stops -> 10-bit", code_value_10(arri_logc4(mid_gray)), 285, 0, "arri-logc4"))
    anchors.append(("App. D, +1 stop -> 10-bit", code_value_10(arri_logc4(0.36)), 344, 0, "arri-logc4"))
    anchors.append(("App. D, -3 stops -> 10-bit", code_value_10(arri_logc4(0.0225)), 150, 0, "arri-logc4"))
    anchors.append(("App. D, -6 stops -> 10-bit", code_value_10(arri_logc4(scene_linear_at(-6))), 104, 0, "arri-logc4"))
    anchors.append(("App. B, hardware max = 469.80", arri_logc4_inv(1.0), 469.80, 5e-3, "arri-logc4"))
    anchors.append(("App. C, 18% IRE -> 10-bit", code_value_10(arri_logc4(scene_linear_at(-2.03))), 184, 0, "arri-logc4"))
    anchors.append(("App. D, 100% IRE, stops", stops(arri_logc4_inv(1.0)), 11.35, 5e-3, "arri-logc4"))
    anchors.append(("threshold t, eq. 2c", arri_logc4_t, -0.0181, 5e-5, "arri-logc4"))
    anchors.append(("decode(0) = t, App. B", arri_logc4_inv(0.0), -0.0181, 5e-5, "arri-logc4"))
    anchors.append(("App. D, top of 10-bit table", code_value_10(arri_logc4(arri_logc4_inv(1.0))), 1023, 0, "arri-logc4"))

    # arri-logc3, published
    anchors.append(("0.18 on the curve = 400 / 1023", arri_logc3(mid_gray), 400.0 / 1023.0, 2e-6, "arri-logc3"))
    anchors.append(("junction e * cut + f", arri_logc3_e * arri_logc3_linear_cut + arri_logc3_f, 0.149658, 1e-6, "arri-logc3"))
    anchors.append(("black, scene linear = 0", arri_logc3(0.0), 0.0928, 5e-5, "arri-logc3"))

    # acescct, published
    anchors.append(("Y_break = f(0.0078125)", acescct(acescct_linear_break), 0.155251141552511, 1e-15, "acescct"))
    anchors.append(("0.18 on the curve", acescct(mid_gray), 0.4135884, 5e-7, "acescct"))

    return anchors


def run_anchors():
    anchors = build_anchors()
    print()
    print("=" * 78)
    print("1.  CONSTANTS VS THE PUBLISHED VALUE")
    print("=" * 78)
    failures = 0
    for label, computed, published, tolerance, source in anchors:
        ok = abs(computed - published) <= tolerance
        failures += 0 if ok else 1
        mark = "ok  " if ok else "FAIL"
        print(f"  {mark} [{source}] {label:<38} computed {computed:>14.9f}   "
              f"published {published:>14.9f}")
    print()
    print(f"  {len(anchors)} anchors, {failures} failure(s)")
    if failures:
        raise SystemExit("CONSTANT FAILURE - do not trust any table below")
    return True


# 2. Reference table #########################################################
# ############################################################################

def appendix():
    extra_stops = (-8, -7, -6)
    print()
    print("=" * 78)
    print("2.  OSD LOG8P413 REFERENCE TABLE")
    print("    rows marked * extend Appendix A below -5 stops")
    print("=" * 78)
    print(f"  {'Stops':>6}  {'Scene Linear':>14}  {'OSD Log8P413':>13}  "
          f"{'10-bit Full':>11}  {'12-bit Full':>11}")
    rows = [("Black", 0.0)]
    rows += [(f"{stop}", scene_linear_at(stop))
             for stop in list(extra_stops) + list(range(-5, 12))]
    for name, scene_linear in rows:
        encoded = osd_log8p413(scene_linear)
        mark = "*" if name in {str(stop) for stop in extra_stops} else " "
        print(f" {mark}{name:>6}  {scene_linear:>14.9f}  {encoded:>13.8f}  "
              f"{code_value_10(encoded):>11d}  {code_value_12(encoded):>11d}")
    print("    12-bit column is round(encoded * 4095)")
    print("    below -5 stops the curve is the linear toe, and its step halves")
    print("    with each further stop: 30 code values, then 15, then 7.5")


# 3. Where the pure log segment ends #########################################
# ############################################################################

# label, break into the linear segment, encoded value at that break
segments_table = [
    ("osd-log8p413", osd_log8p413_d, osd_log8p413_e),
    ("acescct", acescct_linear_break, acescct_a * acescct_linear_break + acescct_b),
    ("arri-logc3", arri_logc3_linear_cut, arri_logc3_e * arri_logc3_linear_cut + arri_logc3_f),
    ("bmd-di", bmd_di_linear_cut, bmd_di_log_cut),
    ("arri-logc4", None, None),
    ("cineon", None, None),
    ("ploglin", None, None),
]


def run_segments():
    print()
    print("=" * 78)
    print("3.  WHERE THE PURE-LOG SEGMENT ENDS")
    print("    the exposure at which the encoding leaves the log branch for its")
    print("    linear segment.  A curve with no transition above zero light is")
    print("    a pure log.")
    print("=" * 78)
    for label, break_scene_linear, encoded in segments_table:
        if break_scene_linear is None:
            print(f"  {label:<14} pure log")
            continue
        print(f"  {label:<14} break at scene linear {break_scene_linear:<12.9f}  "
              f"= {stops(break_scene_linear):+7.3f} stops under middle grey  "
              f"(encoded {encoded:.8f} = code {code_value_10(encoded)})")


# 4. Code values per stop ####################################################
# ############################################################################

# Code values (10-bit) per stop of exposure.  Each entry mirrors its curve:
# one expression per branch, on the same break as the curve itself.

code_values_per_stop = {
    "osd-log8p413": lambda scene_linear: (osd_log8p413_a if scene_linear >= osd_log8p413_d
                                          else osd_log8p413_c * scene_linear * ln2) * full_range_10,

    "acescct": lambda scene_linear: (1 / 17.52 if scene_linear > acescct_linear_break
                                     else acescct_a * scene_linear * ln2) * full_range_10,

    "arri-logc3": lambda scene_linear: (arri_logc3_c * log10_2 * arri_logc3_a * scene_linear
                                        / (arri_logc3_a * scene_linear + arri_logc3_b)
                                        if scene_linear > arri_logc3_linear_cut
                                        else arri_logc3_e * scene_linear * ln2) * full_range_10,

    "arri-logc4": lambda scene_linear: (arri_logc4_b / 14 * (arri_logc4_a * scene_linear
                                                             / (arri_logc4_a * scene_linear + 64.0))
                                        if scene_linear >= arri_logc4_t
                                        else (1 / arri_logc4_s) * scene_linear * ln2) * full_range_10,

    "bmd-di": lambda scene_linear: (bmd_di_c * scene_linear / (scene_linear + bmd_di_a)
                                    if scene_linear > bmd_di_linear_cut
                                    else bmd_di_m * scene_linear * ln2) * full_range_10,

    # pure logs, constant by construction
    "cineon": lambda scene_linear: cineon_code_values_per_stop,
    "ploglin": lambda scene_linear: ploglin_code_values_per_stop,
}


def run_slopes():
    labels = list(code_values_per_stop)
    print()
    print("=" * 78)
    print("4.  CODE VALUES (10-bit) PER STOP OF EXPOSURE")
    print("    bmd-di is DaVinci Intermediate")
    print("=" * 78)
    print("  stops  " + "".join(f"{label:>13}" for label in labels))
    for stop in (11, 10, 5, 2, 1, 0, -1, -2, -3, -4, -5, -6, -7, -8, -9, -10):
        row = "".join(f"{code_values_per_stop[label](scene_linear_at(stop)):>13.2f}"
                      for label in labels)
        print(f"  {stop:>5}  {row}")
    print()
    print(f"  printer-light points per stop (code values / {printer_light_step:g}):")
    for stop in (0, -5, -6, -7):
        row = "".join(f"{label} {code_values_per_stop[label](scene_linear_at(stop)) / printer_light_step:6.2f}  "
                      for label in labels)
        print(f"    {stop:>3} stops: {row}")


# 5. Depth ###################################################################
# ############################################################################

def depth_at(resolution, label):
    """Deepest exposure at which `label` still resolves `resolution` code
    values per stop.  Bisection: the resolution is monotonic in scene linear
    for every curve here, with or without a linear toe."""
    low, high = -20.0, 0.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if code_values_per_stop[label](scene_linear_at(middle)) >= resolution:
            high = middle
        else:
            low = middle
    return high


def run_depths():
    print()
    print("=" * 78)
    print("5.  DEPTH  -  deepest exposure still resolving N code values per stop")
    print("    a pure log holds its resolution at any depth, so it is unbounded")
    print("=" * 78)
    print("  CV/stop" + "".join(f"{label:>13}" for label in code_values_per_stop))
    for resolution in (20, 15, 10, 5, 2, 1):
        row = ""
        for label in code_values_per_stop:
            depth = depth_at(resolution, label)
            row += f"{'pure log' if depth <= -19.99 else f'{depth:.2f}':>13}"
        print(f"  {resolution:>7}{row}")


# 6. Slope continuity ########################################################
# ############################################################################

def run_continuity():
    print()
    print("=" * 78)
    print("6.  SLOPE CONTINUITY AT THE LOG -> LINEAR HANDOFF  (C1 check)")
    print("=" * 78)
    for label, break_scene_linear, _ in segments_table:
        if break_scene_linear is None:
            continue
        log_branch = code_values_per_stop[label](break_scene_linear * (1 + 1e-9))
        linear_branch = code_values_per_stop[label](break_scene_linear * (1 - 1e-9))
        relative = abs(log_branch - linear_branch) / max(log_branch, linear_branch)
        flag = "matched" if relative < 1e-5 else f"JUMP ({relative:.2e})"
        print(f"  {label:<14} log {log_branch:9.4f} CV/st   "
              f"linear {linear_branch:9.4f} CV/st   {flag}")


# 7. Decode, round-trip, cross-checks ########################################
# ############################################################################

def run_checks():
    print()
    print("=" * 78)
    print("7.  DECODE / ROUND-TRIP  AND  CROSS-CHECKS")
    print("=" * 78)
    worst = 0.0
    for stop in range(-10, 12):
        scene_linear = scene_linear_at(stop)
        worst = max(worst, abs(osd_log8p413_inv(osd_log8p413(scene_linear)) - scene_linear))
    print(f"  osd-log8p413 round trip, -10..+11 stops: "
          f"max |decoded - scene linear| = {worst:.3e}")

    print()
    print("  scene linear at encoded unity:")
    for label, inverse in (("osd-log8p413", osd_log8p413_inv), ("bmd-di", bmd_di_inv)):
        scene_linear = inverse(1.0)
        print(f"    {label:<14} {scene_linear:>12.4f}  "
              f"(= {stops(scene_linear):.3f} stops above middle grey)")

    print()
    print("  printer light, the step size osd-log8p413 is built on:")
    print(f"    1 point   = {printer_light_step:g} code values = "
          f"1 / {full_range_10 / printer_light_step:.1f} of full range")
    print(f"    8 points  = 1 stop  = {8 * printer_light_step:.0f} code values per stop")
    print(f"    12 points = 1 stop  = {12 * printer_light_step:.0f} code values per stop")

    print()
    print("  film reference, code values per stop:")
    print(f"    cineon (Kodak)    {cineon_code_values_per_stop:6.2f}  "
          f"= {cineon_code_values_per_stop / printer_light_step:5.2f} printer-light points  "
          f"(0.18 density per stop, 0.002 per code)")
    print(f"    ploglin (Pines)   {ploglin_code_values_per_stop:6.2f}  "
          f"= {ploglin_code_values_per_stop / printer_light_step:5.2f} printer-light points  "
          f"({ploglin_code_values_per_decade:.0f} per decade)")

    print()
    print(f"  arri-logc3, middle grey to clip 0.9539 : "
          f"{-(stops((10.0 ** ((0.9539 - arri_logc3_d) / arri_logc3_c) - arri_logc3_b) / arri_logc3_a)):+.3f} stops")
    print(f"  arri-logc4 hardware max, decoded       : {arri_logc4_inv(1.0):.3f}  "
          f"(ARRI App. B prints 469.80)")
    print(f"  arri-logc4 top of the 10-bit table     : {stops(arri_logc4_inv(1.0)):+.3f} "
          f"stops above middle grey  (ARRI prints 11.35)")


# ############################################################################

if __name__ == "__main__":
    run_anchors()
    appendix()
    run_segments()
    run_slopes()
    run_depths()
    run_continuity()
    run_checks()
    print()
    print("=" * 78)
    print("end")
    print("=" * 78)
