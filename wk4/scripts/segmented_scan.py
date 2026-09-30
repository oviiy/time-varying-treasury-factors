"""Advisor's multi-break definition (2026-09-24 meeting): grow a window from the segment
start until adding one more month rejects H0; that month is a break; restart there."""


def segmented_scan(n_obs, test_window, min_window=100, batch=1, mapper=map):
    segments, seg_start = [], 0
    while n_obs - seg_start >= min_window:
        trajectory, break_end = [], None
        ends = list(range(seg_start + min_window, n_obs + 1))
        for i in range(0, len(ends), batch):
            chunk = ends[i:i + batch]
            for e, result in zip(chunk, mapper(test_window, [seg_start] * len(chunk), chunk)):
                trajectory.append({"end": e, **result})
                if result["reject"]:
                    break_end = e
                    break
            if break_end is not None:
                break
        segments.append({
            "start": seg_start,
            "break_month": None if break_end is None else break_end - 1,
            "rejected_at_min_window": break_end == seg_start + min_window,
            "trajectory": trajectory,
        })
        if break_end is None:
            break
        seg_start = break_end - 1
    return segments
