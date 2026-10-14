import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from segmented_scan import segmented_scan


def fake(breaks, degenerate_below=0):
    # Reject iff the window [s, e) straddles a true break b (s < b <= e-1); windows shorter than
    # degenerate_below cannot be estimated (no rejection, stage "degenerate").
    def t(s, e):
        if e - s < degenerate_below:
            return {"reject": False, "stage": "degenerate", "p": None}
        return {"reject": any(s < b <= e - 1 for b in breaks), "stage": "screen", "p": 0.001}
    return t


def brk(segs):
    return [g["break_month"] for g in segs]


# Clean breaks well past the first window: retreat never fires.
segs = segmented_scan(450, fake([150, 300]), min_window=100)
assert brk(segs) == [150, 300, None] and [g["start"] for g in segs] == [0, 150, 300]
assert not any(g["rejected_at_min_window"] or g["retreated"] for g in segs)
assert segs[0]["trajectory"][-1]["end"] == 151

# No break: one segment, full trajectory.
segs = segmented_scan(250, fake([]), min_window=100)
assert len(segs) == 1 and segs[0]["break_month"] is None and len(segs[0]["trajectory"]) == 151

# Old rule (no retreat): a break inside the first window is reported at the window edge.
segs = segmented_scan(300, fake([10]), min_window=100, retreat=False)
assert segs[0]["rejected_at_min_window"] and segs[0]["break_month"] == 99

# Retreat: the break inside the first window is dated exactly, the stable stretch [0, 10) is kept as a
# segment, and the scan restarts at the break month (same convention as a forward break).
segs = segmented_scan(300, fake([10]), min_window=100, restart_min_window=12)
assert brk(segs) == [10, None] and [g["start"] for g in segs] == [0, 10]
assert segs[0]["retreated"] and not segs[0]["rejected_at_min_window"]
assert any(t.get("retreat") for t in segs[0]["trajectory"])
ends = [t["end"] for t in segs[0]["trajectory"]]
assert ends == sorted(ends)

# Retreat after a forward break: break at 80 found forward, break at 85 dated by retreat in the 12-month window.
segs = segmented_scan(300, fake([80, 85]), min_window=60, restart_min_window=12)
assert brk(segs) == [80, 85, None] and segs[1]["retreated"]

# Breaks far from any window edge are unaffected.
segs = segmented_scan(300, fake([80, 200]), min_window=60, restart_min_window=12)
assert brk(segs) == [80, 200, None] and not any(g["retreated"] for g in segs)

# Degenerate short windows: no evidence forward; the edge check uses the first testable window, and retreat stops
# at the degenerate boundary, leaving an unresolved edge instead of a false date.
segs = segmented_scan(300, fake([100, 103], degenerate_below=15), min_window=60, restart_min_window=2)
assert segs[1]["start"] == 100 and segs[1]["rejected_at_min_window"] and not segs[1]["retreated"]

# Batched evaluation gives the same answer as sequential evaluation.
for args in (dict(min_window=100), dict(min_window=100, restart_min_window=12)):
    for b in ([150, 300], [10], [80, 85]):
        assert brk(segmented_scan(450, fake(b), **args)) == brk(segmented_scan(450, fake(b), batch=7, **args))

# run_k (week 6): isolated rejections are ignored; a run of run_k rejections is dated at its first month.
def blips(breaks, blip):
    base = fake(breaks)
    def t(s, e):
        r = base(s, e)
        return {**r, "reject": r["reject"] or e in blip}
    return t
assert brk(segmented_scan(450, blips([300], {150, 151}), min_window=100)) == [149, 300, None]
assert brk(segmented_scan(450, blips([300], {150, 151}), min_window=100, run_k=3)) == [300, None]
segs = segmented_scan(450, blips([300], {150, 151}), min_window=100, run_k=3)
assert [t["end"] for t in segs[0]["trajectory"]][-1] == 303 and segs[0]["break_p"] == 0.001
# run_k = 1 is the original rule; a true break keeps rejecting, so run_k only waits, it does not move the date.
for b in ([150, 300], [10], [80, 85]):
    assert brk(segmented_scan(450, fake(b), min_window=100)) == brk(segmented_scan(450, fake(b), min_window=100, run_k=1))
assert brk(segmented_scan(450, fake([150, 300]), min_window=100, run_k=5)) == [150, 300, None]
assert brk(segmented_scan(450, fake([150, 300]), min_window=100, run_k=5, batch=7)) == [150, 300, None]
# A run cut off by the end of the data is no break.
assert brk(segmented_scan(300, fake([298]), min_window=100, run_k=5)) == [None]

print("test_segmented_scan OK")
