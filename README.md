<div align="center">

<img src="img/readme/osdwcs-logo01-banner01.png" alt="OSDwcs" width="100%">

# OSD Working Color Space
___

**A scene-referred working color space built for legacy color grading tools.**<br>
Eight printer-light points to the stop · middle gray at 0.413 · legacy tools on a color-managed pipeline.

[![CC BY-SA 4.0][cc-by-sa-shield]][cc-by-sa] [![MIT][mit-shield]][mit]

[**OSDwcs White paper**](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md) · [**Technical LUTs and DCTLs**](tools/dctls_idt) · [**More creative DCTLs and tools**](https://github.com/OSDanger/shared-dctl)

</div>

> [!NOTE]
> **This is a passion project.** I use this color space daily in my work. But it is not a standard, and it does not aim to replace DaVinci Wide Gamut, ACEScct or any other industry reference. I publish it in case it is useful to someone else. Feel free to try it out.
>
> It is a working space: grade inside it, then convert back out. It is not an intermediate format. Handing OSDwcs-encoded images to someone else means a bounded container, and a bounded container clips past unity. A linear EXR handoff is a different question, and one I have not looked at. See **[Still to explore](#still-to-explore)**.

## What it is

Two components, one goal: legacy grading tools (lift/gamma/gain/offset, printer lights) that behave predictably inside a modern, color-managed pipeline.

| Component | What it does |
|---|---|
| **OSD Log8P413** | A logarithmic transfer function where the Offset control tracks real photometric exposure, and **eight printer-light points correspond exactly to one stop** of exposure. The step is a constant 60 code values per stop, down to −5 stops under middle gray; the linear toe only kicks in at the noise floor, to smooth out the black point. |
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

   Resolve has no way to declare a custom working space, so the timeline has to borrow an existing one. DWG is the closest wide gamut to OSDwg, and ACEScct the closest transfer function to Log8P413. Tools that use the timeline color space to adapt the node output, the Color Warper among them, stay usable that way. If Resolve ever allowed custom timeline color spaces, this step would be adjusted to fit the OSDwcs workflow better.
3. Grade.
   Legacy video/log-based tools behave as expected, middle gray sits at **0.413**, near the Cineon convention they were designed around.
   Printer lights land on a clean stop grid: **8 printer-light points = 1 stop**.
4. Convert back to your delivery color space for output.

### Conversion assets

- **IDT DCTLs**: input device transforms, one color space to the other, in [`tools/dctls_idt`](tools/dctls_idt).
- **OSD Transform DCTLs**: work like the Color Space Transform OFX in Resolve, in [shared-dctl](https://github.com/OSDanger/shared-dctl).

---

## Design rationale

These are my personal preferences, not a critique.

### What I was aiming for

The targets I set when the space was first designed, and where they landed. Each one is expanded in the [design notes](docs/OSD%20Working%20Color%20Space%20-%20Design%20Notes.md).

| Target | Outcome |
| --- | --- |
| Linear exposure response with printer lights and offset | Met |
| One stop equal to a round number of printer-light points | Met, at exactly 8 |
| A whole number of code values per stop | Met, 60 in 10-bit |
| An exposure response more linear than ACEScct | Met |
| Around 17 to 18 stops of total range | Partly, 15 stops in the log section |
| Middle gray at 0.435 | Close, 0.413 |

For the gamut: D65 white, and full containment of ARRI Wide Gamut 3 and 4, Sony S-Gamut3.Cine, ACES AP1, Rec.2020, Rec.709 and P3. Memory colours and high-chroma sources like neon were the point of the design, but I never assessed them formally. Skintones do not lean yellow the way ACES AP1 does, and real-world grades have held up.

### Why not DaVinci Wide Gamut Intermediate?

|  | DWG | OSDwcs |
| --- | --- | --- |
| Code values per stop | ~72 at middle gray, ~75 in the highlights | 60, flat across the log segment |
| One printer-light point | 1/9.6 stop at middle gray, 1/10 at the top | 1/8 stop |
| Top of encoding | +9.12 stops over middle gray | +10.01 stops |
| Shadows | goes deeper than OSDwcs | −5 stops, then a halving toe |
| Middle gray | 0.336 (code 344) | 0.413 (code 422) |

The offset grid is the real problem. A stop costs a different number of code values depending on where you are, so a fixed offset never lands on a clean step. OSDwcs holds 60 code values and 8 points per stop, everywhere in its log segment, down to −5 stops under middle gray.

The other two are trade-offs rather than faults. DWG reaches the top of its encoding at +9.12 stops against +10.01, and it does go deeper in the shadows, so the total log range is close; what differs is where that range sits, and the tools I use live above middle gray. The middle gray position is a matter of habit: 0.336 sits well under the ~0.435 the Cineon convention uses, which is what legacy tools and my habits expect.

### Why not ACEScct?

- Pure-log exposure response, which is good, but the toe is too aggressive. Extreme offset adjustments turn blacks muddy or too harsh instead of smooth.
- AP1 is built around ACESwhite, which needs a CAT. That is one step too many for 90% of the projects I grade.
- AP1 is too narrow, so it clips, and its gamut angle shifts colors. Skintones lean too yellow for my taste.

### Why not ACEScc?

- No toe at all, so nothing smooths the blacks under an extreme adjustment. It is the opposite failure of ACEScct.
- Same problems with the AP1 gamut.

Taken together, OSDwcs sits between the two ACES log curves: ACEScct's pure-log exposure response, with a toe that only starts 5 stops under middle gray, and a gamut wider than AP1, closer in feel to DaVinci Wide Gamut. D65 white, so no CAT in a Rec.709 or P3 pipeline.

## Still to explore

- **OSDwcs as an intermediate format.** Rendering out OSDwcs-encoded images for someone else, the way a camera log such as LogC3 / LogC4 is used. Written to a bounded container like ProRes, everything past unity clips. A linear EXR handoff, with the log converted back to linear like ACES2065-1, will behave differently. I have not tried either.
- **High-EI footage through a clipping format.** The ARRI ALEXA 35 at a high exposure index can push scene highlights above 1.0. Any format that clips at 1.0, ProRes for instance, will cut them. I have not tested this with linear EXR yet.
- **OCIO.** A config should be possible, but nothing has been written yet.

## Documentation

The [white paper](docs/OSD%20Working%20Color%20Space%20-%20White%20Paper.md) has the full specification, and the [design notes](docs/OSD%20Working%20Color%20Space%20-%20Design%20Notes.md) record what I set out to achieve and how OSDwcs measures against the working spaces I did not use. The [log curve comparison](docs/Log%20Curves%20-%20Encoding%20Comparison.md) puts OSD Log8P413 next to the two ACES curves, DaVinci Intermediate and thirteen camera logs. The [shared-dctl](https://github.com/OSDanger/shared-dctl) repository holds the DCTL collection, including OSD Transform v2.5. Earlier drafts are kept in [`docs/archive`](docs/archive).

### Repository layout

| Path | Contents |
| --- | --- |
| `tools/dctls_idt/` | IDT DCTLs, split into `to_osdwcs/` and `from_osdwcs/`. |
| `tools/luts/` | LUTs, same idea. |
| `tools/ocio/` | OCIO configs, same idea. |
| `docs/` | The white paper, the design notes, and the reference notes. |
| `derivations/` | Python. The arithmetic behind every constant, and the verification script for every published figure. |
| `plots/` | Python. Generates the figures used in `docs/` and `img/`. |
| `img/` | The figures themselves. |

`tools/` holds everything DaVinci Resolve loads. The Python under `derivations/` and `plots/` is calculation and plotting code, not grading tooling.

___

## License

This repository is primarily a documentation project.

- The white paper, specification, documentation, images and LUT data (`*.md`, `/docs`, `/img`, `*.cube`) are under [CC BY-SA 4.0][cc-by-sa].
- Code (`.py`, DCTL, scripts, tooling) is under [MIT][mit].

## Credits

OSD Working Color Space (OSDwcs) was developed by Olivier Séguin-Dang, a freelance colorist in Montréal. Work on it started in November 2024; an earlier log transfer function was explored in 2022-2023.
Source: https://github.com/OSDanger/osd-working-color-space

[cc-by-sa]: https://creativecommons.org/licenses/by-sa/4.0/
[cc-by-sa-shield]: https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg
[mit]: https://opensource.org/license/mit/
[mit-shield]: https://img.shields.io/badge/License-MIT-blue.svg
