"""Deck-wide font floor and a text-overflow check.

normalize(prs, floor=14): raise every text run, table cell and chart font below `floor` to `floor`
(titles and anything already larger are left alone).
overflow_report(prs): estimate each text box's wrapped height with the real font metrics and list
boxes whose text would not fit, so layouts can be fixed where the larger fonts no longer fit.

Usage: python3 deck_fonts.py IN.pptx OUT.pptx [--floor 14]    (prints the overflow report for OUT)
"""
import argparse
from pathlib import Path

from lxml import etree
from PIL import ImageFont
from pptx import Presentation
from pptx.util import Pt

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
FONT_FILES = {("Arial", False): "Arial.ttf", ("Arial", True): "Arial Bold.ttf",
              ("Georgia", False): "Georgia.ttf", ("Georgia", True): "Georgia Bold.ttf"}
CJK_FALLBACK = "Arial Unicode.ttf"
EMU_PER_IN = 914400
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def _iter_shapes(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # group
            yield from _iter_shapes(sh.shapes)
        else:
            yield sh


def normalize(prs, floor=14):
    n = 0
    for slide in prs.slides:
        for sh in _iter_shapes(slide.shapes):
            if sh.has_text_frame:
                n += _floor_xml(sh.text_frame._txBody, floor)
            if getattr(sh, "has_table", False) and sh.has_table:
                n += _floor_xml(sh.table._tbl, floor)
            if getattr(sh, "has_chart", False) and sh.has_chart:
                n += _floor_xml(sh.chart._chartSpace, floor)
    return n


def _floor_xml(el, floor):
    """Every a:rPr / a:defRPr / a:endParaRPr with sz below floor (hundredths of a point) is raised."""
    n = 0
    for tag in ("rPr", "defRPr", "endParaRPr"):
        for rpr in el.iter(A + tag):
            sz = rpr.get("sz")
            if sz is not None and int(sz) < floor * 100:
                rpr.set("sz", str(floor * 100))
                n += 1
    return n


_font_cache = {}


def _font(name, bold, size):
    key = (name, bold, size)
    if key not in _font_cache:
        fname = FONT_FILES.get((name if name in ("Arial", "Georgia") else "Arial", bool(bold)))
        _font_cache[key] = (ImageFont.truetype(str(FONT_DIR / fname), int(round(size * 10))),
                            ImageFont.truetype(str(FONT_DIR / CJK_FALLBACK), int(round(size * 10))))
    return _font_cache[key]


def _width_pt(txt, name, bold, size):
    latin, cjk = _font(name, bold, size)
    w = 0.0
    for ch in txt:
        f = cjk if ord(ch) > 0x2E80 else latin
        w += f.getlength(ch) / 10
    return w


def _para_lines(p, box_w_pt):
    """Greedy word wrap of one paragraph; returns (lines, max_font_pt)."""
    runs = [(r.text, r.font.name or "Arial", bool(r.font.bold), r.font.size.pt if r.font.size else 18) for r in p.runs]
    if not runs or not "".join(r[0] for r in runs).strip():
        size = max((r[3] for r in runs), default=12)
        return 1, size
    size = max(r[3] for r in runs)
    words = []
    for t, name, bold, sz in runs:
        for i, w in enumerate(t.split(" ")):
            words.append((w + (" " if i < len(t.split(" ")) - 1 else ""), name, bold, sz))
    lines, cur = 1, 0.0
    for w, name, bold, sz in words:
        ww = _width_pt(w, name, bold, sz)
        if cur + ww > box_w_pt and cur > 0:
            lines += 1
            cur = ww
            while cur > box_w_pt:  # a single word longer than the box
                lines += 1
                cur -= box_w_pt
        else:
            cur += ww
    return lines, size


def text_fit(tf, w_emu, h_emu):
    box_w = w_emu / EMU_PER_IN * 72 - (tf.margin_left + tf.margin_right) / EMU_PER_IN * 72
    box_h = h_emu / EMU_PER_IN * 72 - (tf.margin_top + tf.margin_bottom) / EMU_PER_IN * 72
    need, widest = 0.0, 0.0
    for p in tf.paragraphs:
        lines, size = _para_lines(p, box_w if tf.word_wrap is not False else 1e9)
        ls = p.line_spacing if isinstance(p.line_spacing, float) else 1.0
        need += lines * size * 1.2 * ls + (p.space_after.pt if p.space_after is not None else 0)
        if tf.word_wrap is False:
            widest = max(widest, sum(_width_pt(r.text, r.font.name or "Arial", bool(r.font.bold),
                                               r.font.size.pt if r.font.size else 18) for r in p.runs))
    return need, box_h, widest, box_w


def overflow_report(prs, tol=1.08, min_excess_pt=3):
    rows = []
    for i, slide in enumerate(prs.slides, 1):
        for sh in _iter_shapes(slide.shapes):
            if not sh.has_text_frame or not sh.text_frame.text.strip() or sh.width is None:
                continue
            need, have, widest, box_w = text_fit(sh.text_frame, sh.width, sh.height)
            if need > have * tol and need - have > min_excess_pt:
                rows.append((i, sh.shape_id, round(sh.left / EMU_PER_IN, 2), round(sh.top / EMU_PER_IN, 2),
                             round(sh.width / EMU_PER_IN, 2), round(sh.height / EMU_PER_IN, 2),
                             round(need / 72, 2), sh.text_frame.text.replace("\n", " / ")[:70]))
    return rows


def _bounds(sh):
    return sh.left, sh.top, sh.left + sh.width, sh.top + sh.height


def _h_overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 0.02 * EMU_PER_IN


def _containers(sh, shapes):
    """Filled autoshapes (cards) that fully contain sh."""
    b = _bounds(sh)
    out = []
    for o in shapes:
        if o is sh or o.shape_type != 1 or (o.has_text_frame and o.text_frame.text.strip()):
            continue
        ob = _bounds(o)
        if ob[0] <= b[0] + 1 and ob[1] <= b[1] + 1 and ob[2] >= b[2] - 1 and ob[3] >= b[3] - 1:
            out.append(o)
    return out


def fix_layout(prs, gap_in=0.04):
    """Grow overflowing text boxes into free space: downward first (stopping at the next shape below or at
    the edge of the card that holds the box), then rightward. Returns boxes that still do not fit."""
    left_over = []
    H = prs.slide_height
    W = prs.slide_width
    gap = gap_in * EMU_PER_IN
    for i, slide in enumerate(prs.slides, 1):
        shapes = list(_iter_shapes(slide.shapes))
        for sh in shapes:
            if not sh.has_text_frame or not sh.text_frame.text.strip():
                continue
            need, have, _, _ = text_fit(sh.text_frame, sh.width, sh.height)
            if need <= have * 1.02:
                continue
            b = _bounds(sh)
            cards = _containers(sh, shapes)
            card_bottom = min((_bounds(c)[3] for c in cards), default=H) - gap
            card_right = min((_bounds(c)[2] for c in cards), default=W) - gap
            others = [o for o in shapes if o is not sh and o not in cards and o.width and o.height]
            below = [(_bounds(o)[1]) for o in others if _bounds(o)[1] >= b[3] - gap and _h_overlap(b, _bounds(o))]
            floor = min(below + [card_bottom]) - gap
            extra = (need - have) / 72 * EMU_PER_IN
            room = floor - b[3]
            if sh.text_frame.vertical_anchor is not None and str(sh.text_frame.vertical_anchor).startswith("MIDDLE"):
                # middle-anchored boxes grow symmetrically: check room above too
                above = [(_bounds(o)[3]) for o in others if _bounds(o)[3] <= b[1] + gap and _h_overlap(b, _bounds(o))]
                ceil = max(above + [min((_bounds(c)[1] for c in cards), default=0) + gap]) + gap
                room_up = b[1] - ceil
                if extra <= room + room_up:
                    up = min(room_up, extra / 2 if room >= extra / 2 else extra - room)
                    sh.top = int(sh.top - up)
                    sh.height = int(sh.height + extra)
                    continue
            elif extra <= room:
                sh.height = int(sh.height + extra)
                continue
            # rightward: widen within the card, not over neighbours on the same band
            right = [(_bounds(o)[0]) for o in others if _bounds(o)[0] >= b[2] - gap
                     and min(b[3], _bounds(o)[3]) - max(b[1], _bounds(o)[1]) > 0]
            max_right = min(right + [card_right]) - gap
            if max_right > b[2]:
                old_w = sh.width
                sh.width = int(max_right - sh.left)
                need2, have2, _, _ = text_fit(sh.text_frame, sh.width, sh.height)
                if need2 <= have2 * 1.02:
                    continue
                extra2 = (need2 - have2) / 72 * EMU_PER_IN
                if extra2 <= max(room, 0):
                    sh.height = int(sh.height + extra2)
                    continue
                sh.width = old_w
            left_over.append((i, sh.shape_id, sh.text_frame.text.replace("\n", " / ")[:70],
                              round((need - have) / 72, 2)))
    return left_over


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("out")
    p.add_argument("--floor", type=int, default=14)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    prs = Presentation(a.src)
    if not a.report_only:
        print("raised", normalize(prs, a.floor), "font settings to", a.floor, "pt")
        left = fix_layout(prs)
        print(f"auto-layout: {len(left)} boxes still too small after growing into free space")
        prs.save(a.out)
    rows = overflow_report(prs)
    print(f"{len(rows)} text boxes likely overflow")
    for r in rows:
        print("slide %d  id %d  at (%.2f, %.2f)  box %.2fx%.2f in  needs %.2f in  | %s" % r)


if __name__ == "__main__":
    main()
