# Gemma 4 12B with chain-of-thought (vLLM on a Colab A100)

The same six conditions as every other model (5-shot / zero-shot / zero-shot + density definition, each as Experiment A and B), built from the same generator as the GPT, Claude and Gemini notebooks, so that the structure, the prompts and the evaluation cells are identical. In every notebook the model **reasons first and then answers**; the reasoning text is saved in the CSV.

```
gemma4/
├── Five_Shot/             Gemma4_ExperimentA_CoT.ipynb, Gemma4_ExperimentB_CoT.ipynb                     (+ *_CoT_Pilot.ipynb)
├── Zero_Shot/             Gemma4_ExperimentA_ZeroShot_CoT.ipynb, ..._B_ZeroShot_CoT.ipynb                (+ *_CoT_Pilot.ipynb)
└── Zero_Shot_Density/     Gemma4_ExperimentA_ZeroShot_DensityDef_CoT.ipynb, ..._B_..._CoT.ipynb          (+ *_CoT_Pilot.ipynb)
```
12 notebooks: 6 conditions x (pilot + full run).

**Why vLLM.** A first pilot with the plain Hugging Face `generate()` loop (one image at a time) ran at about 10 tokens per second, every answer hit the 1,024-token limit (the model's reasoning counts the people one by one, so dense crowds need thousands of tokens) and the projection was about 44 GPU hours for one condition. vLLM runs many images at the same time on the same GPU. The model, prompts, images, metrics and CSV format are unchanged.

**Status: all 12 full runs are done** (on a RunPod A100, [`../gemma4_runpod/`](../gemma4_runpod/README.md): the same notebooks without Google Drive). Direct answers on all 1,600 images (greedy) and chain of thought on the fixed 400-image subset (sampled, 2,048-token budget) for each of the six conditions. Result CSVs are in the three condition folders (`gemma4_experiment_*[_zeroshot[_densitydef]][_cot][_evaluated].csv`); the raw generations (`gemma4_raw_*.jsonl`) were not copied into the repository.

## Results and findings
- [`Five_Shot/Gemma4_FiveShot_Findings.md`](Five_Shot/Gemma4_FiveShot_Findings.md), [`Zero_Shot/Gemma4_ZeroShot_Findings.md`](Zero_Shot/Gemma4_ZeroShot_Findings.md), [`Zero_Shot_Density/Gemma4_DensityDef_ZeroShot_Findings.md`](Zero_Shot_Density/Gemma4_DensityDef_ZeroShot_Findings.md): direct answers, 1,600 images, A and B, with figures `gemma4AB_*`, `gemma4ZS_AB_*`, `gemma4DD_AB_*`.
- [`Chain_of_Thought/Gemma4_ChainOfThought_Findings.md`](Chain_of_Thought/Gemma4_ChainOfThought_Findings.md): the six chain-of-thought runs on 400 images, paired with the direct answers on the same images, forced vs self-finished reasoning, figures `gemma4CoT_*`.
- [`../Final_Comparison/gemma4_direct_vs_cot_summary.md`](../Final_Comparison/gemma4_direct_vs_cot_summary.md): all metrics in one table; the direct rows are also in `all_conditions_summary.md`.

The sections below are the original build notes written before the runs; the 'Not verified' list is now answered by the findings documents.

## Do I need a GPU? Yes.
`google/gemma-4-12B-it` has 11.95B parameters: about 24 GB of weights in bf16 plus the KV cache and the images. A GPU with more than 30 GB is needed: **A100 40 GB** (recommended) or the Colab **G4** GPU. L4, T4 and the RTX 3090 are too small; the notebooks stop with a clear message.

## What the notebooks do
- Same prompts and same 1,600 test images as every other model. `THINKING = True` is already set in section 0.
- **Decoding for the reasoning runs is Google's recommended sampling** (`GREEDY = False`: temperature 1.0, top-p 0.95, top-k 64, fixed seed; not strictly deterministic). In the pilot (64 images, zero-shot + density definition, Experiment A) greedy decoding looped: only 4 reasonings finished by themselves, against 13 with sampling (budget 2,048 tokens in both). The **direct-answer mode (`THINKING = False`) is always greedy**, like the other models. State this in the write-up.
- **Reasoning budget** (`FORCE_ANSWER = True`, `BUDGET_TOKENS = 2048`). A first vLLM pilot showed the model counting for thousands of tokens: 57 of 64 images hit the 6,144-token limit with no answer (even images with about 10 people, so greedy decoding probably loops), which would have cost about 46 units per condition for 11% usable answers. Now the model reasons freely for at most `BUDGET_TOKENS` tokens; if its reasoning is not finished by then, the reasoning is closed ("I have to stop here and give my final answer now, based on what I have seen so far." + the end-of-thought marker) and the model writes its answer (at most 96 more tokens). These images get **`reasoning_forced = True`** in the CSV (the closing sentence is part of the saved `thinking` text), so the reasoning that finished by itself can be analysed separately. Every image gets a parsed answer and the cost is bounded.
- `FORCE_ANSWER = False` gives free reasoning up to `MAX_NEW_TOKENS` (6,144): answers that are cut off stay empty and are flagged `incomplete`; section 9c can re-run them with a larger limit (`RERUN_MAX_NEW_TOKENS`, up to about 12,000; `MAX_MODEL_LEN` is 16,384).
- The count and density are parsed from the **final answer only**. The reasoning is saved separately.
- CSV columns: the usual ones plus **`thinking`** (the reasoning text) and **`reason_tok`** (number of reasoning tokens); `raw_response` is the final answer only. The raw model output (with the special tokens) is kept in `gemma4_raw_*.jsonl` on Drive.
- Result files end in `_cot`: `gemma4_experiment_*_cot.csv` and `*_cot_evaluated.csv`.
- Setting `THINKING = False` in section 0 runs the same notebook as a **direct-answer baseline** (greedy, short answer; result files without `_cot`). With vLLM this is very cheap (1,600 short answers, about 10-15 minutes including loading) and it is the run that is directly comparable with the other models.

## How to run (Colab, A100 or G4 runtime)
1. Put `Phase5_Input.zip` in `MyDrive/CrowdDensityResearch/`. Add a Colab Secret `HF_TOKEN` only if Hugging Face asks for access to the model.
2. Runtime > Change runtime type > **A100 GPU** (or G4).
3. Open the **pilot** of one condition (start with `Zero_Shot_Density/..._A_..._CoT_Pilot.ipynb`) and run all cells. **First time only:** section 3 installs a vLLM build with Gemma 4 12B support (several minutes) and then the Colab session restarts by itself ("session crashed" is expected). **Run all again from the top**; the install cell is then skipped. Loading the model takes another 5-10 minutes (24 GB download).
4. The pilot runs the same 64 images **twice: greedy decoding, then Google's sampling** (a progress bar shows the speed). For each it prints the parse rate, how many reasonings finished by themselves and how many were closed by the budget, the density accuracy of each group, tokens per image, throughput and the projected GPU hours and compute units, then an example of a reasoning (and the last 500 characters of a forced one, to see whether it loops) and a GO / NO-GO verdict. Send me that output; the comparison of the two decodings decides which one the full runs use.
5. If the verdict is GO, open the **full** notebook of the same condition. Set `CONFIRM_FULL_RUN = True` in the cell 9a-2 and run all cells. Answers are saved to Drive after every group of 128 images.
6. If Colab disconnects, run all again (after the restart): finished images are skipped. Then send me the two CSVs from `VLM_Results/`.
7. Repeat for the other conditions. **Disconnect the runtime as soon as you finish** (Runtime > Disconnect and delete runtime): compute units are used while connected, even when idle.

## What is run on which images (as agreed with the supervisor)
- **Direct-answer evaluation: all 1,600 test images**, all six conditions, exactly like the other models (`THINKING = False`, greedy).
- **Chain-of-thought: a fixed random subset of 400 test images** (`THINKING = True`; `N_COT_SAMPLE = 400`, seed `SUBSET_SEED = 42`), because reasoning is slow and costly. The subset is stratified by density class (Low 55 / Medium 79 / High 266, the same shares as the full test set) and is the same in all six conditions and in every session. The 400 images are part of the 1,600, so the direct and the reasoning answers can be compared image by image.
- Set `N_COT_SAMPLE = None` to run the reasoning on all 1,600 images.

## Suggested order (about 60 of the 200 units, estimates)
1. **5-shot pilot** (`Five_Shot/..._A_CoT_Pilot.ipynb`): checks the six-image prompts with the real processor (about 4 units). The pilot now runs 64 images of the subset in both decodings.
2. **Direct-answer evaluation, all six conditions, all 1,600 images**: the full notebooks with `THINKING = False` (about 15 minutes each, about 3 units each).
3. **Chain-of-thought on the 400-image subset, all six conditions** (budget 2,048, sampled): about 20-25 minutes of generation each (about 4-5 units, plus model loading).
4. Fine-tuning afterwards (separate notebooks).
First pilot results (64 images, zero-shot + density definition A): count and density parsed 100%; reasoning finished by itself in 4 (greedy) / 13 (sampled) of 64 images; density accuracy 64% (greedy) / 69% (sampled) on this sample (not significant; the always-High baseline is 66.4% on the full test set); projected 15-18 units per 1,600 images. **Caution for the analysis:** in forced answers the count is often just where the budget cut the enumeration ("..., 391, 392"), not a judgement of the image (true count 134, forced 392), so interpret the count metrics of the forced rows with care and report the finished-by-itself and forced groups separately.

## Compute units
Reasoning is the expensive part (hence the 400-image subset). The first pilot ran at about 650 generated tokens per second on an A100 (64 images at once). With a budget of 2,048 tokens each image costs at most about 2,150 tokens, i.e. very roughly 1.2 hours (about 15 units) per condition; the pilot gives the real projection (a conservative estimate: it includes the wait for the longest image). For the 400-image subset divide that by 4; multiply by six for all conditions. Keep a reserve for fine-tuning Gemma 4 12B (separate notebooks, later), or top up the units.

## Settings
| | |
|---|---|
| Model | `google/gemma-4-12B-it`, bf16, served by vLLM (offline `LLM` engine in the notebook) |
| Images | `thumbnail((512, 512))` as in all other runs; `max_soft_tokens = 280` visual tokens per image (allowed: 70, 140, 280, 560, 1120). Gemma 3 4B used a fixed 256 tokens per image. |
| Prompt | identical text to all other models; image before text in each user turn |
| Chat template | HF `apply_chat_template(..., add_generation_prompt=True, enable_thinking=True)`; the raw output is split into thought and answer on `<|channel>thought ... <channel|>` |
| Reasoning | `FORCE_ANSWER = True`, `BUDGET_TOKENS = 2048`, forced answer of at most 96 tokens; flag `reasoning_forced` in the CSV |
| Engine | `MAX_NUM_SEQS = 64` images at once, `MAX_MODEL_LEN = 16384`, `GPU_MEM_UTIL = 0.90`, `BATCH_SIZE = 128` images per saved group (speed settings only) |
| Out of memory | a failing group is retried one image at a time; 10 failures in a row stop the run |

## Differences from the earlier Gemma 3 4B runs
Gemma 3 4B was loaded in 4-bit and run with greedy decoding and no reasoning, on a different image-token setup (256 tokens per image). Gemma 4 12B here runs in bf16 with reasoning, so part of any difference between the two comes from precision, image tokenization and the reasoning, not only from the model size. There is no direct-answer run of Gemma 4 12B unless you set `THINKING = False`, so the effect of the reasoning alone cannot be separated.

## Not verified (check in the pilot)
- **The vLLM install on Colab.** The 12B model is only in a nightly vLLM build (`wheels.vllm.ai/nightly/cu129`); the install, the session restart and the CUDA/driver match are untested. If the install fails the cell prints the error: send it to me.
- That `AutoProcessor` (for the chat template) and vLLM agree on the image placeholder, including six images per request in the 5-shot notebooks.
- That vLLM accepts the per-request image-token budget for the 12B (if not, the notebook warns and continues with the default of 280).
- That the thinking markers (`<|channel>thought ... <channel|>`) arrive in the raw text as expected: the pilot prints an example of the reasoning; it should be clean and the answer should parse.
- **How well the forced answers work.** The model writes its answer right after a closing sentence in the middle of its reasoning. I could not test that on the real model: the pilot reports the parse rate and the density accuracy of forced and unforced images separately. The forced answers come from partial counting, so they may undercount.
- That the continuation prompt (original prompt + the generated reasoning + the closing sentence) tokenizes cleanly in vLLM.
- Sampling is used for the reasoning runs (see above); it is not strictly reproducible and differs from the greedy decoding of the other models, so say so in the write-up.
- That vLLM stops at `<turn|>` (the notebooks also stop on the tokenizer's EOS).
- At temperature 0 vLLM can differ very slightly between runs depending on the batch.

## Files written (to `MyDrive/CrowdDensityResearch/VLM_Results/`)
`gemma4_experiment_<A|B>[_zeroshot[_densitydef]]_cot.csv` (raw responses), the same with `_evaluated.csv` (adds ground truth), `gemma4_raw_<cond>_cot_<hash>.jsonl` (every generation, with the raw text) and, from the pilots, `gemma4_pilot_report_<cond>_cot.csv`.
