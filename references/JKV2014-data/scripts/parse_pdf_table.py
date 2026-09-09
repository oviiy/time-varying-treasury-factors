import fitz

pdf_path = r"C:\Users\junhu\Documents\research\yield_curve\JKV2014-SmoothDynamicFactorAnalysis.pdf"
page_idx = 12  # PDF page 13: contains Tables II and III

d = fitz.open(pdf_path)
page = d[page_idx]
blocks = page.get_text("dict")["blocks"]
rows = []
for b in blocks:
    if "lines" not in b:
        continue
    for line in b["lines"]:
        for s in line["spans"]:
            txt = s["text"].strip()
            if not txt:
                continue
            rows.append(
                (
                    round(s["bbox"][0], 1),
                    round(s["bbox"][1], 1),
                    s["font"],
                    round(s["size"], 1),
                    txt,
                )
            )

for r in sorted(rows):
    print(f"x={r[0]:7.1f} y={r[1]:7.1f} font={r[2]:30s} sz={r[3]:5.1f} | {r[4]}")
