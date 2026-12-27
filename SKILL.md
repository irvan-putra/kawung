---
name: design
description: Measure a mark or a layout instead of guessing at it. Draw and edit SVG with named layers, render at 16, 32, 48 and 120 from the vector, and report what the numbers say: palette conformance, contrast, what is left of the drawing at each size, silhouette parts, and how close the silhouette is to a reference such as the Python logo. Use when drawing or judging a logo, icon, favicon or layout for a project. It measures; it does not judge taste.
---

# Design: what these tools can and cannot tell you

## Read this first

These tools report facts about a file. They cannot tell you whether a mark is any good.

That is not a gap to be closed with a longer checklist. The mini-PyCon logo is the worked
example ([page](https://vanipy.com/kaji/mini-pycon-logo/)): eight first-round marks were drawn and
all eight were rejected; five second-round marks were then drawn to every rule the page could
write down, and a person still had to choose between them. Rules caught nothing. What was
missing was a sense of style, and it does not live in this file.

So use this to stop being wrong about facts, and never as a substitute for looking at the
picture. If you catch yourself reading a green tick here as "this mark is good", stop.

## What it measures

| Check | What it reports | What it cannot tell you |
| --- | --- | --- |
| palette | every fill and stroke is a token from the project's palette file | whether the palette suits the project |
| contrast | WCAG ratio of each colour against the project's paper and ink | whether the mark reads |
| size survival | at 16/32/48/120: thinnest stroke in output px, share of the mark landing on a palette colour, separated regions, edge contrast | whether the mark reads at that size. It can say a 0.43 px stroke cannot be drawn at 16 px |
| silhouette | how many parts, how many enclosed holes, how much of its bounding square it fills | which shape is the better idea |
| similarity | silhouette overlap at the best of four rotations, Hu shape distance, tone distance, per reference | whether it looks like anything else in the world that is not in the reference set |
| layers | named groups, and elements sitting in no group | whether the drawing is tidy |

## The two hard limits

Only two things fail, and both are facts rather than taste.

1. **Similarity to a reference.** Silhouette overlap at or above 0.85 is that silhouette; at or
   above 0.60 together with a Hu distance under 4.0 is the same shape grammar. Both fail. The
   reference set ships with the PSF two-snakes device, because a mark close to it needs the PSF
   Trademark Working Group's permission, and the rule here is to stay clear of needing that
   permission at all rather than to ask for it. This is licensing, not aesthetics.
2. **Off-palette colour.** A colour that is not a project token fails. A mark in colours the
   project does not use costs a redesign, which is the second cost the mini-PyCon page names.

Everything else is a number to read and a picture to look at.

## Using it

    # a mark on a 512 grid with named layers and palette roles
    python3 scripts/design.py init --name mark --grid 512 --palette palette/mini-pycon-jakarta.json

    # which layers exist, and what is loose
    python3 scripts/design.py layers mark.svg

    # write data-role attributes from the palette, so a variant is an edit and not a redraw
    python3 scripts/design.py roles mark.svg --palette palette/mini-pycon-jakarta.json

    # mono, inverse, or one role recoloured - same geometry, new file
    python3 scripts/design.py variant mark.svg --to mono --palette palette/mini-pycon-jakarta.json
    python3 scripts/design.py variant mark.svg --map green=#ffcd28 --palette palette/mini-pycon-jakarta.json

    # every size, rendered from the vector, plus the side-by-side sheet
    python3 scripts/design.py sizes mark.svg --palette palette/mini-pycon-jakarta.json --out out/

    # how close is it to the device
    python3 scripts/design.py similar mark.svg --ref references/psf-python-two-snakes.svg

    # everything, and the report a person reads
    python3 scripts/design.py check mark.svg --palette palette/mini-pycon-jakarta.json --ref references/psf-python-two-snakes.svg
    python3 scripts/design.py report *.svg --palette palette/mini-pycon-jakarta.json --ref references/psf-python-two-snakes.svg --out out/

Exit status is 1 when a hard check fails. `size-*` lines print `MEASURED` when they are facts
only and `WARN` when a drawn feature cannot exist at that size; neither is a judgement about the
mark.

## Drawing rules that are still worth keeping

They are not taste either, they are things that go wrong in files:

- One file per mark, SVG only, geometry on a fixed grid, every element inside a named `<g id>`.
  A variant is an edit to that file, never a second drawing that drifts from the first.
- Colour comes from the palette file, never typed into a shape. The project's palette is the one
  thing a mark must arrive in.
- Draw the 16 px version before the 512: a stroke thinner than one pixel at a size is not drawn
  at that size, and no amount of detail at 512 brings it back.
- Keep a one-colour version from the start. It is the version that goes on fabric, stamps and a
  dark footer, and the one that shows whether the shape survives without colour.
- No embedded raster, no text converted to paths that cannot be edited later, and no filters:
  they do not survive most renderers.

## Setup and limits

Needs `python3` with `pillow`, `numpy` and `cairosvg` (`pip install cairosvg pillow numpy`).
Text renders through `google-chrome --headless` when the file contains `<text>`, because cairosvg
draws text with whatever font the system has rather than the one the SVG names; the `typeface`
check warns when the project's face is not installed. cairosvg approximates filters, masks and
some gradients, so a mark that relies on them should be checked in a browser too. Raster
references are accepted and measured at their own resolution, so an SVG reference is better.

## Files

- `scripts/design.py` - the commands above.
- `scripts/svgkit.py` - rendering, silhouette masks, Hu moments, colour distance, contrast.
- `palette/mini-pycon-jakarta.json` - the palette and face the mini-PyCon site already uses.
- `references/psf-python-two-snakes.svg` - the PSF device, for the similarity check only.
- `proof/mini-pycon/` - the five second-round marks run through the tools: `report.md`,
  `report.json`, `sheet.png`, and `findings.md` written by hand from those numbers.
