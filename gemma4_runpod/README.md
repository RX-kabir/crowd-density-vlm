# Gemma 4 12B on RunPod (plain JupyterLab, no Google Drive)

The same 12 notebooks as in [`../gemma4/`](../gemma4/README.md) (same prompts, vLLM engine, reasoning budget, 400-image chain-of-thought subset, evaluation cells and CSV format), converted from Google Colab to a RunPod pod: files live in `/workspace` instead of Google Drive, the Hugging Face token comes from an environment variable, and costs are shown in dollars. **Tested offline with a fake vLLM, then run on a real RunPod A100 SXM pod: all 12 runs completed (results and findings in `../gemma4/`).** Read [`../gemma4/README.md`](../gemma4/README.md) for what each mode does.

## Which GPU (prices seen in the RunPod console)
| GPU | VRAM | $/hour | Use |
|---|---|---|---|
| **L40S** | 48 GB | **1.09** | **First choice** (cheapest comfortable fit) |
| RTX 6000 Ada | 48 GB | 1.09 | same price, fine |
| A40 | 48 GB | 0.59 | cheapest, but slower |
| A100 SXM | 80 GB | 2.19 | fastest / best stocked; use if the 48 GB cards are gone |
Not worth it: 24 GB cards (too small for bf16), 32 GB cards (too tight), RTX PRO 6000 (Blackwell: not checked with vLLM), H100 (overkill).
If your pod costs something else, change `GPU_USD_PER_HOUR` in the settings cell.

## Steps
1. **Account:** Load credits ($10 is thin, $15 is comfortable; see the budget below) and turn on MFA.
2. **Deploy a Pod:** choose the GPU above, the **RunPod PyTorch** template (CUDA 12.x, JupyterLab), On-Demand. Set **Container disk about 100 GB** and a **Volume disk about 50 GB** (mounted at `/workspace`, it keeps your files if you stop the pod). If the model turns out to be gated, add the environment variable `HF_TOKEN`.
3. **Open JupyterLab** (Connect > HTTP service port 8888).
4. **Data:** the notebooks download `Phase5_Input.zip` from Google Drive by themselves the first time (the Drive file `MyDrive/CrowdDensityResearch/Phase5_Input.zip` must be shared as **Anyone with the link** for that one download; its file ID is set in the section 1 cell as `DRIVE_FILE_ID`). After the first download the zip and the unpacked data stay in `/workspace`, so the other notebooks skip it. **Switch the Drive sharing back to Restricted afterwards.** (Uploading the zip through the JupyterLab Upload button also works, but a 130 MB upload can be cut off: check with `zipfile.is_zipfile`.) **Upload only the notebooks** (use the Upload button and select the notebook files).
5. Open the **pilot** `Zero_Shot_Density/Gemma4_ExperimentA_ZeroShot_DensityDef_CoT_Pilot.ipynb` and **Run > Run All Cells**. First time only: the install cell installs vLLM (several minutes), then the kernel restarts by itself (JupyterLab may say the kernel died: click Restart). **Run All again.** Model download (about 24 GB, into `/workspace/hf_cache`) and engine start take several more minutes. Send me the printed output.
6. **Full runs.** Upload the full notebook of one experiment (for example `Zero_Shot_Density/Gemma4_ExperimentA_ZeroShot_DensityDef_CoT.ipynb`). `CONFIRM_FULL_RUN = True` and the A100 price (`GPU_USD_PER_HOUR = 2.19`) are already set. **You only choose the mode in the first code cell:** `THINKING = False` = direct answers, greedy, all 1,600 images, like the other models (about 15-20 minutes); `THINKING = True` = chain-of-thought on the fixed 400-image subset (about 20 minutes). Then **Run > Run All Cells**. To run the other mode in the same notebook afterwards, change `THINKING` and use **Kernel > Restart Kernel and Run All Cells**. Suggested order: all six direct runs first, then the five-shot chain-of-thought pilot (`Five_Shot/..._A_CoT_Pilot.ipynb`), then the six chain-of-thought runs.
7. **Between notebooks: shut down the previous notebook's kernel** (Kernel > Shut Down Kernel). Two kernels cannot share the GPU memory, and the second notebook would fail.
8. **Download the results, one zip per experiment.** Every experiment has its own results folder, `/workspace/VLM_Results/<experiment>/` (`Five_Shot_A`, `Five_Shot_B`, `Zero_Shot_A`, `Zero_Shot_B`, `Zero_Shot_Density_A`, `Zero_Shot_Density_B`). It holds the CSVs of both modes (the chain-of-thought files end in `_cot`), the raw generations and the pilot files. The last cell of every full notebook (section 13) zips that folder into **`/workspace/Downloads/<experiment>_results.zip`**. In JupyterLab open the `Downloads` folder, right-click the zip > **Download**, and send me the zips (or just the `*_evaluated.csv` files inside). Run the last cell again after the second mode to refresh the zip.
9. **Stop the pod when you are done** (RunPod console > Stop, or Terminate if you want no storage charge at all; download your CSVs first): the GPU is billed per second while the pod runs, even idle.

## Budget (A100 SXM at about $2.21/hour; first pilot measured about 1,000-1,250 generated tokens per second)
- Chain-of-thought run on 400 images: about 12 minutes of generation, about $0.4-0.5.
- Direct run on 1,600 images: short answers, about 5-8 minutes of generation.
- Each notebook also needs 5-8 minutes to start the engine (the model is cached in `/workspace/hf_cache` after the first download).
- Twelve runs in total: about 3 hours, about $6-7. Watch the balance in the console.

## Differences from the Colab notebooks
- `/workspace` instead of Google Drive; results in `/workspace/VLM_Results`.
- Hugging Face cache in `/workspace/hf_cache` (survives stopping the pod). The vLLM install lives on the container disk: **if you Stop and later restart the pod, the install cell runs again** (several minutes).
- The install uses `uv pip install --python <the notebook's Python>` (the Colab version used `--system`).

## Not verified
- The vLLM install on a RunPod PyTorch template (CUDA driver, Python version) and on the L40S.
- Speed on the L40S: it has about the same compute as an A100 but about half the memory bandwidth, so I expect it to be 1.5-2 times slower than the A100 you used for the first pilot.
- Everything listed under "Not verified" in [`../gemma4/README.md`](../gemma4/README.md) (five-shot with six images, forced answers, etc.).
