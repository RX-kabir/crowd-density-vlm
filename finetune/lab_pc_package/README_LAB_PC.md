# Lab PC package

1. Put `finetune_code.zip` in `~/crowd/` (next to `JHU-CROWD++/`) and unzip it: `cd ~/crowd && unzip -q finetune_code.zip`.
2. Open the folder `~/crowd` in VS Code and start Claude Code there. It reads `CLAUDE.md` and follows it (install, smoke test, runs, reporting), asking you before every run that matters.
3. Or do it by hand with `finetune/LAB_PC.md`.

The Hugging Face login is always done by you, in the terminal: `bash ~/crowd/finetune/lab_pc.sh login`.
