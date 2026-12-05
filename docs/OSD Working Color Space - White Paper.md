# OSD Working Color Space - White Paper

Date: 2026-06-19

## Intro
**OSD Working Color Space**, also known as **OSDwcs**, is a scene-referred working color space designed to facilitate the use of **legacy color grading tools** within a modern color-managed workflow.

**OSDwcs** consists of two primary components:
1. **OSD Log8P413**: A logarithmic transfer function where **eight printer-light points** correspond precisely to **one stop** of exposure.
2. **OSD Wide Gamut**: A working color gamut optimized to encompass industry-standard production gamuts without introducing excessive volume.

## OSD Log8P413 Transfer Function
**OSD Log8P413** is an intermediate logarithmic encoding designed for color grading. It is optimized for predictable behavior with legacy grading tools (LGGO), with a direct exposure-based relationship between code values and photographic stops, specifically tailored for printer-light (offset) workflows.

A defining characteristic of OSD Log8P413 is the alignment of **eight printer-light points** to exactly one stop of exposure. This allows for precise, repeatable density adjustments using standard offset controls.

OSD Log8P413 is intended for internal processing and is not designed as a camera capture encoding or a delivery format.

___

### Curve Characteristics

OSD Log8P413 utilizes a piecewise function to ensure numerical stability for near-zero and negative values.

The design philosophy prioritizes a pure logarithmic response across the widest usable range. The transition from the logarithmic curve to the linear toe is placed at the noise floor, and the log segment holds its full 60 code values per stop down to that point. Below the threshold the toe takes over, halving its step with each additional stop.

This extended logarithmic linearity ensures a photometric exposure response deep into the low end, restricting the linear segment—and potential density deviations—exclusively to the extreme noise floor.

<div align="center">
  <img src="../img/whitepaper/osd-log8p413/osd-log8p413_encoding-transfer-function.png" alt="OSD Log8P413" width="500"/>
</div>

___

### Encoding Function

The function for encoding relative scene linear values is defined as follows:

$$ \mathrm{OSDLog8P413} = \log_2\!\left(\frac{\mathrm{SceneLinear}}{0.18}\right)\cdot A + B \qquad \text{where } \mathrm{SceneLinear} \ge D $$

$$ \mathrm{OSDLog8P413} = C \cdot (\mathrm{SceneLinear} - D) + E \qquad \text{where } \mathrm{SceneLinear} < D $$


### Decoding Function

The function for reconstructing relative scene linear values from OSD Log8P413, is defined as follows:

$$ \mathrm{SceneLinear} = 2^{\frac{\mathrm{OSDLog8P413} - B}{A}} \cdot 0.18 \qquad \text{where } \mathrm{OSDLog8P413} \ge E $$

$$ \mathrm{SceneLinear} = \frac{\mathrm{OSDLog8P413} - E}{C} + D \qquad \text{where } \mathrm{OSDLog8P413} < E $$


### Constants

The following constants define the OSD Log8P413 curve:

$$ \begin{aligned} A &= 0.058651026393 \\ B &= 0.413 \\ C &= 15.042763541364 \\ D &= 0.005625 = \mathrm{LinToeThreshold} \\ E &= 0.119744868035 = \mathrm{LogToeThreshold} \end{aligned} $$

___


### Signal Definition and Operating Range

Scene Linear represents relative scene-referred linear light, where Scene Linear middle gray is normalized as follows:

$$ \mathrm{SceneLinear}_{\text{mid-gray}} = 0.18 $$

OSD Log8P413 encodes middle gray at the normalized value:

$$ \mathrm{OSDLog8P413}(0.18) = 0.413 $$

**Dynamic Range**: The curve encodes approximately **15 stops** of dynamic range within the normalized $[0,1]$ signal range, distributed as:
- **5 stops below** middle gray (down to the linear toe threshold).
- **10.008 stops above** middle gray (reaching unity).

**Out-of-Range Handling**: Scene Linear is theoretically unbounded and may exceed unity or contain negative values. OSD Log8P413 is not inherently bounded to the normalized $[0,1]$ range. Encoded values extending beyond this range are valid and can be preserved to ensure correct round-trip decoding.

___

### Exposure and Printer-Light Quantization

OSD Log8P413 is designed to align with the printer-light step size of DaVinci Resolve, where one printer-light point equates to **7.5 code values** in a 10-bit representation. That step is the base of the curve. The measurement is in [Offset and Printer Light](Offset%20-%20Printer%20Light.md).

To balance adjustment precision with dynamic range, the curve is defined such that **eight printer-light points equal one photographic stop**.

This results in the following quantization steps:

$$ \Delta \mathrm{CV}_{10\text{-bit}}^{\text{per stop}} = 8 \times 7.5 = 60 $$

In normalized floating-point representation over the $[0,1]$ range:

$$ \Delta_{\text{norm}}^{\text{per stop}} = \frac{60}{1023} \approx 0.058651026393 $$

and per printer-light point:

$$ \Delta_{\text{norm}}^{\text{per printer light}} = \frac{7.5}{1023} \approx 0.007331378299 $$


| Exposure Change        | DaVinci Resolve Printer Lights | ΔCV (10-bit) | ΔNormalized |
|------------------------|--------------------------------|--------------|-------------|
| 1/8 Stop               | 1                              | 7.5          | 0.00733138  |
| 1 Stop                 | 8                              | 60           | 0.05865103  |

___


## OSD Wide Gamut

**OSD Wide Gamut** (OSDwg) defines the color primaries used in the OSD Working Color Space. The gamut is engineered to be sufficiently wide to prevent gamut clipping of valid scene data while minimizing unused volume.

OSDwg is explicitly optimized to fully encompass key production camera gamuts, including **ARRI Wide Gamut 3**, **ARRI Wide Gamut 4**, and **Sony S-Gamut3.Cine**. Intermediate gamuts such as **ACES AP1**—as well as standard display gamuts—are also fully contained within OSDwg.

All chromaticity values are defined using the **CIE 1931 2 Degree Standard Observer**.


<table align="center" style="border: none;">
  <tr>
    <td style="text-align: center; border: none;">
      <img src="../img/whitepaper/osd-wg_cie1931/1_OSDwg_CIE1931graph_CinemaCamera_Titled.png" width="400" />
    </td>
    <td style="text-align: center; border: none;">
      <img src="../img/whitepaper/osd-wg_cie1931/2_OSDwg_CIE1931graph_Display_Titled.png" width="400" />
    </td>
    <td style="text-align: center; border: none;">
      <img src="../img/whitepaper/osd-wg_cie1931/3_OSDwg_CIE1931graph_WorkingSpace_Titled.png" width="400" />
    </td>
  </tr>
</table>

___

### RGB Primaries

The RGB primaries of OSD Wide Gamut are defined as follows:

| Primary           | x      | y       |
| ----------------- | ------ | ------- |
| Red               | 0.8200 |  0.3057 |
| Green             | 0.1462 |  0.9158 |
| Blue              | 0.0788 | -0.1159 |
| White Point (D65) | 0.3127 |  0.3290 |

### OSDwg to CIE XYZ Conversion

The conversion from OSD Wide Gamut to CIE 1931 XYZ is defined as follows:

$$ \begin{bmatrix} X \\ Y \\ Z \end{bmatrix} = \begin{bmatrix} 0.7153732 & 0.1395076 & 0.0955752 \\ 0.2666946 & 0.8738786 & -0.1405732 \\ -0.1096615 & -0.0591619 & 1.2578811 \\ \end{bmatrix} \cdot \begin{bmatrix} R_{\mathrm{OSDwg}} \\ G_{\mathrm{OSDwg}} \\ B_{\mathrm{OSDwg}}  \end{bmatrix} $$

### CIE XYZ to OSDwg Conversion

The conversion from CIE 1931 XYZ to OSD Wide Gamut is defined as follows:

$$ \begin{bmatrix} R_{\mathrm{OSDwg}} \\ G_{\mathrm{OSDwg}} \\ B_{\mathrm{OSDwg}} \end{bmatrix} = \begin{bmatrix} 1.4674425 & -0.2436571 & -0.1387275 \\ -0.4305195 & 1.2245318 & 0.1695576 \\ 0.1076823 & 0.0363515 & 0.7908683 \\ \end{bmatrix} \cdot \begin{bmatrix} X \\ Y \\ Z \end{bmatrix} $$


### OSDwg to ACES AP0 Conversion

Both ACES matrices below are derived rather than measured. OSDwg to CIE XYZ is built from the primaries listed above and the D65 white point, and ACES AP0 to CIE XYZ from the AP0 primaries and the ACES white point (0.32168, 0.33767). Adapting AP0 from the ACES white point to D65 with CAT02, then applying the inverse of the OSDwg matrix, gives AP0 to OSDwg; the other direction is its inverse. The result reproduces the precomputed matrix in [`IDT ACES2065-1 to OSDwcs.dctl`](../tools/dctls_idt/to_osdwcs/IDT%20ACES2065-1%20to%20OSDwcs.dctl), so the document and the DCTL can be checked against each other.

When converting OSD Wide Gamut to ACES AP0 (SMPTE ST 2065-1), a CAT02 chromatic adaptation is applied to convert from the D65 white point to the ACES white point.
The conversion from OSD Wide Gamut to ACES AP0 is defined as follows:

$$ \begin{bmatrix} R_{\mathrm{AP0}} \\ G_{\mathrm{AP0}} \\ B_{\mathrm{AP0}} \end{bmatrix} = \begin{bmatrix} 0.7640568 & 0.1565402 & 0.0794031 \\ 0.0024109 & 1.1239313 & -0.1263422 \\ -0.1013465 & -0.0553509 & 1.1566974 \\ \end{bmatrix} \cdot \begin{bmatrix} R_{\mathrm{OSDwg}} \\ G_{\mathrm{OSDwg}} \\ B_{\mathrm{OSDwg}} \end{bmatrix} $$


### ACES AP0 to OSDwg Conversion

The conversion from ACES AP0 to OSD Wide Gamut is defined as follows:

$$ \begin{bmatrix} R_{\mathrm{OSDwg}} \\ G_{\mathrm{OSDwg}} \\ B_{\mathrm{OSDwg}} \end{bmatrix} = \begin{bmatrix} 1.2949077 & -0.1857303 & -0.1091774 \\ 0.0100300 & 0.8931073 & 0.0968626 \\ 0.1139360 & 0.0264643 & 0.8595997 \\ \end{bmatrix} \cdot \begin{bmatrix} R_{\mathrm{AP0}} \\ G_{\mathrm{AP0}} \\ B_{\mathrm{AP0}} \end{bmatrix} $$


___

## Appendix A — OSD Log8P413 Reference Table

The following table details the relationship between photographic stops (relative to Middle Gray), Scene Linear values, Normalized OSD Log8P413 values, and their integer representations in 10-bit (0–1023) and 12-bit (0–4095) full ranges. Integer values are rounded to the nearest whole number.

The 60 code values per stop step applies inside the logarithmic segment, which reaches from −5 stops under middle gray up through encoded unity and past it. Below −5 the curve is the linear toe, and its step halves with each further stop: 30 code values per stop at −6, 15 at −7, 7.5 at −8.


| Stops | Scene Linear | OSD Log8P413 | 10-bit Full | 12-bit Full |
| ----: | ----------: | ----------: | ----------: | ----------: |
| Black |           0 |  0.03512932 |          36 |         144 |
|    -8 | 0.000703125 |  0.04570627 |          47 |         187 |
|    -7 |  0.00140625 |  0.05628321 |          58 |         230 |
|    -6 |   0.0028125 |  0.07743710 |          79 |         317 |
|    -5 |    0.005625 |  0.11974487 |         122 |         490 |
|    -4 |     0.01125 |  0.17839589 |         182 |         731 |
|    -3 |      0.0225 |  0.23704692 |         242 |         971 |
|    -2 |       0.045 |  0.29569795 |         302 |        1211 |
|    -1 |        0.09 |  0.35434897 |         362 |        1451 |
|     0 |        0.18 |  0.41300000 |         422 |        1691 |
|     1 |        0.36 |  0.47165103 |         482 |        1931 |
|     2 |        0.72 |  0.53030205 |         542 |        2172 |
|     3 |        1.44 |  0.58895308 |         602 |        2412 |
|     4 |        2.88 |  0.64760411 |         662 |        2652 |
|     5 |        5.76 |  0.70625513 |         722 |        2892 |
|     6 |       11.52 |  0.76490616 |         782 |        3132 |
|     7 |       23.04 |  0.82355718 |         842 |        3372 |
|     8 |       46.08 |  0.88220821 |         902 |        3613 |
|     9 |       92.16 |  0.94085924 |         962 |        3853 |
|    10 |      184.32 |  0.99951026 |        1022 |        4093 |
|    11 |      368.64 |  1.05816129 |        1082 |        4333 |

___

## License

© 2026 Olivier Séguin-Dang. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

*OSD Working Color Space — https://github.com/OSDanger/osd-working-color-space*

