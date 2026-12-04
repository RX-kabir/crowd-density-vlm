# Gemini 3.8 Flash (medium reasoning effort), through OpenRouter

The same six conditions as every other model (5-shot / zero-shot / zero-shot + density definition, each as Experiment A and B), built from the same generator as the Claude notebooks, so that the structure, the prompts and the evaluation cells are identical.

```
gemini/
├── Five_Shot/             Gemini_ExperimentA.ipynb, Gemini_ExperimentB.ipynb          (+ *_Pilot.ipynb)
├── Zero_Shot/             Gemini_ExperimentA_ZeroShot.ipynb, ..._B_ZeroShot.ipynb      (+ *_Pilot.ipynb)
└── Zero_Shot_Density/     Gemini_ExperimentA_ZeroShot_DensityDef.ipynb, ..._B_...      (+ *_Pilot.ipynb)
```

**Status:** notebooks generated and tested offline with a mock of the OpenRouter API (all 12 notebooks pass, including retry, resume-after-crash and bad-key scenarios). **Not yet run for real.**

## How to run (Colab, CPU runtime)
1. Put `Phase5_Input.zip` in `MyDrive/CrowdDensityResearch/` and add the Colab **Secret** `OPENROUTER_API_KEY` (create a *new* OpenRouter key for this; never paste a key into a notebook cell or a chat).
2. Run the **pilot** notebook of a condition (25 images). It prints a GO / NO-GO verdict, the reasoning tokens per request, the providers used and the projected cost of the full run.
3. If GO, run the **final** notebook (`Gemini_Experiment*.ipynb`): all cells down to **9a-1**, then **9a-2** with `CONFIRM_FULL_RUN = True`. It runs the 1,600 requests 8 at a time and appends every answer to a file on Drive the moment it arrives.
4. If Colab disconnects or you stop the cell: run the setup cells and **9a-1**, then **9a-2** again; only the missing requests are made.
5. **9b** assembles the CSV (`gemini_experiment_*.csv`). When it says 1600/1600, run the evaluation cells (10-12) and send the two CSVs (`gemini_experiment_*.csv` and `*_evaluated.csv`).
6. Only if 9b reports errors, cut-off (`max_tokens`) or unparseable rows: **9c** (re-runs just those rows), then 9b again.

## Settings
| | |
|---|---|
| Model | `google/gemini-3.8-flash` (OpenRouter slug; Google's `gemini-3.8-flash`) |
| Reasoning | `reasoning: {"effort": "medium"}` (the model's default thinking level) |
| `max_tokens` | 16,000 (includes reasoning; a cap, not a cost) |
| Sampling | none sent (as for GPT and Claude, runs are **not deterministic**; the open-source runs used greedy decoding) |
| Images | `thumbnail((512, 512))`, JPEG quality 95, base64 `image_url` data URLs, placed before the text in each user turn |
| Calls | ordinary Chat Completions calls, 8 in parallel, back-off on 429 / 5xx, stop after 25 consecutive failures |
| Prices used | $0.75 / $3.75 per million input / output tokens (introductory standard price until 2026-12-31; $1.50 / $7.50 afterwards; verify on OpenRouter). Output includes reasoning tokens. |
| Prompt text | character-identical to the GPT / Claude / open-source prompts (checked programmatically) |

## Differences from the Claude and GPT notebooks
- **No Batch API.** Gemini 3.8 Flash has a 50% batch price on OpenRouter ($0.375 / $1.875), but OpenRouter's Batch API accepts only public https image URLs and rejects base64 images (except for allow-listed accounts). Uploading the dataset images to a public host was not done, so the full run uses ordinary calls at the standard price, i.e. about **twice the batch price**.
- **Resumable by design:** every answer is appended to `gemini_raw_<cond>_<hash>.jsonl` on Drive as it arrives; there is no batch state to lose.
- **Reasoning tokens are reported separately** (`reason_tok`, as for GPT), and the CSVs also contain `provider` (which Google endpoint served the call, as OpenRouter routes between providers) and `cost_usd` (cost reported by OpenRouter).
- **Stop reasons** (`stop` = `end_turn`, `length` = `max_tokens`, `content_filter` = `refusal`) are stored in `status`; anything other than `end_turn` is also written to `incomplete`.
- Provider routing is left at OpenRouter's default (not pinned); the `provider` column records what was used.

## Files written (to `MyDrive/CrowdDensityResearch/VLM_Results/`)
`gemini_experiment_<A|B>[_zeroshot[_densitydef]].csv` (raw responses), the same with `_evaluated.csv` (adds ground truth), `gemini_raw_<cond>_<hash>.jsonl` (every call) and, from the pilots, `gemini_pilot_report_<cond>.csv`.
