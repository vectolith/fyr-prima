# FYR PRIMA

<p align="center"><img src="assets/logo/mark-512.png" width="160" alt="FYR PRIMA logo"></p>

A QLoRA adapter for **Qwen/Qwen3-1.7B** (Apache-2.0) - the small, fast sibling of
ash-prime, built for the same voice: direct, honest, answer first.

## Releases

| Release | Weights | Status |
|---|---|---|
| beta-1.0.0 | run42 adapter, 210 records | released, no grading artifact in repo (the 15/30 figure quoted elsewhere has no file behind it) |
| beta-2.0.0 | 1350-record corpus | released, weights verified loadable |

The release is a complete adapter directory, not a lone safetensors file:

    adapter_model.safetensors   adapter_config.json    SHA256SUMS.txt
    tokenizer.json              tokenizer_config.json  chat_template.jinja
    README.md (model card)      adapter-verification.json  (beta-2.0.0)

## Versions

Generated from training/manifest.json (beta 1.0.0) and eval/metrics.json (beta 2.0.0) by
`scripts/gen_tables.py` - do not hand-edit the table, rerun the script.

<!-- gen:versions -->
| Version | Base | Records | Epochs | Steps | Train loss | Train time | Run finished |
|---|---|---|---|---|---|---|---|
| beta 1.0.0 | Qwen/Qwen3-1.7B | 210 | 2 | 54 | 1.0237 | 178.8 s | not recorded |
| beta-2.0.0 | Qwen/Qwen3-1.7B | 1350 | 2.0000 | 322 | 1.1137 | 1946.3 s | 2026-12-01T15:31:04Z |
<!-- end:gen:versions -->

beta 1.0.0 numbers come from training/manifest.json (seed 29, lr 2e-4,
r16/alpha32/dropout 0.05).

beta 2.0.0 numbers come from eval/metrics.json, which now carries a run_id, the release tag
and the adapter sha256 published in that release's SHA256SUMS.txt.

beta 2.0.0 ships the same file set plus adapter-verification.json: loaded with peft 0.22.0
through PeftModel.from_pretrained on a meta-device Qwen3-1.7B, 392 tensors = 196 A/B pairs
over 28 layers, r16, alpha 32, dropout 0.05, all 196 module paths present in the base index,
digest df92c89ba3e5b84ca47b4c3b5a3406fb079e0cbc1b2ffed73734b42f12244daa. Its train loss and
grading were not recorded next to the weights, so neither is claimed.

## Eval status

- eval/run42-outputs.json has the 30 run42 responses. No scores were recorded for them, so
  no accuracy number is claimed.
- Known defect: **think-tag leakage** - responses sometimes contain an (often empty)
  think block that should have been stripped. The eval script in distillation-lab flags
  this mechanically as think_tag_leak on every v2 run.
- v2 grading has not been run. eval/v2-outputs.json and eval/v2-grades.json are what a
  grading run produces (eval/GRADING.md); neither file exists in this repo, so no score of
  any kind is claimed - not for the run42 transcript and not for "v2".
- Strip the think block before measuring anything: `scripts/postprocess.py` removes a
  think block (including the empty one this adapter emits) and reports whether it found one,
  so a leak is a defect you can count rather than text you have to eyeball.

## Load

    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel

    base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-1.7B",
                                                torch_dtype="float16", device_map="auto")
    model = PeftModel.from_pretrained(base, "path/to/adapter")
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-1.7B")

## Get the weights

Weights are release assets, not repository content - this repo keeps no safetensors file
(see .gitignore). Latest is beta-2.0.0.

    gh release download beta-2.0.0 -R vectolith/fyr-prima -D ./adapter-v2
    cd ./adapter-v2 && sha256sum -c SHA256SUMS.txt

    gh release download beta-1.0.0 -R vectolith/fyr-prima -D ./adapter-v1
    cd ./adapter-v1 && sha256sum -c SHA256SUMS.txt

scripts/fetch_adapter.py pulls the Kaggle mirror (default slug
vectolith/fyr-prima-adapter-v2 - no manifest entry points at it) and returns non-zero unless
every file listed in SHA256SUMS.txt verifies. The releases above are the source of truth.

## Provenance

- Pipeline: https://github.com/vectolith/distillation-lab
- Run42 archive: distillation-lab/runs/run42-colab/
- Base license: Apache-2.0 (Qwen3-1.7B). See NOTICE for the attribution that has to travel
  with any redistribution of the adapter or a merged/GGUF conversion.
- Corpus license: unset. Check each teacher in training/manifest.json before redistributing
  the records themselves.
