# The five second-round mini-PyCon marks, measured

Source drawings: <https://vanipy.com/kaji/mini-pycon-logo/> - the `<symbol>` marks `mark-a` to
`mark-e` extracted from that page into `marks/*.svg`, unaltered. Palette
`palette/mini-pycon-jakarta.json`, reference `references/psf-python-two-snakes.svg`. Raw output:
`report.md`, `report.json`, `sheet.png`.

## The short answer

- **No mark fails the similarity check.** The closest is the tile at 0.692 silhouette overlap
  against a 0.85 copy line, with a Hu distance of 11.2, so the shapes are not the same shape.
- **No mark fails the palette or contrast check.** All five use only the site's four colours, and
  each one clears at least one of the two surfaces.
- **All five lose drawn features at 16 px.** Every one has a stroke between 0.43 and 0.53 px at
  that size and two or three filled details under 1.5 px. That is a fact about the files, not a
  verdict on the marks: all five are drawn at 120 and none has a hand-tuned 16 px version, which
  is what the page itself says a designer will have to draw.
- **Nothing here says which mark is right.** The measurements cannot rank them, and they do not.

## Per mark

| Mark | Similarity | 16 px: thinnest stroke / palette share / regions | 32 px: thinnest stroke | Parts | Holes | Bounding-square fill |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Mask on a rising body | 0.367, Hu 8.25 - clear | 0.53 px / 58% / 3 | 1.07 px, clear | 1 | 0 | 51% |
| 2. Monas crowned by the mask | 0.393 (best at 180 deg), Hu 8.62 - clear | 0.45 px / 38% / 6 | 0.91 px, sub-pixel | 1 | 0 | 48% |
| 3. One batik tile | 0.692, Hu 11.25 - **warn**, nearest of the five | 0.43 px / 71% / 3 | 0.85 px, sub-pixel | 1 | 4 | 52% |
| 4. The lockup line | 0.437 (best at 90 deg), Hu 7.08 - clear | 0.48 px / 55% / 4 | 0.96 px, sub-pixel | 3 | 0 | 47% |
| 5. Solid silhouette | 0.353 (best at 90 deg), Hu 11.50 - clear | 0.53 px / 47% / 3 | 1.07 px, clear | 1 | 0 | 54% |

Reading the columns: "palette share" is how much of the mark still lands on a palette colour
rather than on a blend between two, at 16 px; "regions" counts separated areas of palette colour
still big enough to be seen; "bounding-square fill" is how much of its own bounding square the
silhouette occupies, and 85% or more would read as a square, which is the device's shape. None of
the five is close.

## Where the numbers agree with the page, and where they stop

The page says the tile is the closest of the five to the device, and the numbers say the same:
0.692, the only one above the warn line, and the only one whose silhouette closes a loop (4
enclosed holes against 0 for the others). The page says the tile and the solid silhouette are the
two that survive 16 px, and the numbers agree that those two keep the most: the tile keeps 71% of
its pixels on a palette colour and the solid mark has the highest edge contrast at every size
(79 of 255 at 16, against 48-59 for the rest).

What the numbers cannot do is choose. Mark 2 keeps six separated regions at 16 px, more than any
other, and still 62% of its pixels are blend, so the count says nothing about whether the face
reads. That question was answered on the page by a person looking at the sheet, and it is the
question a model with some sense of style would have to answer, which is the gap noted on the
roadmap of the model project this came out of.

## Two things a person should still look at

- **Mark 5 on an ink background.** It is an ink silhouette, so on `#062b20` it disappears at every
  size; the contrast check passes it because it clears paper. The sheet shows it in the lower row.
  `design.py variant --to inverse` is how that gets fixed, and it is a second drawing to keep in
  step, not a checkbox.
- **Mark 4 at 16 px.** It is three separate parts, and at 16 px the flame and the head become the
  only things left. That is what a lockup does at favicon size, and it is a reason to keep a
  square mark for the tab rather than to redraw the lockup.
