# Week 11: bandwidth and inference

This folder contains the work prompted by the advisor's 18 November bandwidth suggestion. The [research record](WEEK11_BANDWIDTH_AND_INFERENCE.md) gives the question, methods, results, and limits. Week 10's meeting analysis and earlier AR comparisons remain in [`wk10`](../wk10/README.md).

`results/` holds the full bandwidth grids, panel-level Monte Carlo outcomes, provenance, and figures. [`slides/Week11_Bandwidth_Update.pptx`](slides/Week11_Bandwidth_Update.pptx) is a copy of the Week 9 deck with six new Week 11 slides and two outdated bandwidth statements qualified. The Week 9 source deck and its style helper are frozen in `inputs/`; the original Week 9 files are not modified.

The new slides follow one reporting sequence: **25** defines the fixed factor fit and the test; **26** joins the Treasury literature to matched-data residuals; **27** compares held-out AR(0/1/2/3) residual prediction; **28** compares bootstrap size and power; **29** answers the advisor's bandwidth question; **30** reports the full selected-bandwidth check. Slide 27 is a residual prediction diagnostic, not a jointly estimated factor-plus-AR model.

The analysis reads the frozen yield data, reference paper, and shared Su–Wang implementation from `wk10/`; it does not duplicate those datasets as new observations. From the repository root:

```powershell
pip install -r wk10/requirements.txt python-pptx
python wk11/bandwidth_diagnostics.py
python wk11/bandwidth_truth_check.py --reps 60 --jobs 8
python wk11/bandwidth_size_power.py --reps 200 --boot 199 --jobs 8
python wk11/bandwidth_ar_bootstrap.py --reps 200 --boot 199 --jobs 8
python wk11/selected_bandwidth_bootstrap.py --reps 100 --boot 199 --jobs 8
python wk11/cv_boundary_check.py
python wk11/plot_bandwidth_inference.py
python wk11/build_bandwidth_update_slides.py
```

The simulation scripts resume from their panel-level JSONL files. The fixed-bandwidth results use `T=240`, 200 panels per size/power cell, and at most 199 bootstrap draws. The selected-bandwidth experiment uses 100 panels per cell and repeats blocked CV inside every bootstrap draw. Its finite-grid evidence still does not validate a real-data p-value or break date.
