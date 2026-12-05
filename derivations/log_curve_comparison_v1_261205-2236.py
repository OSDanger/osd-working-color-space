#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
    Log curves - encoding comparison

    by Olivier Seguin-Dang

    v01 - 2026-12-05


    Prints the comparison table published in
    docs/Log Curves - Encoding Comparison.md

    Encoder and decoder for every curve are transcribed from
    [dctl]  OSD Transform v2.5.2, lin_to_* and *_to_lin functions.

    Code values are normalised the way the DCTL works: 1.0 is the top of a
    full-range 10-bit container, 1023.

    Every column of the table is derived from the encoder alone, except the
    clip value, which comes from the decoder:

        middle gray code      encoder(0.18)
        clip                  decoder(1.0)
        stops above           log2(clip / 0.18)
        stops below           log2(0.18 / toe breakpoint), when there is one
        log span              stops above + stops below
        codes per stop        1023 * d(encoder) / d(log2(x)), at the sampled point

    The last one is a local rate, not a sweep, because the rate is not constant
    on most of these curves.

    Requires Python 3.8+.  No third-party packages.

        python3 log_curve_comparison_v1_261205-2236.py
"""

from math import log, log2, log10

mid_gray = 0.18
full_range_10 = 1023


# OSD Log8P413 ###############################################################
# ############################################################################

osd_a = 0.058651026393
osd_b = 0.413
osd_c = 15.042763541364
osd_d = 0.005625
osd_e = 0.119744868035


def osd_enc(x):
    if x >= osd_d:
        return log2(max(x / mid_gray, 1e-10)) * osd_a + osd_b
    return osd_c * (x - osd_d) + osd_e


def osd_dec(y):
    if y >= osd_e:
        return 2 ** ((y - osd_b) / osd_a) * mid_gray
    return (y - osd_e) / osd_c + osd_d


# ACEScct ####################################################################
# ############################################################################

cct_a = 0.0729055341958355
cct_b = 10.5402377416545
cct_cut = 0.0078125


def cct_enc(x):
    if x > cct_cut:
        return (log2(x) + 9.72) / 17.52
    return cct_b * x + cct_a


def cct_dec(y):
    if y > 0.155251141552511:
        return 2 ** (y * 17.52 - 9.72)
    return (y - cct_a) / cct_b


# DaVinci Intermediate #######################################################
# ############################################################################

di_a = 0.07329248
di_b = 0.0075
di_cut = 0.00262409


def di_enc(x):
    if x <= di_cut:
        return x * 10.44426855
    return (log2(x + di_b) + 7.0) * di_a


def di_dec(y):
    if y <= 0.02740668:
        return y / 10.44426855
    return 2 ** (y / di_a - 7.0) - di_b


# Apple Log ##################################################################
# ############################################################################

ap_a = 0.08550479
ap_b = 0.00964052
ap_c = 0.69336945
ap_d = 0.05641088
ap_e = 47.28711236


def ap_enc(x):
    if x >= 0.01:
        return ap_a * log2(x + ap_b) + ap_c
    return max(ap_e * (x + ap_d) ** 2, 0.0)


def ap_dec(y):
    if y >= 0.20855531:
        return 2 ** ((y - ap_c) / ap_a) - ap_b
    return max((y / ap_e) ** 0.5 - ap_d, -ap_d)


# ARRI LogC3, EI 800 ########################################################
# ############################################################################

lc3_a = 0.24719
lc3_b = 0.052272
lc3_c = 0.385537
lc3_d = 5.367655
lc3_e = 0.092809
lc3_cut = 0.010591


def lc3_enc(x):
    if x > lc3_cut:
        return lc3_a * log10(5.555556 * x + lc3_b) + lc3_c
    return lc3_d * x + lc3_e


def lc3_dec(y):
    if y > 0.149658:
        return (10 ** ((y - lc3_c) / lc3_a) - lc3_b) / 5.555556
    return (y - lc3_e) / lc3_d


# ARRI LogC4 ################################################################
# ############################################################################

lc4_a = 2231.82630906769
lc4_b = 0.01805699612
lc4_c = 0.11359720861
lc4_d = 0.09286412512219
lc4_e = 0.90713587488


def lc4_enc(x):
    if x < -lc4_b:
        return (x + lc4_b) / lc4_c
    return (log2(lc4_a * x + 64.0) - 6.0) / 14.0 * lc4_e + lc4_d


def lc4_dec(y):
    if y < 0.0:
        return y * lc4_c - lc4_b
    return (2 ** (14.0 * (y - lc4_d) / lc4_e + 6.0) - 64.0) / lc4_a


# BMD Film Gen 5 ############################################################
# ############################################################################

bmd_a = 8.283605932402494
bmd_b = 0.09246575342465753
bmd_c = 0.08692876065491224
bmd_d = 0.005494072432257808
bmd_e = 0.5300133392291939
bmd_cut = 0.005


def bmd_enc(x):
    if x < bmd_cut:
        return x * bmd_a + bmd_b
    return bmd_c * log(x + bmd_d) + bmd_e


def bmd_dec(y):
    if y < 0.1338837831:
        return (y - bmd_b) / bmd_a
    return 2.718281828459045 ** ((y - bmd_e) / bmd_c) - bmd_d


# Canon Log2 ################################################################
# ############################################################################

cl2_a = 0.281863093
cl2_b = 87.09937546
cl2_c = 0.035388128


def cl2_enc(x):
    if x >= 0.0:
        return cl2_a * log10(x * cl2_b + 1.0) + cl2_c
    return -(cl2_a * log10(-x * cl2_b + 1.0) - cl2_c)


def cl2_dec(y):
    if y >= cl2_c:
        return (10 ** ((y - cl2_c) / cl2_a) - 1.0) / cl2_b
    return (1.0 - 10 ** ((cl2_c - y) / cl2_a)) / cl2_b


# Canon Log3 ################################################################
# ############################################################################

cl3_a = 0.36726845
cl3_b = 14.98325
cl3_c = 0.12240537
cl3_d = 1.9754798
cl3_e = 0.12512219
cl3_f = 0.12783901
cl3_cut = 0.0126


def cl3_enc(x):
    if x < -cl3_cut:
        return -cl3_a * log10(1.0 - cl3_b * x) + cl3_f
    if x <= cl3_cut:
        return cl3_d * x + cl3_e
    return cl3_a * log10(1.0 + cl3_b * x) + cl3_c


def cl3_dec(y):
    if y > cl3_c:
        return (10 ** ((y - cl3_c) / cl3_a) - 1.0) / cl3_b
    if y >= 0.100537775223865:
        return (y - cl3_e) / cl3_d
    return (1.0 - 10 ** ((cl3_f - y) / cl3_a)) / cl3_b


# DJI D-Log #################################################################
# ############################################################################

dl_a = 6.025
dl_b = 0.0929
dl_c = 0.9892
dl_d = 0.0108
dl_e = 0.256663
dl_f = 0.584555
dl_cut = 0.0078


def dl_enc(x):
    if x <= dl_cut:
        return dl_a * x + dl_b
    return log10(x * dl_c + dl_d) * dl_e + dl_f


def dl_dec(y):
    if y <= 0.14:
        return (y - dl_b) / dl_a
    return (10 ** (3.89616 * y - 2.27752) - dl_d) / dl_c


# DJI D-Log2 ################################################################
# ############################################################################

dl2_m1 = 2.960935245492250
dl2_o1 = 0.028961695254132
dl2_v1 = 0.148314799066323
dl2_m2 = 0.059439938321493
dl2_v2 = 0.304985337243402
dl2_m3 = 16.285770761945304
dl2_mid_log = -2.473931188332412


def dl2_enc(x):
    if x < dl2_o1:
        return dl2_m1 * (x - dl2_o1) + dl2_v1
    if x < mid_gray:
        return dl2_m2 * (log2(x) - dl2_mid_log) + dl2_v2
    return log2(x * (2 ** dl2_m3 - 1.0) / 475.0 + 1.0) / dl2_m3


def dl2_dec(y):
    if y < dl2_v1:
        return (y - dl2_v1) / dl2_m1 + dl2_o1
    if y < dl2_v2:
        return 2 ** ((y - dl2_v2) / dl2_m2 + dl2_mid_log)
    return 475.0 / (2 ** dl2_m3 - 1.0) * (2 ** (dl2_m3 * y) - 1.0)


# FilmLight T-Log ###########################################################
# ############################################################################

tl_a = 16.18437649
tl_b = 0.075
tl_c = 0.09232903
tl_d = 0.55201266
tl_e = 0.00570482


def tl_enc(x):
    if x < 0.0:
        return tl_a * x + tl_b
    return log(x + tl_e) * tl_c + tl_d


def tl_dec(y):
    if y < tl_b:
        return (y - tl_b) / tl_a
    return 2.718281828459045 ** ((y - tl_d) / tl_c) - tl_e


# Fujifilm F-Log ############################################################
# ############################################################################

fl_a = 0.555556
fl_b = 0.009468
fl_c = 0.344676
fl_d = 0.790453
fl_e = 8.735631
fl_f = 0.092864
fl_cut = 0.00089


def fl_enc(x):
    if x >= fl_cut:
        return fl_c * log10(fl_a * x + fl_b) + fl_d
    return fl_e * x + fl_f


def fl_dec(y):
    if y >= 0.100537775223865:
        return 10 ** ((y - fl_d) / fl_c) / fl_a - fl_b / fl_a
    return (y - fl_f) / fl_e


# Fujifilm F-Log2 ###########################################################
# ############################################################################

fl2_a = 5.555556
fl2_b = 0.064829
fl2_c = 0.245281
fl2_d = 0.384316
fl2_e = 8.799461
fl2_f = 0.092864
fl2_cut = 0.000889


def fl2_enc(x):
    if x >= fl2_cut:
        return fl2_c * log10(fl2_a * x + fl2_b) + fl2_d
    return fl2_e * x + fl2_f


def fl2_dec(y):
    if y >= 0.100686685370811:
        return 10 ** ((y - fl2_d) / fl2_c) / fl2_a - fl2_b / fl2_a
    return (y - fl2_f) / fl2_e


# RED Log3G10 ###############################################################
# ############################################################################

g10_a = 0.224282
g10_b = 0.01
g10_c = 155.975327
g10_d = 15.1927


def g10_enc(x):
    if x > -g10_b:
        return g10_a * log10((x + g10_b) * g10_c + 1.0)
    return (x + g10_b) * g10_d


def g10_dec(y):
    if y > 0.0:
        return (10 ** (y / g10_a) - 1.0) / g10_c - g10_b
    return y / g10_d - g10_b


# Sony S-Log3 ###############################################################
# ############################################################################

sl3_a = 261.5
sl3_cut = 0.01125
sl3_cut_code = 171.2102946929 / 1023.0


def sl3_enc(x):
    if x >= sl3_cut:
        return (420.0 + log10((x + 0.01) / 0.19) * sl3_a) / 1023.0
    return (x * (171.2102946929 - 95.0) / sl3_cut + 95.0) / 1023.0


def sl3_dec(y):
    if y >= sl3_cut_code:
        return 10 ** ((y * 1023.0 - 420.0) / sl3_a) * 0.19 - 0.01
    return (y * 1023.0 - 95.0) * sl3_cut / (171.2102946929 - 95.0)


# Table #####################################################################
# ############################################################################

# name, encoder, decoder, linear breakpoint of the toe (None if the log
# segment runs under code 0)
curves = [
    ("OSD Log8P413", osd_enc, osd_dec, 0.005625),
    ("ACEScct", cct_enc, cct_dec, 0.0078125),
    ("DaVinci Intermediate", di_enc, di_dec, 0.00262409),
    ("Apple Log", ap_enc, ap_dec, 0.01),
    ("ARRI LogC3 (EI 800)", lc3_enc, lc3_dec, 0.010591),
    ("ARRI LogC4", lc4_enc, lc4_dec, None),
    ("BMD Film Gen 5", bmd_enc, bmd_dec, 0.005),
    ("Canon Log2", cl2_enc, cl2_dec, None),
    ("Canon Log3", cl3_enc, cl3_dec, 0.0126),
    ("DJI D-Log", dl_enc, dl_dec, 0.0078),
    ("DJI D-Log2", dl2_enc, dl2_dec, dl2_o1),
    ("FilmLight T-Log", tl_enc, tl_dec, None),
    ("Fujifilm F-Log", fl_enc, fl_dec, 0.00089),
    ("Fujifilm F-Log2", fl2_enc, fl2_dec, 0.000889),
    ("RED Log3G10", g10_enc, g10_dec, None),
    ("Sony S-Log3", sl3_enc, sl3_dec, 0.01125),
]


def codes_per_stop(enc, x, h=1e-4):
    """10-bit code values per stop, local rate around x."""
    return full_range_10 * (enc(x * 2 ** h) - enc(x * 2 ** -h)) / (2 * h)


header = ("| Curve | Middle gray code | Clip, linear at code 1.0 |"
          " Stops above middle gray | Stops below, to the toe | Log span |"
          " Codes/stop at middle gray | Codes/stop at the bottom of the log"
          " segment | Codes/stop at the top |")
rule = "| --- " * 9 + "|"
print(header)
print(rule)

for name, enc, dec, toe in curves:
    grey = enc(mid_gray)
    clip = dec(1.0)
    above = log2(clip / mid_gray)
    below = log2(mid_gray / toe) if toe else None
    span = above + below if below else above
    low = max(0.02, toe * 1.001) if toe else 0.02
    print("| {} | {:.5f} | {:.3f} | +{:.2f} | {} | {}{} | {:.1f} | {:.1f} | {:.1f} |"
          .format(name, grey, clip, above,
                  "−{:.2f}".format(below) if below else "none",
                  "{:.2f}".format(span), "" if below else " \\*",
                  codes_per_stop(enc, mid_gray),
                  codes_per_stop(enc, low),
                  codes_per_stop(enc, clip * 0.995)))


# Checks ####################################################################
# ############################################################################

checks = [
    ("osd middle gray is exactly 0.413", abs(osd_enc(0.18) - 0.413) < 1e-12),
    ("osd round trip at code 0.5", abs(osd_enc(osd_dec(0.5)) - 0.5) < 1e-12),
    ("osd toe starts at -5 stops",
     abs(log2(0.18 / 0.005625) - 5.0) < 1e-12),
    # the DCTL constants are rounded to six digits, hence the loose tolerance
    ("log3g10 clips at 1024x middle gray", abs(g10_dec(1.0) / 0.18 - 1024.0) < 0.05),
    ("clog3 round trip at code 0.5", abs(cl3_enc(cl3_dec(0.5)) - 0.5) < 1e-9),
    ("davinci intermediate: code 0 is linear 0", abs(di_dec(0.0)) < 1e-12),
]

print()
for label, ok in checks:
    print("{}  {}".format("PASS" if ok else "FAIL", label))
