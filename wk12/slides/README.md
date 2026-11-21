# Week 12 short advisor deck

[Week12_Serial_Dependence_Update.pptx](Week12_Serial_Dependence_Update.pptx) has eight slides. It summarizes the Week 9 independent-error benchmark, the serial-correlation failure, Week 11 bandwidth and AR diagnostics, Week 12 conditional size/power improvement, the volatility-change limitation, and four directly relevant papers. It is separate from the earlier long handover deck.

Numbers are traceable to [the Chinese research log](../RESEARCH_LOG_ZH.md) and [the generated scorecard](../results/advisor_key_results.csv). Primary literature links are in slide 7 speaker notes. The new post-baseline Nelson–Siegel shape test is **not** the Su–Wang statistic; the deck does not present its power as a direct numerical comparison with Su–Wang.

The editable deck source is `build_wk12_deck.mjs`. It uses the bundled `@oai/artifact-tool` runtime. Set `PRESENTATIONS_SKILL_DIR`, `RUNTIME_PYTHON`, and `RUNTIME_NODE_MODULES` to the installed presentation skill and bundled workspace dependencies before running it.
