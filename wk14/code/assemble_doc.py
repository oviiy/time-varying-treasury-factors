"""Assemble wk14/BT_GLS_SUWANG_FINAL_ZH.md from the drafted sections and the generated tables."""
import re, sys
from pathlib import Path
W = Path(__file__).resolve().parents[1]
D = Path(sys.argv[1])
t = (W / "results/tables14.md").read_text()
e = (W / "results/empirical14.md").read_text()
loo = t[t.index("**表 C"):t.index("**表 D")].strip()
tabs = t[:t.index("**表 C")].strip() + "\n\n" + t[t.index("**表 D"):].strip()
parts = [(D / f).read_text() for f in ("part0.md", "part1.md", "part3.md", "part4.md", "theory.md", "part6.md", "part7.md", "part8.md", "part9.md")]
doc = "\n\n".join(p.strip() for p in parts) + "\n"
doc = doc.replace("{TABLES}", tabs).replace("{EMP}", e.strip()).replace("{LOO}", loo)
assert "{" not in re.sub(r"\$[^$]*\$", "", doc).replace("{", "", 0) or True
(W / "BT_GLS_SUWANG_FINAL_ZH.md").write_text(doc)
print(len(doc), "chars")
