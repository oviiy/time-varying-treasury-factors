"""Write the deck's speaker notes into the slide-notes section of wk4/WK4_TALKING_POINTS_ZH_EN.md
(between the SLIDE-NOTES markers): full notes for every main slide, titles only for the appendix."""
from pptx import Presentation

from wk4_common import WK4

DOC = WK4 / "WK4_TALKING_POINTS_ZH_EN.md"
BEGIN, END = "<!-- SLIDE-NOTES:BEGIN -->", "<!-- SLIDE-NOTES:END -->"


def title(slide):
    big = [sh.text_frame.text.strip().replace("\n", " ") for sh in slide.shapes if sh.has_text_frame
           and sh.text_frame.text.strip()
           and any(r.font.size and r.font.size.pt >= 20 for p in sh.text_frame.paragraphs for r in p.runs)]
    return big[0] if big else "(untitled)"


def label(slide):
    box = next((sh for sh in slide.shapes if sh.has_text_frame and abs(sh.left / 914400 - 12.08) < 0.05
                and abs(sh.top / 914400 - 7.02) < 0.05), None)
    return box.text_frame.text.strip() if box else ""


deck = Presentation(WK4 / "treasury_pca.pptx")
slides = list(deck.slides)
split = next(i for i, s in enumerate(slides) if title(s).startswith("Limitation: the authors"))
block = [BEGIN, ""]
for i, s in enumerate(slides[:split], 1):
    tag = f" (p. {label(s)})" if label(s) else ""
    block += [f"### Slide {i}{tag}: {title(s)}", "", s.notes_slide.notes_text_frame.text.strip(), ""]
block += [f"### Slide {split + 1}: {title(slides[split])}", "", "附录 / Appendix:", ""]
block += [f"- {label(s)} (slide {split + 1 + j}): {title(s)}" for j, s in enumerate(slides[split + 1:], 1)]
block += ["", END]
doc = DOC.read_text()
head, rest = doc.split(BEGIN, 1)
DOC.write_text(head + "\n".join(block) + rest.split(END, 1)[1])
print(f"wrote notes for {split} main slides and {len(slides) - split - 1} appendix titles into {DOC.name}")
