# OSD Working Color Space

[![CC BY-SA 4.0][cc-by-sa-shield]][cc-by-sa]

**OSD Working Color Space**, also known as **OSDwcs**, is a scene-referred working color space designed to facilitate the use of **legacy color grading tools** within a modern color-managed workflow.

It is not intended to replace DaVinci Wide Gamut, ACES or other existing industry standards.
It is a personal working color space, and passion project, designed around a specific grading philosophy and workflow.

**OSDwcs** consists of two primary components:
1. **OSD Log8P413**: A logarithmic transfer function where **eight printer-light points** correspond precisely to **one stop** of exposure.
2. **OSD Wide Gamut**: A working color gamut optimized to encompass industry-standard production gamuts without introducing excessive volume.

Full white paper available here: [OSD Working Color Space - White Paper.md](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md)

## Who it's for

| You are… | Why OSDwcs |
| --- | --- |
| **A colorist on legacy tools** | You grade with printer lights, lift/gamma/gain and film-style offsets, and want them to land on a clean, predictable stop grid. |
| **Working in a color-managed pipeline** | You need a scene-referred working space that plugs into DaVinci Resolve's Color Management (RCM / ACES) without fighting it. |
| **Curious about the design** | You want a working space built around exposure first — transfer function, gamut and full rationale are in the white paper. |

## Usage

Use OSDwcs as the timeline (*working*) color space while grading, and convert back out for delivery.

*Camera Native* → **OSDwcs** *(working color space — grade here)* → *Delivery color space*

### In DaVinci Resolve

1. Convert camera originals to OSDwcs via a LUT or a Transform nodes - see **Conversion assets** below.
2. *(Optional)* Set the timeline color space to **DWG / ACEScct**.
   <!-- TODO: add a screenshot of the Color Management settings (img/readme/usage-cst.png) -->
3. Grade. Printer lights land on a clean stop grid:
   **8 printer-light points = 1 stop**.
   Legacy log-based tools behave as expected, middle gray sits at **0.413** — near the Cineon convention they were designed around.
4. Convert back to your delivery color space for output.

### Conversion assets

- IDT DCTLs : input device transform to convert one color space to the other, see [dctls](luts/dctls)
- OSD Transform DCTLs : works similarly to the Color Space Transform OFX in Resolve, see [shared-dctl](https://codeberg.org/OSDanger/shared-dctl)


## Design rationale

### Why not DaVinci Wide Gamut Intermediate?
- Offset breaks the exposure response: the built-in offset makes the transfer function non-linear to exposure — printer lights no longer land on a clean stop grid.
- Middle gray too low for my taste: ~0.336 instead of 0.413 — closer to the Cineon convention (~0.435) that legacy tools and my habits expect.

### Why not ACEScct?
- Pure-log exposure response (good), but the toe is far too aggressive — extreme lift adjustments turn blacks muddy instead of smooth.
- AP1 is built around ACESwhite, requiring a CAT — one step too many for 90% of the projects I grade.
- AP1 is too narrow (gamut clipping), and its gamut angle shifts colors — skintones lean too yellow for my taste.

### Why not ACEScc?
- No toe at all: nothing smooths the blacks under extreme adjustment, the opposite failure of ACEScct.

___

## Documentation

- [OSD Working Color Space - White Paper.md](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md)
- [shared-dctl](https://codeberg.org/OSDanger/shared-dctl) — DCTL collection, incl. OSD Transform v2.5

___

## License

This repository is primarily a **documentation project**.

- **White paper, specification, documentation, images & LUT data** (`*.md`, `/docs`, `/img`, `*.cube`) — [CC BY-SA 4.0][cc-by-sa]
- **Code** (`.py`, DCTL, scripts, tooling) — [MIT][mit]

[![CC BY-SA 4.0][cc-by-sa-shield]][cc-by-sa] [![MIT][mit-shield]][mit]

___

## Credits

**OSD Working Color Space (OSDwcs)**
Developed by Olivier Séguin-Dang
Source: https://codeberg.org/OSDanger/osd-working-color-space

[cc-by-sa]: https://creativecommons.org/licenses/by-sa/4.0/
[cc-by-sa-shield]: https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg
[mit]: https://opensource.org/license/mit/
[mit-shield]: https://img.shields.io/badge/License-MIT-blue.svg
