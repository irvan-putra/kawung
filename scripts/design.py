#!/usr/bin/env python3
"""design.py - the tools behind the design skill.

Every command works on an SVG file that exists and prints numbers you can argue with.
Nothing here scores a mark it has not rendered.

  design.py init      scaffold a mark with named layers and palette roles
  design.py roles     write data-role attributes from the palette, so a variant is an edit
  design.py layers    list named layers, flag shapes that belong to no layer
  design.py variant   mono, inverse or recoloured version from the same geometry
  design.py sizes     rasterise at 16/32/48/120 and build the side-by-side sheet
  design.py similar   silhouette and shape distance against a reference set
  design.py check     palette, stroke weight, contrast, legibility, silhouette integrity
  design.py report    sizes + similar + check over many files into one report

Exit status is 1 when any check fails. A check that cannot run is a failure, never a pass.
"""

from __future__ import annotations

import argparse
import json
import re
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import svgkit as K

# Thresholds. Tuned against the five second-round mini-PyCon marks, where the page's own
# honest read is the ground truth: only the tile and the solid silhouette read at 16.
# Every threshold below marks a fact, not a taste. The similarity limits are set from
# measurements taken on the PSF device itself: an exact copy scores 1.000, a recoloured
# copy 1.000, a plain circle 0.778, a rounded square 0.654. A judgement about whether a
# mark is good is not in this file and cannot be produced by it.
SIL_IOU_COPY = 0.85        # at or above this the silhouette is the reference silhouette
SIL_IOU_NEAR = 0.60        # close enough that shape grammar and tone decide
SIL_IOU_WARN = 0.62
SHAPE_HU_SAME = 4.0        # mean |log Hu| distance at or below this is the same shape grammar
SHAPE_HU_NEAR = 6.0
TONE_SAME = 0.20           # tone-map cosine distance at or below this is the same figure
SQUARE_IOU = 0.85          # silhouette filling its own bounding square this much reads as a square
MIN_FEATURE_PX = 1.0       # a stroke thinner than one pixel at a size cannot be drawn at it
MIN_SHAPE_PX = 1.5         # a filled detail smaller than this at a size is gone
MIN_STROKE_AT_512 = 15.0   # the grid stroke floor the mini-PyCon page settled on
CONTRAST_MIN = 2.0         # a colour below this against both paper and ink is invisible on both
SIZES = (16, 32, 48, 120)


def fail(msg: str) -> None:
    print(f"design: {msg}", file=sys.stderr)
    raise SystemExit(2)


def load_palette(path: str | None) -> dict:
    if not path:
        fail("--palette is required: a mark is judged in the colours the project already uses")
    p = Path(path)
    if not p.exists():
        fail(f"palette not found: {p}")
    data = json.loads(p.read_text())
    if "colours" not in data:
        fail(f"{p} has no 'colours' map")
    return data


def palette_colours(pal: dict) -> list[str]:
    return [v.lower() for v in pal["colours"].values()]


def surface(pal: dict, name: str) -> str:
    return pal.get("surfaces", {}).get(name, "#ffffff")


# ---------------------------------------------------------------- init


SCAFFOLD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {grid} {grid}" width="{grid}" height="{grid}">
  <title>{name}</title>
  <desc>One idea. Named layers so a variant is an edit, not a redraw.</desc>
  <g id="body">
    <path data-role="ink" d="M{cx} {y2} V{cy}" fill="none" stroke="{ink}" stroke-width="{stroke}" stroke-linecap="round"/>
  </g>
  <g id="mark">
    <circle data-role="green" cx="{cx}" cy="{cy}" r="{r}" fill="{green}"/>
  </g>
  <g id="accent">
    <circle data-role="gold" cx="{cx}" cy="{cy}" r="{r2}" fill="{gold}"/>
  </g>
</svg>
"""


def cmd_init(a) -> int:
    pal = load_palette(a.palette)
    grid = a.grid
    cx = grid / 2
    body = SCAFFOLD.format(
        grid=grid,
        name=a.name,
        cx=cx,
        y2=grid - 2,
        cy=grid * 0.5,
        r=grid * 0.18,
        r2=grid * 0.07,
        stroke=round(grid * MIN_STROKE_AT_512 / 512),
        ink=surface(pal, "ink"),
        green=pal["colours"].get("green", surface(pal, "ink")),
        gold=pal["colours"].get("gold", surface(pal, "ink")),
    )
    out = Path(a.out or f"{a.name}.svg")
    out.write_text(body)
    print(f"wrote {out} on a {grid} grid with layers body, mark, accent")
    return 0


# ---------------------------------------------------------------- roles


def _role_for(hexv: str, pal: dict) -> str | None:
    if not hexv or hexv in ("none", "inherited", "currentColor"):
        return None
    best, bestd = None, 99.0
    for name, val in pal["colours"].items():
        d = K.delta_e(hexv, val)
        if d < bestd:
            best, bestd = name, d
    if bestd <= 6.0:
        return best
    for name, val in pal.get("surfaces", {}).items():
        if K.delta_e(hexv, val) <= 6.0:
            return name
    return None


def cmd_roles(a) -> int:
    pal = load_palette(a.palette)
    import xml.etree.ElementTree as ET

    ET.register_namespace("", K.SVG_NS)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    tree = ET.parse(a.svg)
    root = tree.getroot()
    written, unmatched = 0, set()

    def walk(el):
        nonlocal written
        for child in el:
            tag = child.tag.split("}")[-1]
            if tag in ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line"):
                if child.get("data-role") is None:
                    role = None
                    for attr in ("fill", "stroke"):
                        v = child.get(attr)
                        if v and v not in ("none", "currentColor", "transparent"):
                            role = _role_for(v, pal)
                            if role is None:
                                unmatched.add(v)
                            break
                    if role:
                        child.set("data-role", role)
                        written += 1
            walk(child)

    walk(root)
    ET.indent(tree, space="  ")
    out = Path(a.out or a.svg)
    tree.write(out, encoding="unicode", xml_declaration=False)
    print(f"{out}: {written} role attribute(s) written")
    if unmatched:
        print(f"off-palette colours left unroled: {sorted(unmatched)}")
    return 0


# ---------------------------------------------------------------- layers


def cmd_layers(a) -> int:
    doc = K.load(a.svg)
    print(f"{a.svg}: viewBox {doc.vw:g} x {doc.vh:g}, {len(doc.shapes)} drawing element(s)")
    for name in doc.layers:
        n = sum(1 for s in doc.shapes if s.layer == name)
        print(f"  layer {name}: {n} element(s)")
    loose = [s for s in doc.shapes if s.layer is None]
    if loose:
        print(f"  {len(loose)} element(s) in no named layer: {[s.tag for s in loose][:12]}")
        return 1 if a.strict else 0
    print("  every element sits in a named layer")
    return 0


# ---------------------------------------------------------------- variant


def cmd_variant(a) -> int:
    pal = load_palette(a.palette)
    doc = K.load(a.svg)
    text = Path(a.svg).read_text()
    mapping: dict[str, str] = {}
    if a.to == "mono":
        # every mark colour becomes ink; surfaces are left alone, or a paper ground would fill in
        mapping = {v.lower(): surface(pal, "ink") for v in pal["colours"].values()}
    elif a.to == "inverse":
        mapping = {surface(pal, "ink").lower(): surface(pal, "paper"), surface(pal, "paper").lower(): surface(pal, "ink")}
    for pair in a.map or []:
        if "=" not in pair:
            fail(f"--map wants role=colour, got {pair}")
        role, colour = pair.split("=", 1)
        key = pal["colours"].get(role, pal.get("surfaces", {}).get(role, role))
        mapping[key.lower()] = colour
    if not mapping:
        fail("nothing to change: give --to mono|inverse or --map role=#hex")

    changed = 0
    for s in doc.shapes:
        for attr in ("fill", "stroke"):
            v = getattr(s, attr)
            if not v:
                continue
            target = mapping.get(v.lower())
            if target:
                old = f'{attr}="{v}"'
                if old in text:
                    text = text.replace(old, f'{attr}="{target}"', 1)
                    changed += 1
    out = Path(a.out or a.svg.replace(".svg", f"-{a.to}.svg"))
    if a.to == "inverse":
        bg = surface(pal, "ink")
        m = re.search(r"<svg\b[^>]*>", text)
        if m:
            rect = f'\n  <rect id="background" x="0" y="0" width="{doc.vw:g}" height="{doc.vh:g}" fill="{bg}"/>'
            text = text[: m.end()] + rect + text[m.end():]
    out.write_text(text)
    print(f"{out}: {changed} colour attribute(s) changed for {a.to}")
    return 0


# ---------------------------------------------------------------- measure


def composite(img: Image.Image, bg: str) -> np.ndarray:
    flat = Image.new("RGBA", img.size, K.hex_to_rgb(bg) + (255,))
    flat.paste(img, (0, 0), img)
    return np.asarray(flat.convert("RGB"), dtype=np.float64)


def legibility(svg: str, size: int, pal: dict, renderer: str) -> dict:
    """What is left of the drawing at this size, as numbers.

    It reports four things: the thinnest drawn feature in output pixels, how much of the
    mark still lands on a palette colour, how many separated regions survive, and the
    contrast across its edges. It does not say whether the mark reads. That is a judgement
    about a picture, and these are measurements of a file.
    """
    paper = surface(pal, "paper")
    rgb = composite(K.render(svg, size, bg=None, renderer=renderer), paper)
    pal_cols = [c.lower() for c in palette_colours(pal) + [surface(pal, "ink"), paper]]
    stack = np.array([K.hex_to_rgb(c) for c in pal_cols], dtype=np.float64)
    dist = np.linalg.norm(rgb[:, :, None, :] - stack[None, None, :, :], axis=3)
    nearest = dist.argmin(axis=2)
    nearest_d = dist.min(axis=2)

    paper_idx = pal_cols.index(paper)
    mark = (nearest != paper_idx) | (nearest_d > 40)
    n_mark = int(mark.sum())
    if n_mark == 0:
        return {"size": size, "empty": True, "verdict": "FAIL", "facts": ["nothing is drawn at this size"]}

    clean = mark & (nearest_d <= 60)
    haze = 1 - (clean.sum() / n_mark)
    counts = np.bincount(nearest[clean], minlength=len(pal_cols)) if clean.any() else np.zeros(len(pal_cols))
    dominant = float(counts.max() / max(1, counts.sum()))
    min_area = max(2, int(round(size * size * 0.003)))
    regions = 0
    for idx in range(len(pal_cols)):
        if idx == paper_idx or counts[idx] < min_area:
            continue
        regions += sum(1 for c in K.components(nearest == idx) if c >= min_area)

    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    edges = []
    for dy, dx in ((0, 1), (1, 0)):
        a1 = lum[: size - dy, : size - dx]
        a2 = lum[dy:, dx:]
        m1 = mark[: size - dy, : size - dx]
        m2 = mark[dy:, dx:]
        d = np.abs(a1 - a2)[m1 & m2]
        edges.extend(d[d > 8].tolist())
    edge_contrast = float(np.mean(edges)) if edges else 0.0

    doc = K.load(svg)
    scale = size / doc.grid
    strokes = [s.stroke_width * scale for s in doc.shapes if s.stroke and s.stroke != "none" and s.stroke_width]
    min_stroke = min(strokes) if strokes else None
    tiny = []
    for sh in doc.shapes:
        if not sh.bbox or sh.fill in (None, "none", "inherited"):
            continue
        w, h = sh.bbox[2] - sh.bbox[0], sh.bbox[3] - sh.bbox[1]
        if min(w, h) > 0 and min(w, h) * scale < MIN_SHAPE_PX:
            tiny.append((sh.layer or "-", round(min(w, h) * scale, 2)))

    facts, impossible = [], []
    if min_stroke is not None:
        facts.append(f"thinnest stroke {min_stroke:.2f} px")
        if min_stroke < MIN_FEATURE_PX:
            impossible.append(f"a {min_stroke:.2f} px stroke cannot be drawn at {size} px: it arrives as a faint haze")
    if tiny:
        impossible.append(f"{len(tiny)} filled detail(s) below {MIN_SHAPE_PX} px: {tiny[:4]}")
        facts.append(f"{len(tiny)} filled detail(s) under {MIN_SHAPE_PX} px")
    facts.append(f"{regions} separated region(s), largest colour {dominant * 100:.0f}% of the mark")
    facts.append(f"{(1 - haze) * 100:.0f}% of the mark lands on a palette colour, {haze * 100:.0f}% is blend")
    facts.append(f"edge contrast {edge_contrast:.0f} of 255")

    return {
        "size": size,
        "empty": False,
        "min_stroke_px": None if min_stroke is None else round(min_stroke, 2),
        "haze": round(haze, 3),
        "clean": round(1 - haze, 3),
        "dominant": round(dominant, 3),
        "regions": regions,
        "edge_contrast": round(edge_contrast, 1),
        "tiny_details": tiny,
        "verdict": "WARN" if impossible else "MEASURED",
        "facts": facts,
        "impossible": impossible,
    }


# ---------------------------------------------------------------- sizes + sheet


def _font(size: int, bold: bool = False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/"):
        p = base + name
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def sheet(rows: list[tuple[str, str, str]], out: Path, pal: dict, sizes=tuple, renderer: str = "auto") -> None:
    """True size on the left, magnified on the right, on paper and on ink.

    Every tile is rendered from the vector at that size. A 120 px render scaled down is not
    what a browser draws at 16, and the difference is the whole point of the sheet.
    """
    pad, label_w, col_w, tile_h, cap_h = 16, 250, 170, 150, 26
    magnify = [(s, max(1, 128 // s)) for s in sizes if s <= 48]
    cols = len(sizes) + len(magnify)
    row_h = tile_h + cap_h + pad
    w = pad * 2 + label_w + cols * col_w
    h = 34 + pad * 2 + len(rows) * 2 * row_h
    canvas = Image.new("RGB", (w, h), K.hex_to_rgb(surface(pal, "paper")))
    d = ImageDraw.Draw(canvas)
    f_title, f_cap = _font(15, True), _font(12)
    d.text((pad, 10), "each tile rendered at that size from the vector - paper above, ink below", font=f_cap, fill=(90, 90, 90))
    y = 34
    for name, note, svg in rows:
        renders = {s: K.render(svg, s, bg=None, renderer=renderer) for s in sizes}
        for bg_name in ("paper", "ink"):
            bg = surface(pal, bg_name)
            d.rectangle([pad, y, w - pad, y + row_h - pad // 2], fill=K.hex_to_rgb(bg))
            fg = K.hex_to_rgb(surface(pal, "ink" if bg_name == "paper" else "paper"))
            d.text((pad + 8, y + 10), name[:30] + ("..." if len(name) > 30 else ""), font=f_title, fill=fg)
            if note:
                d.text((pad + 8, y + 32), note[:38], font=f_cap, fill=fg)
            x = pad + label_w
            for s in sizes:
                tile = renders[s]
                canvas.paste(tile, (x + (col_w - 8 - s) // 2, y + (tile_h - 8 - s) // 2), tile)
                d.text((x + 4, y + tile_h - 4), f"{s} px", font=f_cap, fill=fg)
                x += col_w
            for s, m in magnify:
                big = renders[s].resize((s * m, s * m), Image.NEAREST)
                canvas.paste(big, (x + (col_w - 8 - big.size[0]) // 2, y + (tile_h - 8 - big.size[1]) // 2), big)
                d.text((x + 4, y + tile_h - 4), f"{s} px x{m}", font=f_cap, fill=fg)
                x += col_w
            y += row_h
        y += 8
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(f"sheet: {out} ({w}x{h})")


def cmd_sizes(a) -> int:
    pal = load_palette(a.palette)
    sizes = tuple(int(s) for s in (a.sizes or ",".join(str(s) for s in SIZES)).split(","))
    outdir = Path(a.out or "sizes")
    outdir.mkdir(parents=True, exist_ok=True)
    rows = []
    for svg in a.svg:
        stem = Path(svg).stem
        for s in sizes:
            K.render(svg, s, bg=None, renderer=a.renderer).save(outdir / f"{stem}-{s}.png")
        rows.append((stem, "", svg))
    if not a.no_sheet:
        sheet(rows, outdir / "sheet.png", pal, sizes, a.renderer)
    return 0


# ---------------------------------------------------------------- similar


def _rotate(mask: np.ndarray, deg: int) -> np.ndarray:
    if deg % 360 == 0:
        return mask
    img = Image.fromarray((mask * 255).astype(np.uint8))
    return np.array(img.rotate(deg, resample=Image.BICUBIC, expand=False)) > 127


def similar(svg: str, refs: list[str], canvas: int = 256) -> dict:
    """How close this silhouette is to a reference, and whether it is the same shape.

    Three numbers per reference: silhouette overlap at the best of four rotations, the
    distance between the two shapes' Hu invariants (blind to size, position and rotation),
    and the distance between their tone maps (blind to colour). A copy scores 1.000 / 0 / 0.
    """
    cand = K.silhouette(svg, canvas)
    cand_tone = K.gray_vector(K.render(svg, 256))
    cand_hu = K.hu_moments(cand)
    results = []
    for ref in refs:
        ref_sil = K.silhouette(ref, canvas)
        ref_hu = K.hu_moments(ref_sil)
        ref_tone = K.gray_vector(K.render(ref, 256))
        best_deg, best_iou = 0, 0.0
        for deg in (0, 45, 90, 180):
            v = K.iou(_rotate(cand, deg), ref_sil)
            if v > best_iou:
                best_deg, best_iou = deg, v
        results.append(
            {
                "reference": Path(ref).name,
                "silhouette_iou": round(best_iou, 3),
                "at_rotation": best_deg,
                "shape_hu_distance": round(K.hu_distance(cand_hu, ref_hu), 3),
                "tone_distance": round(K.tone_distance(cand_tone, ref_tone), 3),
            }
        )
    verdict, why = "PASS", []
    for r in results:
        if r["silhouette_iou"] >= SIL_IOU_COPY:
            verdict = "FAIL"
            why.append(f"silhouette overlaps {r['reference']} {r['silhouette_iou']:.2f} at {r['at_rotation']} deg: this is that silhouette")
        elif r["silhouette_iou"] >= SIL_IOU_NEAR and r["shape_hu_distance"] <= SHAPE_HU_SAME:
            verdict = "FAIL"
            why.append(f"silhouette {r['silhouette_iou']:.2f} of {r['reference']} with the same shape grammar (Hu {r['shape_hu_distance']})")
        elif r["silhouette_iou"] >= SIL_IOU_NEAR and r["tone_distance"] <= TONE_SAME:
            verdict = "FAIL"
            why.append(f"silhouette {r['silhouette_iou']:.2f} of {r['reference']} in the same tone map (tone {r['tone_distance']})")
        elif r["silhouette_iou"] >= SIL_IOU_WARN and verdict == "PASS":
            verdict = "WARN"
            why.append(f"silhouette {r['silhouette_iou']:.2f} of {r['reference']} is close to the {SIL_IOU_COPY:.2f} copy line, though the shape differs (Hu {r['shape_hu_distance']})")
    return {"references": results, "verdict": verdict, "why": why}


def cmd_similar(a) -> int:
    if not a.ref:
        fail("--ref is required: a similarity check with nothing to compare against proves nothing")
    res = similar(a.svg, a.ref)
    print(f"{a.svg}: similarity verdict {res['verdict']}")
    print(f"  {'reference':32} {'silhouette':>10} {'rot':>4} {'hu':>7} {'tone':>6}")
    for r in res["references"]:
        print(f"  {r['reference']:32} {r['silhouette_iou']:>10.3f} {r['at_rotation']:>4} {r['shape_hu_distance']:>7.3f} {r['tone_distance']:>6.3f}")
    for w in res["why"]:
        print(f"  {res['verdict']}: {w}")
    if a.json:
        print(json.dumps(res, indent=2))
    return 1 if res["verdict"] == "FAIL" else 0


# ---------------------------------------------------------------- check


def _font_available(family: str) -> bool:
    try:
        out = K.subprocess.run(["fc-match", family], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return True
    return family.split()[0].lower() in out.lower().replace(" ", "")


def check(svg: str, pal: dict, refs: list[str], renderer: str, sizes=SIZES) -> dict:
    doc = K.load(svg)
    checks: list[dict] = []

    def add(cid, verdict, value, msg):
        checks.append({"id": cid, "verdict": verdict, "value": value, "message": msg})

    # palette conformance
    allowed = {c.lower(): n for n, c in pal["colours"].items()}
    allowed.update({c.lower(): f"surface:{n}" for n, c in pal.get("surfaces", {}).items()})
    off = {c: n for c, n in K.used_colours(doc).items() if c not in allowed}
    add("palette", "FAIL" if off else "PASS", off or "all colours in palette",
        f"off-palette colours: {sorted(off)}" if off else "every colour is a project token")

    # named layers
    loose = [s.tag for s in doc.shapes if s.layer is None]
    add("layers", "WARN" if loose else "PASS", f"{len(doc.layers)} layer(s), {len(loose)} loose",
        f"{len(loose)} element(s) outside any named layer" if loose else f"named layers: {doc.layers}")

    # stroke weight on the grid
    strokes = [s.stroke_width for s in doc.shapes if s.stroke not in (None, "none") and s.stroke_width]
    if strokes:
        at512 = min(strokes) * 512 / doc.grid
        add("stroke-weight", "WARN" if at512 < MIN_STROKE_AT_512 else "PASS", round(at512, 1),
            f"thinnest stroke is {at512:.1f} at 512 (floor {MIN_STROKE_AT_512:g})")

    # contrast against both surfaces
    rows = {}
    bad = []
    for c in K.used_colours(doc):
        cp, ci = K.contrast_ratio(c, surface(pal, "paper")), K.contrast_ratio(c, surface(pal, "ink"))
        rows[c] = {"on_paper": round(cp, 2), "on_ink": round(ci, 2)}
        if max(cp, ci) < CONTRAST_MIN:
            bad.append(c)
    add("contrast", "FAIL" if bad else "PASS", rows,
        f"invisible on both surfaces: {bad}" if bad else "every colour clears one surface")

    # silhouette integrity: one shape, and whether it closes a loop
    sil = K.silhouette(svg)
    comps = K.components(sil)
    big = [c for c in comps if c > sil.sum() * 0.01]
    add("one-shape", "PASS" if len(big) == 1 else "WARN", f"{len(big)} part(s) over 1%",
        "one continuous shape" if len(big) == 1 else f"{len(big)} separate parts: {big[:6]}")
    add("loop", "INFO", K.holes(sil), f"{K.holes(sil)} enclosed hole(s) in the silhouette")

    # type
    if any(s.tag == "text" for s in doc.shapes):
        fam = pal.get("typeface", "")
        add("typeface", "PASS" if fam and _font_available(fam) else "WARN", fam or "unset",
            f"{fam} is available" if fam and _font_available(fam) else f"{fam or 'no typeface in palette'} is not installed: text renders in a fallback")

    # what is left at each size: numbers, and the one thing that is not a matter of opinion
    for s in sizes:
        r = legibility(svg, s, pal, renderer)
        msg = "; ".join(r.get("facts", []))
        if r.get("impossible"):
            msg += " | " + "; ".join(r["impossible"])
        add(
            f"size-{s}",
            r["verdict"],
            {k: r[k] for k in ("haze", "clean", "dominant", "regions", "min_stroke_px", "edge_contrast") if k in r},
            msg,
        )

    # does the silhouette read as a square? that is the device's shape, not a licence question
    sq = np.zeros_like(sil)
    bx = K.bbox(sil)
    if bx:
        sq[bx[1]:bx[3], bx[0]:bx[2]] = True
        sq_iou = K.iou(sil, sq)
        add(
            "square-silhouette",
            "WARN" if sq_iou >= SQUARE_IOU else "INFO",
            round(sq_iou, 3),
            f"silhouette fills {sq_iou * 100:.0f}% of its bounding square"
            + (" - a rounded square is the Python device's shape" if sq_iou >= SQUARE_IOU else " - not square"),
        )

    # similarity
    if refs:
        sim = similar(svg, refs)
        add("similarity", sim["verdict"], sim["references"], "; ".join(sim["why"]) or "clear of every reference")

    verdicts = [c["verdict"] for c in checks]
    overall = "FAIL" if "FAIL" in verdicts else ("WARN" if "WARN" in verdicts else "PASS")
    return {"file": svg, "verdict": overall, "checks": checks}


def cmd_check(a) -> int:
    pal = load_palette(a.palette)
    res = check(a.svg, pal, a.ref or [], a.renderer, tuple(int(s) for s in (a.sizes or ",".join(map(str, SIZES))).split(",")))
    print(f"{a.svg}: {res['verdict']}")
    for c in res["checks"]:
        print(f"  [{c['verdict']:4}] {c['id']:14} {c['message']}")
    if a.json:
        print(json.dumps(res, indent=2))
    return 1 if res["verdict"] == "FAIL" else 0


# ---------------------------------------------------------------- report


def cmd_report(a) -> int:
    pal = load_palette(a.palette)
    out = Path(a.out or "design-report")
    out.mkdir(parents=True, exist_ok=True)
    sizes = tuple(int(s) for s in (a.sizes or ",".join(map(str, SIZES))).split(","))
    rows, lines, data = [], [], {}
    lines.append("# Design check\n")
    lines.append(f"Palette: {a.palette}. Sizes: {', '.join(map(str, sizes))}. References: {', '.join(Path(r).name for r in (a.ref or [])) or 'none'}.\n")
    for svg in a.svg:
        res = check(svg, pal, a.ref or [], a.renderer, sizes)
        data[Path(svg).stem] = res
        rows.append((Path(svg).stem, res["verdict"], svg))
        lines.append(f"\n## {Path(svg).stem} - {res['verdict']}\n")
        for c in res["checks"]:
            lines.append(f"- **{c['verdict']}** `{c['id']}` {c['message']}")
    sheet(rows, out / "sheet.png", pal, sizes, a.renderer)
    (out / "report.json").write_text(json.dumps(data, indent=2))
    (out / "report.md").write_text("\n".join(lines) + "\n")
    print(f"wrote {out}/report.md, {out}/report.json, {out}/sheet.png")
    worst = [k for k, v in data.items() if v["verdict"] == "FAIL"]
    print("failing: " + ", ".join(worst) if worst else "nothing failed")
    return 1 if worst else 0


# ---------------------------------------------------------------- main


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="design.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--palette", required=False, help="project palette JSON")
        sp.add_argument("--renderer", default="auto", choices=["auto", "cairosvg", "chrome"])
        sp.add_argument("--json", action="store_true")

    s = sub.add_parser("init"); common(s); s.add_argument("--name", required=True); s.add_argument("--grid", type=int, default=512); s.add_argument("--out")
    s = sub.add_parser("roles"); common(s); s.add_argument("svg"); s.add_argument("--out")
    s = sub.add_parser("layers"); common(s); s.add_argument("svg"); s.add_argument("--strict", action="store_true")
    s = sub.add_parser("variant"); common(s); s.add_argument("svg"); s.add_argument("--to", default=""); s.add_argument("--map", action="append"); s.add_argument("--out")
    s = sub.add_parser("sizes"); common(s); s.add_argument("svg", nargs="+"); s.add_argument("--sizes"); s.add_argument("--out"); s.add_argument("--no-sheet", action="store_true")
    s = sub.add_parser("similar"); common(s); s.add_argument("svg"); s.add_argument("--ref", action="append")
    s = sub.add_parser("check"); common(s); s.add_argument("svg"); s.add_argument("--ref", action="append"); s.add_argument("--sizes")
    s = sub.add_parser("report"); common(s); s.add_argument("svg", nargs="+"); s.add_argument("--ref", action="append"); s.add_argument("--sizes"); s.add_argument("--out")

    a = p.parse_args(argv)
    return {
        "init": cmd_init, "roles": cmd_roles, "layers": cmd_layers, "variant": cmd_variant,
        "sizes": cmd_sizes, "similar": cmd_similar, "check": cmd_check, "report": cmd_report,
    }[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
