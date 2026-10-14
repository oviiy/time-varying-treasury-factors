"""Rough PNG preview of a deck for layout checks (no PowerPoint/LibreOffice needed).

Draws filled rectangles, pictures, chart placeholders and word-wrapped text with the real font metrics.
Text that runs past its box is drawn anyway, with the box outlined in red, so overflow is visible.

Usage: python3 preview_deck.py DECK.pptx OUTDIR [--slides 3 4 11] [--scale 90]
"""
import argparse
import io
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation

from deck_fonts import EMU_PER_IN, _font, _iter_shapes, _width_pt, text_fit


def _rgb(fill, default=None):
    try:
        if fill.type == 1:  # solid
            return "#" + str(fill.fore_color.rgb)
    except Exception:
        pass
    return default


def _bg(slide):
    try:
        return "#" + str(slide.background.fill.fore_color.rgb)
    except Exception:
        return "#FFFFFF"


def _wrap(p, box_w_pt):
    """Yield lines as lists of (text, name, bold, size, color)."""
    line, cur = [], 0.0
    for r in p.runs:
        name, bold = r.font.name or "Arial", bool(r.font.bold)
        size = r.font.size.pt if r.font.size else 18
        try:
            color = "#" + str(r.font.color.rgb)
        except Exception:
            color = "#152033"
        parts = r.text.split(" ")
        for k, w in enumerate(parts):
            w = w + (" " if k < len(parts) - 1 else "")
            ww = _width_pt(w, name, bold, size)
            if cur + ww > box_w_pt and cur > 0:
                yield line
                line, cur = [], 0.0
            line.append((w, name, bold, size, color))
            cur += ww
    yield line


def render(slide, prs, scale):
    W, H = int(prs.slide_width / EMU_PER_IN * scale), int(prs.slide_height / EMU_PER_IN * scale)
    img = Image.new("RGB", (W, H), _bg(slide))
    dr = ImageDraw.Draw(img)
    px = lambda emu: int(emu / EMU_PER_IN * scale)
    pt = scale / 72  # pixels per point
    for sh in _iter_shapes(slide.shapes):
        if sh.width is None:
            continue
        x0, y0, x1, y1 = px(sh.left), px(sh.top), px(sh.left + sh.width), px(sh.top + sh.height)
        if sh.shape_type == 13:
            try:
                im = Image.open(io.BytesIO(sh.image.blob)).convert("RGB").resize((max(x1 - x0, 1), max(y1 - y0, 1)))
                img.paste(im, (x0, y0))
            except Exception:
                dr.rectangle([x0, y0, x1, y1], outline="#999999")
            continue
        if getattr(sh, "has_chart", False) and sh.has_chart:
            dr.rectangle([x0, y0, x1, y1], fill="#ECEFF4", outline="#9AA5B8")
            dr.text((x0 + 6, y0 + 6), "[chart]", fill="#5E6878")
            continue
        if sh.shape_type == 1 or (sh.shape_type == 17 and not sh.has_text_frame):
            f = _rgb(sh.fill)
            if f:
                dr.rectangle([x0, y0, x1, y1], fill=f)
        if not sh.has_text_frame or not sh.text_frame.text.strip():
            continue
        tf = sh.text_frame
        ml, mt = tf.margin_left / EMU_PER_IN * 72, tf.margin_top / EMU_PER_IN * 72
        box_w = sh.width / EMU_PER_IN * 72 - ml - tf.margin_right / EMU_PER_IN * 72
        need, have, _, _ = text_fit(tf, sh.width, sh.height)
        anchor = str(tf.vertical_anchor or "")
        y = y0 + mt * pt
        if "MIDDLE" in anchor:
            y = y0 + (y1 - y0 - need * pt) / 2
        elif "BOTTOM" in anchor:
            y = y1 - need * pt
        for p in tf.paragraphs:
            align = str(p.alignment or "")
            lines = list(_wrap(p, box_w if tf.word_wrap is not False else 1e9)) or [[]]
            size = max([r.font.size.pt if r.font.size else 18 for r in p.runs] or [12])
            for ln in lines:
                lw = sum(_width_pt(t, n, b, s) for t, n, b, s, _ in ln) * pt
                x = x0 + ml * pt
                if "CENTER" in align:
                    x = x0 + (x1 - x0 - lw) / 2
                elif "RIGHT" in align:
                    x = x1 - lw
                for t, n, b, s, c in ln:
                    latin, cjk = _font(n, b, s)
                    for ch in t:
                        f = cjk if ord(ch) > 0x2E80 else latin
                        fpx = f.font_variant(size=max(int(s * pt), 1))
                        dr.text((x, y), ch, font=fpx, fill=c)
                        x += f.getlength(ch) / 10 * pt
                y += size * 1.2 * pt
            y += (p.space_after.pt if p.space_after is not None else 0) * pt
        if need > have * 1.02 and need - have > 2:
            dr.rectangle([x0, y0, x1, y1], outline="#FF0000", width=2)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("outdir")
    ap.add_argument("--slides", type=int, nargs="*")
    ap.add_argument("--scale", type=int, default=90)
    a = ap.parse_args()
    prs = Presentation(a.deck)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(prs.slides, 1):
        if a.slides and i not in a.slides:
            continue
        render(s, prs, a.scale).save(out / f"slide_{i:02d}.png")
    print("wrote", out)


if __name__ == "__main__":
    main()
