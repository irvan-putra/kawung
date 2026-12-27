# Roadmap

kawung is a design tool being built. What is in this repository today is the measuring half:
tools that report facts about a mark, and the proof they were run on. This file is the state of
the build. The issues carry the detail; this page says what the first version is, in the order
the work has to happen, and what is deliberately left out of it. The research behind that scope
is at <https://vanipy.com/kaji/design-tool-jobs/>.

## What is built

- The measuring tools: `scripts/design.py` and `scripts/svgkit.py`. They draw and edit SVG on a
  512 grid with named layers, render a mark at 16, 32, 48 and 120 px from the vector, and report
  palette, contrast, size survival, silhouette and similarity against a reference.
- `SKILL.md`, the document for those tools, including the limit that matters most: they cannot
  tell you whether a mark is any good.
- The palette and the reference silhouette, and the proof: five real marks run through the tools,
  with the tools' own output and the reading of it in `proof/mini-pycon/`.

## The first version

One artboard per document, phone first, local only: no server, no account, no network. The order
below is the order the work has to happen in, because each step is what the next one draws on.

1. **Document model and local save.** A file holds one page, a page holds elements, and the
   document is JSON that is saved in the browser and can be imported and exported as a file.
   Every edit goes through one operation type, so undo and autosave read the same record.
   Issue #2.
2. **Canvas.** Pan, pinch zoom, select, move, scale and rotate, with snapping guides at a fixed 8
   screen pixels divided by the zoom. Drawn on Fabric.js 7 (MIT), which supplies the transforms,
   text objects and SVG in and out. Issue #3.
3. **Text.** Add and edit text through a DOM overlay rather than a caret drawn on the canvas, with
   wrapping and with family, size, weight, colour, alignment and line height. Issue
   #4.
4. **Images.** Upload or drop an image, place it, crop it to a frame, and fit it by covering or
   containing. Issue #5.
5. **Shapes.** Rectangle, ellipse and line, with fill, stroke and corner radius. Issue
   #6.
6. **Export.** PNG at 1x, 2x and 3x, PDF and SVG, at the artboard's exact pixel size and rendered
   from the same element model the screen draws. Issue #7.
7. **Templates.** A template is a document with named text and image slots; eight are authored for
   the first version, and a gallery starts a document from one. Issue #8.
8. **Brand kit.** One palette, two fonts and a logo, applied as the defaults for anything new.
   Issue #9.

## Deliberately not in the first version

- Real-time co-editing, accounts, teams and comments.
- Video and GIF export.
- AI generation and background removal.
- More than one page per document, and components or design tokens beyond the brand kit.
- Print bleed, crop marks and CMYK.
- A template marketplace, plugins, and version history past undo.

## After the first version

- **Resize.** Copy a design at another size with the elements kept and the layout fixed by hand.
  It is the hardest of the jobs this tool is for, and the first thing after the first version.
  Nothing built. Issue #10.
