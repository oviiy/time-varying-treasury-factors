Superseded 2026-10-14 after review: fixed T*h = 36 months (h > 0.5 in short windows, where the kernel's boundary
correction in tool/su_wang_monthly.py no longer normalises: weights sum to 0.93 at t = 60, 0.59 at t = 40) and fixed
h = 0.149 (only a factor 1-1.5 away from Silverman). Replaced by 0.5x and 1.5x Silverman (h <= 0.5). Kept for the record.
