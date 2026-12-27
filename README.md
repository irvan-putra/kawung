# kawung

A design tool being built. What is in this repository today is the measuring half of it: tools
that report facts about a mark, and the record of five real marks run through them.

There is no editor here. Nothing in this repository draws a picture for you or shows one on a
screen.

## What exists today

`scripts/design.py` is a command-line tool. It draws and edits SVG with named layers, renders a
mark at 16, 32, 48 and 120 px from the vector, and measures it:

| Check | What it reports | What it cannot tell you |
| --- | --- | --- |
| palette | every fill and stroke is a token from the project's palette file | whether the palette suits the project |
| contrast | WCAG ratio of each colour against the project's paper and ink | whether the mark reads |
| size survival | at 16/32/48/120: thinnest stroke in output px, share of the mark landing on a palette colour, separated regions, edge contrast | whether the mark reads at that size; it can say a 0.43 px stroke cannot be drawn at 16 px |
| silhouette | how many parts, how many enclosed holes, how much of its bounding square it fills | which shape is the better idea |
| similarity | silhouette overlap at the best of four rotations, Hu shape distance, tone distance, against a reference | whether it looks like anything else in the world that is not in the reference set |
| layers | named groups, and elements sitting in no group | whether the drawing is tidy |

Two checks fail a file, and both are facts rather than taste: a silhouette close enough to the
reference device to need permission, and a colour that is not a project token. Everything else is
a number to read beside the picture.

`SKILL.md` is the document that goes with the tools: what each command does, the drawing rules
that are worth keeping, and the limits, including the one that matters most — these tools cannot
tell you whether a mark is any good.

## What is not here

- **No editor yet.** There is no application, no interface and no file format of its own. The
  tools run in a terminal.
- **Built, not forked.** The editor is written for this project rather than forked from another
  one. `ROADMAP.md` holds the first version and what is deliberately left out of it.
- **No licence file.** Choosing one is open.

Nothing in this repository should be read as a product announcement. It is the measurable part,
committed so the measurements can be checked.

## The name

kawung is the name, and it was chosen with the collisions in hand rather than in ignorance of
them. There is an Indonesian legal and business research product at kawung.id, and there is a
batik puzzle game under the name too. Neither is a design tool. The name was checked, the
collisions were known, and the decision was to keep it.

## Running the tools

Needs `python3` with `pillow`, `numpy` and `cairosvg`:

    pip install cairosvg pillow numpy

Text renders through `google-chrome --headless` when a file contains `<text>`, because cairosvg
draws text with whatever font the system has rather than the one the SVG names. cairosvg
approximates filters, masks and some gradients, so a mark that relies on them should be looked at
in a browser too.

A mark on a 512 grid with named layers and palette roles, then measured:

    python3 scripts/design.py init --name mark --grid 512 --palette palette/mini-pycon-jakarta.json
    python3 scripts/design.py layers mark.svg
    python3 scripts/design.py sizes mark.svg --palette palette/mini-pycon-jakarta.json --out out/
    python3 scripts/design.py similar mark.svg --ref references/psf-python-two-snakes.svg
    python3 scripts/design.py check mark.svg --palette palette/mini-pycon-jakarta.json \
        --ref references/psf-python-two-snakes.svg

`python3 scripts/design.py --help` lists the rest: `roles`, `variant` (mono, inverse, one role
recoloured), and `report` for a whole set with the side-by-side sheet. Exit status is 1 when a
hard check fails. Size lines print `MEASURED` when they are facts only and `WARN` when a drawn
feature cannot exist at that size; neither is a judgement about the mark.

## The proof

`proof/mini-pycon/` is five real marks, drawn for the mini-PyCon Jakarta logo, run through the
tools. `report.md` and `report.json` are the tools' own output, `sheet.png` is the rendered sheet,
and `findings.md` is the reading of those numbers.

What it found: no mark fails the similarity check or the palette and contrast check; all five lose
drawn features at 16 px, because each has a stroke between 0.43 and 0.53 px at that size and none
was drawn with a hand-tuned small version; and nothing in the measurements says which mark is
right. The closest to the reference device was 0.692 silhouette overlap against a 0.85 copy line,
so the shapes are not the same shape.

That last part is the point of keeping the proof in the repository rather than a claim in the
README: the tools said a great deal and could not choose.

## Layout

- `ROADMAP.md` — the first version, its order, and what is deliberately not in it.
- `SKILL.md` — the document for the tools: commands, drawing rules, limits.
- `scripts/design.py` — the commands.
- `scripts/svgkit.py` — rendering, silhouette masks, Hu moments, colour distance, contrast.
- `palette/mini-pycon-jakarta.json` — the palette and face the mini-PyCon site uses.
- `references/psf-python-two-snakes.svg` — the Python logo device, for the similarity check only.
- `references/README.md` — where it came from, and why it is here and never shipped.
- `proof/mini-pycon/` — the five marks, the reports and the findings.
- `proof/calib/` — the control shapes the similarity thresholds were set against.

## What these tools cannot do

They cannot tell you whether a mark is any good, and no longer checklist closes that gap. In the
mini-PyCon work, eight first-round marks were drawn and all eight were rejected; five second-round
marks were then drawn to every rule that could be written down, and a person still had to choose
between them. Reading a green tick here as "this mark is good" is the mistake the document at
`SKILL.md` opens by warning about.

---

Built with AI assistance (Instinct and others). Not everything has been reviewed by Irvan.
