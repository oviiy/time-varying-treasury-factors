# Week 12 research update (English)

[Week12_Research_Update_EN_Final.pptx](Week12_Research_Update_EN_Final.pptx) is a 15-slide, self-contained advisor deck. It follows the Week 9/11 cream, navy, teal, and Georgia style and includes typeset equations, yield-curve and empirical-test figures, and editable result charts.

The narrative follows the advisor's 12 November meeting and 18 November bandwidth suggestion: prioritize the full-sample test, diagnose residual serial correlation with rank fixed, vary bandwidth h, separate missing factors from genuine AR error in known-truth simulations, measure the effect on test size and power, fit AR(1)–AR(3), compare bootstrap repairs, then present the narrower Week 12 candidate and its stress tests. It closes with Treasury yield-factor literature and the remaining real-data inference decision. Speaker notes give data and paper sources rather than a talk script.

Exact simulation outputs and code are in [`../results/`](../results/) and [`../ns_shape_refined.py`](../ns_shape_refined.py). The deck source is [`build_wk12_research_update_en.mjs`](build_wk12_research_update_en.mjs); `assets/` contains original figures and formula images used by that source. The candidate on slides 9–11 is narrower than Su–Wang's general fixed-loading test; its power values are not directly comparable with the published Su–Wang table.
