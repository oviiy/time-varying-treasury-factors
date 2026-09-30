"""Last deck stage: update the date on the title slide and the method slides' sample-specific numbers
(last week's GSW panel, T = 240) to the primary JKV panel (T = 480, N = 17). Formatting is kept.

Usage: python3 refresh_old_slides.py IN.pptx OUT.pptx [--date "29 September 2026"]
"""
import argparse
import os
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from pptx import Presentation  # noqa: E402

from wk4_common import WK4  # noqa: E402

T, N = 480, 17
H = (2.35 / np.sqrt(12)) * T**-.2 * N**-.1
TH = T * H
FIG = WK4 / "figures"
FORMULA_PNG, KERNEL_PNG = FIG / "bandwidth_formula_jkv.png", FIG / "kernel_weight_jkv.png"


def draw_formula():
    fig = plt.figure(figsize=(5.3, 1.0))
    fig.text(0.02, 0.5, rf"$h=\frac{{2.35}}{{\sqrt{{12}}}}\,T^{{-1/5}}N^{{-1/10}}={H:.3f}$", fontsize=34,
             va="center", color="#152033", math_fontfamily="stix")
    fig.savefig(FORMULA_PNG, dpi=200, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def draw_kernel():
    m = round(TH)
    d = np.linspace(-1.35 * m, 1.35 * m, 1201)
    k = np.where(np.abs(d / TH) <= 1, .75 * (1 - (d / TH) ** 2), 0)
    plt.rcParams.update({"font.family": "Arial", "font.size": 16})
    fig, ax = plt.subplots(figsize=(13.2, 7.06))
    fig.patch.set_facecolor("#FBFBF9")
    ax.set_facecolor("#FBFBF9")
    ax.plot(d, k, color="#2B78D6", lw=3)
    ax.fill_between(d, k, color="#2B78D6", alpha=.15)
    ax.axvline(0, color="#3D3D3D", lw=1.2)
    for s in (-TH, TH):
        ax.axvline(s, color="#555555", lw=1, ls=":")
    ax.text(0, .775, "month being\nestimated", ha="center", fontsize=15)
    ax.annotate(f"±{m} months\n(bandwidth window)", xy=(TH, .3), xytext=(TH + .06 * m, .44), fontsize=15,
                color="#555555", arrowprops=dict(arrowstyle="->", color="#555555", lw=1.3))
    ax.set(xlim=(d[0], d[-1]), ylim=(0, .85), xlabel="Months from the month being estimated", ylabel=r"Kernel weight  $K(u)$",
           title=f"Epanechnikov kernel weight by distance in months (JKV baseline: T = {T}, N = {N})")
    ax.title.set_ha("left"); ax.title.set_x(0)
    ax.grid(True, color="#E4E4E0", lw=.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#BBBBBB")
    ax.tick_params(colors="#888888", labelsize=16)
    ax.title.set_fontsize(19)
    fig.tight_layout()
    fig.savefig(KERNEL_PNG, dpi=100, facecolor=fig.get_facecolor())
    plt.close(fig)


def slide_with(prs, key):
    hits = [s for s in prs.slides if any(sh.has_text_frame and key in sh.text_frame.text for sh in s.shapes)]
    assert len(hits) == 1, f"'{key}' matched {len(hits)} slides"
    return hits[0]


def replace_run_text(slide, old, new):
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if old in r.text:
                    r.text = r.text.replace(old, new)
                    return
    raise AssertionError(f"text not found: {old!r}")


def replace_picture(slide, name, png, keep="height"):
    pic = next(sh for sh in slide.shapes if sh.name == name)
    left, top, width, height = pic.left, pic.top, pic.width, pic.height
    pic._element.getparent().remove(pic._element)
    kw = {"width": width} if keep == "width" else {"width": width, "height": height}
    slide.shapes.add_picture(str(png), left, top, **kw)


def replace_notes(slide, pairs):
    tf = slide.notes_slide.notes_text_frame
    txt = tf.text
    for old, new in pairs:
        assert old in txt, f"note text not found: {old!r}"
        txt = txt.replace(old, new)
    tf.text = txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--date", default="29 September 2026")
    ap.add_argument("--force", action="store_true", help="overwrite even if OUT was edited and saved in PowerPoint")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists() and not a.force:
        base = Presentation(WK4.parent / "wk3/cc/treasury_pca.pptx").core_properties
        cur = Presentation(out).core_properties
        if (cur.revision, cur.modified) != (base.revision, base.modified):
            raise SystemExit(f"{out} was saved in PowerPoint (revision {cur.revision}, modified {cur.modified}); "
                             "not overwriting manual edits. Copy them into the build scripts, or rerun with --force.")
    draw_formula(); draw_kernel()
    prs = Presentation(a.src)
    th, hs = f"{TH:.0f}", f"{H:.3f}"

    title = slide_with(prs, "RESEARCH UPDATE")
    replace_run_text(title, "11 September 2026", a.date)

    s8 = slide_with(prs, "Global and local factor models")
    replace_run_text(s8, "from all 240 months.", f"from all {T} JKV months.")
    replace_run_text(s8, "h ≈ 0.171, or about 41 months on either side.",
                     f"JKV (T = {T}, N = {N}): h ≈ {hs}, about {th} months on either side (each panel uses its own h).")
    replace_picture(s8, "Picture 32", FORMULA_PNG, keep="width")
    replace_notes(s8, [("全局 PCA 在全部240个月上只估计一次载荷。", f"全局 PCA 在全部样本上只估计一次载荷，JKV是{T}个月。"),
                       ("基准带宽约为0.171，相当于单侧约41个月。", f"JKV的带宽约为{hs}，相当于单侧约{th}个月；每个面板和窗口都按自己的T和N计算带宽。"),
                       ("Global PCA estimates one loading vector from all 240 months.",
                        f"Global PCA estimates one loading vector from the whole sample ({T} months for JKV)."),
                       ("The baseline bandwidth is about 0.171, or roughly 41 months on either side.",
                        f"For JKV the bandwidth is about {hs}, roughly {th} months on either side; each panel and window uses its own h.")])

    s9 = slide_with(prs, "How the bandwidth weights nearby months")
    replace_run_text(s9, "≈ 0.171 from Silverman’s rule → T·h ≈ 41 months either side (chart, right)",
                     f"≈ {hs} from Silverman’s rule → T·h ≈ {th} months either side for JKV (chart)")
    replace_run_text(s9, "exactly zero at ±41 months", f"exactly zero at ±{th} months")
    replace_run_text(s9, "Every one of the 240 local estimates", f"Every one of the {T} JKV local estimates")
    replace_picture(s9, "Picture 20", KERNEL_PNG, keep="both")
    replace_notes(s9, [("在±41个月处恰好降到零", f"以JKV为例，在±{th}个月处恰好降到零"),
                       ("exactly zero at ±41 months", f"exactly zero at ±{th} months for JKV")])
    prs.save(a.out)
    print(f"saved {a.out}: date '{a.date}', JKV h = {hs}, T·h = {th} months")


if __name__ == "__main__":
    main()
