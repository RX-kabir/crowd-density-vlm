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
- [x] **Fine-tune a VLM for density classification only** (image in, Low/Medium/High out; no counts, no YOLO): Gemma 4 12B (RunPod A100) and Gemma 3 4B (lab PC), with a ConvNeXt control, evaluated on the same 1,600 test images. **Phase 1 (data and protocol) is done** in [`../finetune/`](../finetune/README.md): dataset audit (0 problems), fixed stratified split, shared metrics (verified against published numbers) and the prompted baselines to beat. **Phase 2 done, test set scored once per saved model** ([results](../finetune/comparison/Test_Results.md), [validation findings](../finetune/comparison/Gemma3_4B_FineTune_Findings.md)): test accuracy Gemma 3 4B LoRA 81.5% (sd 2.0, three seeds, 25% of the data) and 82.5% (sd 1.5, three seeds, all data; untuned 71.1%), ConvNeXt-tiny control 81.9% (sd 0.6, five seeds), best prompted model 78.9%; Gemma and ConvNeXt tie, more data helps Gemma little, but Gemma is better with only 454 images (81.5 vs 77.2); no mixing of the two. **Phase 3 done** (Gemma 4 12B on a RunPod A40, same protocol; [findings](../finetune/comparison/Gemma4_12B_FineTune_Findings.md)): test accuracy 83.2% (sd 0.5, 25% of the data) and 83.8% (sd 0.4, all data), three seeds each, untuned 74.8%. Not significantly ahead of Gemma 3 4B; ahead of ConvNeXt-tiny by 1.9 points with all data.

## Open questions / checks
- [ ] **Confirm and, if needed, fix the 300 cap in the YOLO counts** (see [`../yolo/README.md`](../yolo/README.md)); decide whether Experiment B runs must be repeated.
- [ ] Measure run-to-run variance of the closed models (repeat one condition) so that small differences can be judged.
- [ ] Verify the token prices used for the cost figures against the providers' pricing pages.
- [ ] VisDrone-mismatched-YOLO robustness check (5-shot, planned earlier).
- [ ] Clean-up: add the missing notebooks (see the README's known issues), the missing `qwen/Zero_Shot_Density/*A*_evaluated.csv`, and choose a licence.
- [x] **Gemma 4 12B** (RunPod A100, bf16, vLLM): all six conditions done in both modes, 1,600-image greedy direct answers and 400-image chain of thought (budget 2,048 tokens, sampled). Findings in [`../gemma4/`](../gemma4/) (`Five_Shot/`, `Zero_Shot/`, `Zero_Shot_Density/`, `Chain_of_Thought/`); table rows in the README. Reasoning with vs without the YOLO count: [`Gemma4_CoT_YOLO_Count_Effect.md`](../gemma4/Chain_of_Thought/Gemma4_CoT_YOLO_Count_Effect.md). Reasoning-text patterns: [`Gemma4_ReasoningPatterns.md`](../gemma4/Chain_of_Thought/Gemma4_ReasoningPatterns.md) (keyword counts; still open: a manual read of 20-30 stratified traces); a larger-budget or greedy-looping-free rerun if the supervisor wants a cleaner chain-of-thought comparison. The fine-tuning of Gemma 3 4B and Gemma 4 12B, with a ConvNeXt control, is done (see above).
