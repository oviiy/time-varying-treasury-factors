# Week 10: serial dependence and the full-sample test

The [research plan and evidence](WEEK10_RESEARCH_PLAN_AND_EVIDENCE.md) is the single research record. It connects the 12 November meeting to the data checks, literature, simulations, interpretation, and remaining validation steps.

The `data/` and `references/` directories freeze the inputs used here. `results/` contains machine-readable tables, provenance, and figures. From the repository root, install `wk10/requirements.txt` and run the scripts below to reproduce the analysis:

```powershell
python wk10/diagnose_residuals.py
python wk10/compare_panels.py
python wk10/compare_modern.py
python wk10/ar_diagnostics.py
python wk10/ar_rolling_validation.py
python wk10/bootstrap_study.py --reps 200 --boot 199 --jobs 4
python wk10/oracle_statistic_calibration.py
python wk10/plot_bootstrap.py
python wk10/bandwidth_diagnostics.py
python wk10/bandwidth_truth_check.py
python wk10/bandwidth_size_power.py --reps 200 --boot 199 --jobs 4
python wk10/bandwidth_ar_bootstrap.py --reps 200 --boot 199 --jobs 4
python wk10/plot_bandwidth_inference.py
python wk10/build_bandwidth_update_slides.py
```

The [updated Week 9 deck](slides/Week10_Bandwidth_Update.pptx) adds five Week 10 slides to a copy of the original. The original Week 9 deck is unchanged. The bootstrap results are exploratory Monte Carlo evidence, not a validated empirical correction. The main document distinguishes observed residual persistence, simulated size and power, and conclusions that remain open.
