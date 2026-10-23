<div align="center">

<!-- TODO: temporary banner — replace when the logo is final -->
<img src="img/readme/osdwcs-logo01-banner01.png" alt="OSDwcs" width="100%">

# OSD Working Color Space

**A scene-referred working color space built around printer lights.**<br>
Eight printer-light points to the stop · middle gray at 0.413 · legacy tools on a color-managed pipeline.

[![CC BY-SA 4.0][cc-by-sa-shield]][cc-by-sa] [![MIT][mit-shield]][mit]

[**White paper**](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md) · [**OSD Transform DCTLs**](https://codeberg.org/OSDanger/shared-dctl) · [**Source**](https://codeberg.org/OSDanger/osd-working-color-space)

</div>

> [!NOTE]
> **This is a personal working color space, and a passion project.** It is not a standard, and it does not aim to replace DaVinci Wide Gamut, ACES or any other industry reference. It is published in case it is useful to someone else.

> [!IMPORTANT]
> **OSDwcs is a working space, not a delivery format.** It is meant to sit between your camera originals and your delivery transform — do not render or export it as a final look.

## TL;DR

- **What** — a scene-referred working color space made of two parts: **OSD Log8P413**, a log transfer function, and **OSD Wide Gamut**, a working gamut.
- **Why** — so that legacy grading tools (printer lights, lift/gamma/gain, film-style offsets) behave predictably inside a modern, color-managed pipeline.
- **How** — transform your camera color space to OSDwcs, grade, then convert back out for delivery.

## Who it's for

| You are… | Your problem | What OSDwcs gives you |
|---|---|---|
| **Colorist on legacy tools** | Your working space makes printer lights land off the stop grid, and the built-in offset fights your lift/gamma/gain. | **8 printer-light points on exactly 1 stop**, with middle gray at **0.413** — near the Cineon convention those tools were designed around. |
| **Working in RCM / ACES** | ACEScct's toe is too aggressive under extreme lift, AP1 is too narrow and needs a CAT. | A **pure-log response with a deep, gentle toe**, in a gamut wide enough for standard production without an extra transform chain. |
| **Curious about the color science** | Most working spaces are a black box. | A **fully documented** spec: transfer function, gamut, and the reasoning behind every choice, in a white paper you can read and check. |

## What it is

Two components, one goal: predictable exposure behaviour with legacy-style controls.

| Component | What it does |
|---|---|
| **OSD Log8P413** | A logarithmic transfer function where **eight printer-light points correspond exactly to one stop** of exposure. Its log segment extends unusually deep into the shadows — the linear toe only kicks in at the noise floor. |
| **OSD Wide Gamut** | A working color gamut sized to encompass industry-standard production gamuts without carrying excessive volume, so ordinary grades don't clip or shift. |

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

*Camera Native* → **Transform to OSDwcs** → *Grade in your new intermediate color space* → *Delivery color space*

### In DaVinci Resolve

1. Convert camera originals to OSDwcs via a LUT or a Transform node — see **Conversion assets** below.
2. *(Optional)* Set the timeline color space to **DWG / ACEScct**.
   <!-- TODO: add a screenshot of the Color Management settings (img/readme/usage-cst.png) -->
3. Grade. Printer lights land on a clean stop grid:
   **8 printer-light points = 1 stop**.
   Legacy log-based tools behave as expected, middle gray sits at **0.413** — near the Cineon convention they were designed around.
4. Convert back to your delivery color space for output.

### Conversion assets

- **IDT DCTLs** — input device transforms, one color space to the other: [`luts/dctls`](luts/dctls)
- **OSD Transform DCTLs** — works like the Color Space Transform OFX in Resolve: [shared-dctl](https://codeberg.org/OSDanger/shared-dctl)

---

## Design rationale

*Personal preferences, not a critique.*

### Why not DaVinci Wide Gamut Intermediate?
- Offset breaks the exposure response: the built-in offset makes the transfer function non-linear to exposure — printer lights no longer land on a clean stop grid.
- Middle gray too low for my taste: ~0.336 instead of 0.413 — closer to the Cineon convention (~0.435) that legacy tools and my habits expect.

### Why not ACEScct?
- Pure-log exposure response (good), but the toe is far too aggressive — extreme lift adjustments turn blacks muddy instead of smooth.
- AP1 is built around ACESwhite, requiring a CAT — one step too many for 90% of the projects I grade.
- AP1 is too narrow (gamut clipping), and its gamut angle shifts colors — skintones lean too yellow for my taste.

### Why not ACEScc?
- No toe at all: nothing smooths the blacks under extreme adjustment, the opposite failure of ACEScct.

## Documentation

- [OSD Working Color Space — White Paper](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md) — the full specification.
- [shared-dctl](https://codeberg.org/OSDanger/shared-dctl) — the DCTL collection, incl. OSD Transform v2.5.

___

## License

This repository is primarily a **documentation project**.

- **White paper, specification, documentation, images & LUT data** (`*.md`, `/docs`, `/img`, `*.cube`) — [CC BY-SA 4.0][cc-by-sa]
- **Code** (`.py`, DCTL, scripts, tooling) — [MIT][mit]

## Credits

**OSD Working Color Space (OSDwcs)** — developed by Olivier Séguin-Dang, a freelance colorist in Montréal.
Source: https://codeberg.org/OSDanger/osd-working-color-space

[cc-by-sa]: https://creativecommons.org/licenses/by-sa/4.0/
[cc-by-sa-shield]: https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg
[mit]: https://opensource.org/license/mit/
[mit-shield]: https://img.shields.io/badge/License-MIT-blue.svg
