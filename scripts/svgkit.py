"""svgkit: the drawing, rendering and measurement primitives behind design.py.

Everything here works on real files. Nothing scores a mark it has not rendered.
"""

from __future__ import annotations

import io
import math
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass

import numpy as np
from PIL import Image

SVG_NS = "http://www.w3.org/2000/svg"


# ---------------------------------------------------------------- colour


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def rgb_to_lab(rgb) -> tuple[float, float, float]:
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(v) for v in rgb)
    x = (r * 0.4124 + g * 0.3576 + b * 0.1805) / 0.95047
    y = (r * 0.2126 + g * 0.7152 + b * 0.0722) / 1.00000
    z = (r * 0.0193 + g * 0.1192 + b * 0.9505) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116

    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def delta_e(a: str, b: str) -> float:
    """CIE76 colour difference. Under 3 is a match to the eye, over 10 is a different colour."""
    la, lb = rgb_to_lab(hex_to_rgb(a)), rgb_to_lab(hex_to_rgb(b))
    return math.dist(la, lb)


def luminance(rgb) -> float:
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: str, b: str) -> float:
    la, lb = luminance(hex_to_rgb(a)), luminance(hex_to_rgb(b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------- document


@dataclass
class Shape:
    tag: str
    el: ET.Element
    fill: str | None
    stroke: str | None
    stroke_width: float | None
    layer: str | None
    bbox: tuple[float, float, float, float] | None


@dataclass
class Doc:
    path: str
    root: ET.Element
    vw: float
    vh: float
    shapes: list[Shape]
    layers: list[str]

    @property
    def grid(self) -> float:
        return max(self.vw, self.vh)


def _local(tag: str) -> str:
    return tag.split("}")[-1]


def _len(v: str | None) -> float | None:
    if v is None:
        return None
    m = re.match(r"\s*(-?[\d.]+)", v)
    return float(m.group(1)) if m else None


def _viewbox(root: ET.Element) -> tuple[float, float]:
    vb = root.get("viewBox")
    if vb:
        parts = [float(p) for p in re.split(r"[,\s]+", vb.strip())]
        if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
            return parts[2], parts[3]
    w, h = _len(root.get("width")), _len(root.get("height"))
    if w and h:
        return w, h
    return 100.0, 100.0


def _numbers(d: str) -> list[float]:
    return [float(x) for x in re.findall(r"-?\d*\.?\d+(?:[eE][-+]?\d+)?", d or "")]


def _shape_bbox(el: ET.Element) -> tuple[float, float, float, float] | None:
    tag = _local(el.tag)
    if tag == "rect":
        x, y = _len(el.get("x")) or 0.0, _len(el.get("y")) or 0.0
        w, h = _len(el.get("width")) or 0.0, _len(el.get("height")) or 0.0
        return (x, y, x + w, y + h)
    if tag == "circle":
        cx, cy, r = (_len(el.get(k)) or 0.0 for k in ("cx", "cy", "r"))
        return (cx - r, cy - r, cx + r, cy + r)
    if tag == "ellipse":
        cx, cy = _len(el.get("cx")) or 0.0, _len(el.get("cy")) or 0.0
        rx, ry = _len(el.get("rx")) or 0.0, _len(el.get("ry")) or 0.0
        return (cx - rx, cy - ry, cx + rx, cy + ry)
    if tag in ("path", "polygon", "polyline"):
        nums = _numbers(el.get("d") or el.get("points") or "")
        if len(nums) < 2:
            return None
        xs, ys = nums[0::2], nums[1::2]
        return (min(xs), min(ys), max(xs), max(ys))
    return None


def load(path: str) -> Doc:
    tree = ET.parse(path)
    root = tree.getroot()
    vw, vh = _viewbox(root)
    shapes: list[Shape] = []
    layers: list[str] = []

    def walk(el: ET.Element, layer: str | None):
        for child in el:
            tag = _local(child.tag)
            if tag in ("defs", "symbol", "title", "desc", "metadata"):
                continue
            this_layer = layer
            if tag == "g":
                name = child.get("id") or child.get("data-layer")
                if name and name not in layers:
                    layers.append(name)
                this_layer = name or layer
            if tag in ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "text", "image"):
                fill = child.get("fill")
                stroke = child.get("stroke")
                if fill is None:
                    fill = child.get("style", "").split("fill:")[-1].split(";")[0].strip() if "fill:" in child.get("style", "") else "inherited"
                if stroke is None and "stroke:" in child.get("style", ""):
                    stroke = child.get("style", "").split("stroke:")[-1].split(";")[0].strip()
                shapes.append(
                    Shape(
                        tag=tag,
                        el=child,
                        fill=fill,
                        stroke=stroke,
                        stroke_width=_len(child.get("stroke-width")),
                        layer=this_layer,
                        bbox=_shape_bbox(child),
                    )
                )
            walk(child, this_layer)

    walk(root, None)
    return Doc(path=path, root=root, vw=vw, vh=vh, shapes=shapes, layers=layers)


def used_colours(doc: Doc) -> dict[str, int]:
    """Every literal colour in the file, with how many elements carry it."""
    out: dict[str, int] = {}
    for s in doc.shapes:
        for v in (s.fill, s.stroke):
            if not v or v in ("none", "inherited", "currentColor", "transparent"):
                continue
            if v.startswith("url("):
                continue
            key = v.lower()
            out[key] = out.get(key, 0) + 1
    return out


# ---------------------------------------------------------------- render


def _has_text(path: str) -> bool:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return "<text" in fh.read()


def render(path: str, size: int, bg: str | None = None, renderer: str = "auto") -> Image.Image:
    """Render to an exact size x size canvas, drawing scaled to fit and centred."""
    doc = load(path)
    scale = size / max(doc.vw, doc.vh)
    out_w = max(1, round(doc.vw * scale))
    out_h = max(1, round(doc.vh * scale))

    if renderer == "auto":
        renderer = "chrome" if _has_text(path) else "cairosvg"

    if renderer == "chrome":
        img = _render_chrome(path, out_w, out_h)
    else:
        img = _render_cairosvg(path, out_w, out_h)

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0) if bg is None else hex_to_rgb(bg) + (255,))
    canvas.paste(img, ((size - out_w) // 2, (size - out_h) // 2), img)
    return canvas


def _render_cairosvg(path: str, w: int, h: int) -> Image.Image:
    import cairosvg

    buf = io.BytesIO()
    cairosvg.svg2png(url=path, write_to=buf, output_width=w, output_height=h)
    buf.seek(0)
    return Image.open(buf).convert("RGBA")


def _render_chrome(path: str, w: int, h: int) -> Image.Image:
    with tempfile.TemporaryDirectory() as td:
        html = os.path.join(td, "page.html")
        png = os.path.join(td, "shot.png")
        with open(html, "w", encoding="utf-8") as fh:
            fh.write(
                "<!doctype html><html><body style='margin:0;background:transparent'>"
                f"<img src='file://{os.path.abspath(path)}' style='width:{w}px;height:{h}px;display:block'>"
                "</body></html>"
            )
        cmd = [
            "google-chrome", "--headless", "--disable-gpu", "--no-sandbox",
            "--hide-scrollbars", "--default-background-color=00000000",
            f"--window-size={w},{h}", f"--screenshot={png}", html,
        ]
        subprocess.run(cmd, check=True, capture_output=True, timeout=90)
        return Image.open(png).convert("RGBA")


# ---------------------------------------------------------------- measure


def alpha_mask(img: Image.Image) -> np.ndarray:
    return np.array(img.convert("RGBA"))[:, :, 3] > 127


def bbox(mask: np.ndarray):
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def components(mask: np.ndarray, conn: int = 8) -> list[int]:
    """Sizes of connected regions, largest first."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    neigh = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)] if conn == 8 else [(-1, 0), (1, 0), (0, -1), (0, 1)]
    sizes: list[int] = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack = [(y0, x0)]
        seen[y0, x0] = True
        n = 0
        while stack:
            y, x = stack.pop()
            n += 1
            for dy, dx in neigh:
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        sizes.append(n)
    return sorted(sizes, reverse=True)


def holes(mask: np.ndarray) -> int:
    """Enclosed background regions: a silhouette with a hole has closed a loop."""
    if not mask.any():
        return 0
    bg = ~mask
    h, w = mask.shape
    seen = np.zeros_like(bg, dtype=bool)
    border_touching = 0
    enclosed = 0
    for y0, x0 in zip(*np.nonzero(bg)):
        if seen[y0, x0]:
            continue
        stack = [(y0, x0)]
        seen[y0, x0] = True
        touches = False
        while stack:
            y, x = stack.pop()
            if y in (0, h - 1) or x in (0, w - 1):
                touches = True
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and bg[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if touches:
            border_touching += 1
        else:
            enclosed += 1
    return enclosed


def normalise(mask: np.ndarray, canvas: int = 256, fill: int = 200) -> np.ndarray:
    """Trim to the shape, scale its longest side to `fill`, centre it. Kills size and framing."""
    box = bbox(mask)
    if box is None:
        return np.zeros((canvas, canvas), dtype=bool)
    x0, y0, x1, y1 = box
    crop = Image.fromarray((mask[y0:y1, x0:x1] * 255).astype(np.uint8))
    w, h = crop.size
    s = fill / max(w, h)
    crop = crop.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    out = Image.new("L", (canvas, canvas), 0)
    out.paste(crop, ((canvas - crop.size[0]) // 2, (canvas - crop.size[1]) // 2))
    return np.array(out) > 127


def iou(a: np.ndarray, b: np.ndarray) -> float:
    union = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / union) if union else 0.0


def hu_moments(mask: np.ndarray) -> list[float]:
    """Seven log-scaled Hu invariants: the shape's grammar, blind to size, position and rotation."""
    m = mask.astype(np.float64)
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        return [0.0] * 7
    x, y = xs.astype(np.float64), ys.astype(np.float64)
    w = np.ones_like(x)

    def moment(p, q):
        return float(np.sum(w * (x ** p) * (y ** q)))

    m00 = moment(0, 0)
    cx, cy = moment(1, 0) / m00, moment(0, 1) / m00
    mu = {}

    def cen(p, q):
        if (p, q) not in mu:
            mu[(p, q)] = float(np.sum(w * ((x - cx) ** p) * ((y - cy) ** q)))
        return mu[(p, q)]

    def eta(p, q):
        return cen(p, q) / (m00 ** (1 + (p + q) / 2))

    n20, n02, n11 = eta(2, 0), eta(0, 2), eta(1, 1)
    n30, n03, n21, n12 = eta(3, 0), eta(0, 3), eta(2, 1), eta(1, 2)
    h = [
        n20 + n02,
        (n20 - n02) ** 2 + 4 * n11 ** 2,
        (n30 - 3 * n12) ** 2 + (3 * n21 - n03) ** 2,
        (n30 + n12) ** 2 + (n21 + n03) ** 2,
        (n30 - 3 * n12) * (n30 + n12) * ((n30 + n12) ** 2 - 3 * (n21 + n03) ** 2)
        + (3 * n21 - n03) * (n21 + n03) * (3 * (n30 + n12) ** 2 - (n21 + n03) ** 2),
        (n20 - n02) * ((n30 + n12) ** 2 - (n21 + n03) ** 2) + 4 * n11 * (n30 + n12) * (n21 + n03),
        (3 * n21 - n03) * (n30 + n12) * ((n30 + n12) ** 2 - 3 * (n21 + n03) ** 2)
        - (n30 - 3 * n12) * (n21 + n03) * (3 * (n30 + n12) ** 2 - (n21 + n03) ** 2),
    ]
    return [math.copysign(math.log10(abs(v)), v) if v else 0.0 for v in h]


def hu_distance(a: list[float], b: list[float]) -> float:
    return float(np.mean([abs(x - y) for x, y in zip(a, b)]))


def gray_vector(img: Image.Image, n: int = 32, bg: str = "#fffdf5") -> np.ndarray:
    """A tone map on a known background, normalised so colour and brightness cannot fake a match."""
    flat = Image.new("RGBA", img.size, hex_to_rgb(bg) + (255,))
    flat.paste(img, (0, 0), img)
    g = np.asarray(flat.convert("L").resize((n, n), Image.LANCZOS), dtype=np.float64).ravel()
    g -= g.mean()
    norm = np.linalg.norm(g)
    return g / norm if norm else g


def tone_distance(a: np.ndarray, b: np.ndarray) -> float:
    """1 - cosine similarity: 0 identical, 1 unrelated."""
    return float(1 - np.dot(a, b))


def silhouette(path: str, canvas: int = 256, fill: int = 200) -> np.ndarray:
    return normalise(alpha_mask(render(path, canvas)), canvas, fill)
