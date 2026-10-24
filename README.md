<div align="center">

<!-- TODO: temporary banner — replace when the logo is final -->
<img src="img/readme/osdwcs-logo01-banner01.png" alt="OSDwcs" width="100%">

# OSD Working Color Space
___

**A scene-referred working color space built for legacy color grading tools.**<br>
Eight printer-light points to the stop · middle gray at 0.413 · legacy tools on a color-managed pipeline.

[![CC BY-SA 4.0][cc-by-sa-shield]][cc-by-sa] [![MIT][mit-shield]][mit]

[**OSDwcs White paper**](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md) · [**Technical LUTs and DCTLs**](luts/dctls) · [**More creative DCTLs and tools**](https://codeberg.org/OSDanger/shared-dctl)

</div>

> [!NOTE]
> **This is a passion project.** It is not a standard, and it does not aim to replace DaVinci Wide Gamut, ACEScct or any other industry reference. I publish it in case it is useful to someone else. Feel free to try it out.
>
> It is a working space: grade inside it, then convert back out. It is not meant as an intermediate format. See **[Still to explore](#still-to-explore)**.

## What it is

Two components, one goal: legacy grading tools (lift/gamma/gain/offset, printer lights) that behave predictably inside a modern, color-managed pipeline.

| Component | What it does |
|---|---|
| **OSD Log8P413** | A logarithmic transfer function where the Offset control tracks real photometric exposure, and **eight printer-light points correspond exactly to one stop** of exposure. Its log segment extends unusually deep into the shadows. The linear toe only kicks in at the noise floor, to smooth out the black point. |
| **OSD Wide Gamut** | A working color gamut sized to encompass industry-standard production gamuts (like ARRI Wide Gamut 3/4, Sony SGamut3.cine) without carrying excessive volume, so there's no gamut clipping. |

<img src="img/whitepaper/osd-log8p413/osd-log8p413_encoding-transfer-function.png" alt="OSD Log8P413 encoding transfer function" width="500">

<table>
  <tr>
    <td width="33%"><img src="img/whitepaper/osd-wg_cie1931/1_OSDwg_CIE1931graph_CinemaCamera_Titled.png" alt="Cinema camera gamut"><br><sub><b>Cinema camera</b> in the CIE 1931 diagram.</sub></td>
    <td width="33%"><img src="img/whitepaper/osd-wg_cie1931/2_OSDwg_CIE1931graph_Display_Titled.png" alt="Display gamut"><br><sub><b>Display</b> reference.</sub></td>
    <td width="33%"><img src="img/whitepaper/osd-wg_cie1931/3_OSDwg_CIE1931graph_WorkingSpace_Titled.png" alt="OSD working space gamut"><br><sub><b>OSD Wide Gamut</b>: the working space itself.</sub></td>
  </tr>
</table>

## Usage

Use OSDwcs as the timeline (*working*) color space while grading, and convert back out for delivery.

*Camera Native* → **Transform to OSDwcs** → *Grade in this color space* → *Transform to the Delivery color space*

### In DaVinci Resolve

1. Convert camera originals to OSDwcs via a LUT or a Transform node. See **Conversion assets** below.
2. *(Optional)* Set the timeline color space to **DWG / ACEScct**.
   <!-- TODO: add why we are doing that, and a screenshot of the Color Management settings (img/readme/usage-cst.png) -->
3. Grade.
   Legacy video/log-based tools behave as expected, middle gray sits at **0.413**, near the Cineon convention they were designed around.
   Printer lights land on a clean stop grid: **8 printer-light points = 1 stop**.
4. Convert back to your delivery color space for output.

### Conversion assets

- **IDT DCTLs**: input device transforms, one color space to the other, in [`luts/dctls`](luts/dctls).
- **OSD Transform DCTLs**: work like the Color Space Transform OFX in Resolve, in [shared-dctl](https://codeberg.org/OSDanger/shared-dctl).

---

## Design rationale

These are my personal preferences, not a critique.

### Why not DaVinci Wide Gamut Intermediate?

- Offset breaks the exposure response. The built-in offset makes the transfer function non-linear to exposure, so image contrast is always affected by the adjustment.
- Middle gray sits too low for my taste. DWG puts it at ~0.336, well under the ~0.435 the Cineon convention uses, which is what legacy tools and my habits expect.

### Why not ACEScct?

- Pure-log exposure response, which is good, but the toe is too aggressive. Extreme lift adjustments turn blacks muddy instead of smooth.
- AP1 is built around ACESwhite, which needs a CAT. That is one step too many for 90% of the projects I grade.
- AP1 is too narrow, so it clips, and its gamut angle shifts colors. Skintones lean too yellow for my taste.

### Why not ACEScc?

- No toe at all, so nothing smooths the blacks under extreme adjustment. It is the opposite failure of ACEScct.
- Same problems with the AP1 gamut.

## Still to explore

- **OSDwcs as an intermediate format.** Handing out OSDwcs-encoded images to someone else, the way ACES2065-1 or a camera log such as LogC3 / LogC4 is used. I have never formally tried it, so I would not assume it works before it has been tested.
- **High-EI footage through a clipping format.** The ARRI ALEXA 35 at a high exposure index can push scene highlights above 1.0. Any format that clips at 1.0, ProRes for instance, will cut them. I have not tested this with linear EXR yet.
- **OCIO.** A config should be possible, but nothing has been written yet.

## Documentation

The [white paper](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md) has the full specification. The [shared-dctl](https://codeberg.org/OSDanger/shared-dctl) repository holds the DCTL collection, including OSD Transform v2.5.

___

## License

This repository is primarily a documentation project.

- The white paper, specification, documentation, images and LUT data (`*.md`, `/docs`, `/img`, `*.cube`) are under [CC BY-SA 4.0][cc-by-sa].
- Code (`.py`, DCTL, scripts, tooling) is under [MIT][mit].

## Credits

OSD Working Color Space (OSDwcs) was developed by Olivier Séguin-Dang, a freelance colorist in Montréal.
Source: https://codeberg.org/OSDanger/osd-working-color-space

[cc-by-sa]: https://creativecommons.org/licenses/by-sa/4.0/
[cc-by-sa-shield]: https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg
[mit]: https://opensource.org/license/mit/
[mit-shield]: https://img.shields.io/badge/License-MIT-blue.svg
