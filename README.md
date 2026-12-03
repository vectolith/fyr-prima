# FYR PRIMA

<p align="center"><img src="assets/logo/mark-512.png" width="160" alt="FYR PRIMA logo"></p>

A QLoRA adapter for **Qwen/Qwen3-1.7B** (Apache-2.0) - the small, fast sibling of
ash-prime, built for the same voice: direct, honest, answer first.

## Releases

| Release | Weights | Status |
|---|---|---|
| beta-1.0.0 | run42 adapter, 210 records | released, graded 15/30 on the V1 rubric |
| beta-2.0.0 | 1350-record corpus | released, weights verified loadable |

The release is a complete adapter directory, not a lone safetensors file:

    adapter_model.safetensors   adapter_config.json    SHA256SUMS.txt
    tokenizer.json              tokenizer_config.json  chat_template.jinja
    README.md (model card)      adapter-verification.json  (beta-2.0.0)

## Versions

| Version | Corpus | Base | Records | Epochs | Steps | Train loss | Trained |
|---|---|---|---|---|---|---|---|
| beta 1.0.0 (run42) | 3 small teachers, Colab T4 | Qwen3-1.7B | 210 | 2 | 54 | 1.0237 | 2026-11-29, 178.8 s |
| beta 2.0.0 | 1350-record corpus, Qwen3-14B teacher | Qwen3-1.7B | 1350 | 2 | not recorded | not recorded | 2026-12-01 |

beta 1.0.0 numbers come from training/manifest.json (real: 178.8 s train, global_step 54,
train_loss 1.0237133767869737, seed 29, lr 2e-4, r16/alpha32/dropout 0.05).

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
- v2 grading is done by the assistant reading all 30 responses item by item; verdicts land
  in eval/v2-grades.json.

## Load

    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel

    base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-1.7B",
                                                torch_dtype="float16", device_map="auto")
    model = PeftModel.from_pretrained(base, "path/to/adapter")
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-1.7B")

## Get the weights

    gh release download beta-1.0.0 -R vectolith/fyr-prima -D ./adapter
    cd ./adapter && sha256sum -c SHA256SUMS.txt

scripts/fetch_adapter.py still pulls the run42 Kaggle mirror and verifies SHA-256 before
unpacking; the release above is the source of truth.

## Provenance

- Pipeline: https://github.com/vectolith/distillation-lab
- Run42 archive: distillation-lab/runs/run42-colab/
- Base license: Apache-2.0 (Qwen3-1.7B).
