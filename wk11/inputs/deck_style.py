"""Drawing helpers that reproduce the wk3 deck's visual style (python-pptx).

Content slides: cream background F6F3EC, teal kicker, navy Georgia title, grey subtitle,
page number bottom right. Dark slides: navy 172554 background with teal accents.
"""
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

CREAM, NAVY, INK, GREY = "F6F3EC", "172554", "152033", "5E6878"
TEAL, TERRA, WHITE, MIST, LINE = "0F766E", "C65D3A", "FFFFFF", "E7ECF3", "D7DCE4"
DARK_CARD, DARK_LINE, DARK_TEAL, DARK_TEXT = "203465", "405681", "8ED1C7", "D9E1F0"


def rgb(hex_):
    return RGBColor.from_string(hex_)


def new_slide(prs, bg=CREAM):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    for ph in list(slide.placeholders):
        ph._element.getparent().remove(ph._element)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(bg)
    return slide


def move_slide(prs, slide, index):
    ids = prs.slides._sldIdLst
    el = next(e for e in ids if e.rId == prs.part.relate_to(slide.part, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"))
    ids.remove(el)
    ids.insert(index, el)


def box(slide, x, y, w, h, fill=None, line=None, rounded=False, radius=0.03, line_w=0.75):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shape.adjustments[0] = radius
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    else:
        shape.fill.background()
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(line_w)
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def text(slide, x, y, w, h, runs, size=12, color=INK, bold=False, font="Arial", align="l",
         anchor="t", spacing_after=0, line_spacing=None):
    """runs: str, or list of paragraphs; each paragraph is str or list of (text, {overrides})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    paras = [runs] if isinstance(runs, str) else runs
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        p.space_after = Pt(spacing_after)
        if line_spacing:
            p.line_spacing = line_spacing
        segs = []
        for seg in ([(para, {})] if isinstance(para, str) else para):
            t, o = seg if isinstance(seg, tuple) else (seg, {})
            for k, part in enumerate(t.split("**")):  # **text** -> bold run
                if part:
                    segs.append((part, {**o, "bold": True, **({"color": o["bold_color"]} if "bold_color" in o else {})} if k % 2 else o))
        for t, o in segs or [("", {})]:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", False)
            f.color.rgb = rgb(o.get("color", color))
    return tb


def header(slide, kicker, title, subtitle, page):
    text(slide, 0.67, 0.22, 11.0, 0.3, kicker, size=14, bold=True, color=TEAL, anchor="m")
    box(slide, 0.67, 0.57, 12.0, 0.02, fill=NAVY)
    text(slide, 0.67, 0.7, 12.0, 0.58, title, size=24, bold=True, color=NAVY, font="Georgia", anchor="m")
    text(slide, 0.67, 1.28, 12.0, 0.5, subtitle, size=14, color=GREY, anchor="t")
    text(slide, 12.08, 7.02, 0.58, 0.23, page, size=14, color=GREY, align="r", anchor="m")


def notes(slide, zh, en, sources):
    slide.notes_slide.notes_text_frame.text = (
        f"【中文讲稿】\n{zh}\n【English speaker notes】\n{en}\n【Sources / 来源】 {sources}")
