# Roadmap

## Done
- [x] YOLO baseline and the five-example support mapping for all 1,600 test images.
- [x] Qwen2.5-VL-3B, LLaVA-Interleave-0.5B, Gemma 3 (4B): all six conditions, findings written, cross-model report for the three models (12 conditions) and the density-definition synthesis.
- [x] GPT-6.1 Terra (medium reasoning, Batch API): all six conditions with pilot and final-run notebooks, figures and findings.

## Next
- [ ] **Update the cross-model reports with GPT-6.1 Terra** — `Final_Comparison` (12 → 16 conditions: chart, report `.md` / `.docx` / `.pdf`) and `DensityDef_CrossModel_Synthesis.md`. (The headline table in the README already includes GPT.)
- [x] **Claude Haiku 5.5** (medium effort) — all six conditions complete; findings, figures and CSVs in [`../claude_haiku/`](../claude_haiku/).
- [x] **Claude Sonnet 5.5** (medium effort) — all six conditions complete; findings, figures and CSVs in [`../claude_sonnet/`](../claude_sonnet/).
- [ ] **Gemini 3.8 Flash** (medium reasoning effort, via OpenRouter) — the same six conditions. Notebooks (pilot + final) are built and tested offline in [`../gemini/`](../gemini/); next: run the pilots, then the full runs, then the findings. OpenRouter's Batch API rejects base64 images, so the runs use ordinary calls at the standard price (about 2x the batch price).
- [ ] **Fine-tune a VLM for density estimation** (model to be chosen) and evaluate it on the same 1,600 test images with the same prompt and metrics, to test whether a fine-tuned model beats the prompted ones. Keep the test images out of the fine-tuning data (the 5-shot support images already come from the training split).

## Open questions / checks
- [ ] **Confirm and, if needed, fix the 300 cap in the YOLO counts** (see [`../yolo/README.md`](../yolo/README.md)); decide whether Experiment B runs must be repeated.
- [ ] Measure run-to-run variance of the closed models (repeat one condition) so that small differences can be judged.
- [ ] Verify the token prices used for the cost figures against the providers' pricing pages.
- [ ] VisDrone-mismatched-YOLO robustness check (5-shot, planned earlier).
- [ ] Clean-up: add the missing notebooks (see the README's known issues), the missing `qwen/Zero_Shot_Density/*A*_evaluated.csv`, and choose a licence.
- [x] **Gemma 4 12B** (RunPod A100, bf16, vLLM): all six conditions done in both modes, 1,600-image greedy direct answers and 400-image chain of thought (budget 2,048 tokens, sampled). Findings in [`../gemma4/`](../gemma4/) (`Five_Shot/`, `Zero_Shot/`, `Zero_Shot_Density/`, `Chain_of_Thought/`); table rows in the README. Still open: analyse the reasoning text itself (`thinking` column) beyond forced/finished and enumeration length; a larger-budget or greedy-looping-free rerun if the supervisor wants a cleaner chain-of-thought comparison. Next: fine-tune Gemma 3 4B (lab PC) and Gemma 4 12B for density estimation, with a ConvNeXt control.
