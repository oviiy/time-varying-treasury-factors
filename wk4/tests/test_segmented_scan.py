import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "wk4/scripts"))
from segmented_scan import segmented_scan


def fake(breaks):
    # Reject iff the window [s, e) straddles a true break b (s < b <= e-1).
    return lambda s, e: {"reject": any(s < b <= e - 1 for b in breaks)}

segs = segmented_scan(450, fake([150, 300]), min_window=100)
assert [g["break_month"] for g in segs] == [150, 300, None]
assert [g["start"] for g in segs] == [0, 150, 300]
assert not any(g["rejected_at_min_window"] for g in segs)
assert segs[0]["trajectory"][-1]["end"] == 151

# No break: one segment, full trajectory, no break month
segs = segmented_scan(250, fake([]), min_window=100)
assert len(segs) == 1 and segs[0]["break_month"] is None and len(segs[0]["trajectory"]) == 151

# Break inside the first minimum window -> flagged as a window-edge artefact
segs = segmented_scan(300, fake([50]), min_window=100)
assert segs[0]["rejected_at_min_window"] and segs[0]["break_month"] == 99

# Batched evaluation gives the same answer as sequential evaluation
seq = segmented_scan(450, fake([150, 300]), min_window=100)
bat = segmented_scan(450, fake([150, 300]), min_window=100, batch=7)
assert [g["break_month"] for g in seq] == [g["break_month"] for g in bat]
print("test_segmented_scan OK")
