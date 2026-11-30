# FYR PRIMA

A QLoRA adapter for **Qwen/Qwen3-1.7B** (Apache-2.0) - the small, fast sibling of
ash-prime, built for the same voice: direct, honest, answer first.

## Versions

| Version | Corpus | Base | Records | Epochs | Steps | Train loss | Trained |
|---|---|---|---|---|---|---|---|
| v1 (run42) | 3 small teachers, Colab T4 | Qwen3-1.7B | 210 | 2 | 54 | 1.0237 | 2026-11-29, 178.8 s |
| v2 | one large vLLM teacher, Kaggle 2x T4 | Qwen3-1.7B | 1350 target | 2 | - | - | pending |

v1 numbers are from training/manifest.json (real: 178.8 s train, global_step 54,
train_loss 1.0237133767869737, seed 29, lr 2e-4, r16/alpha32/dropout 0.05).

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

    python scripts/fetch_adapter.py --out ./adapter

Pulls vectolith/fyr-prima-adapter-v2 from Kaggle and verifies SHA-256 before unpacking.

## Provenance

- Pipeline: https://github.com/vectolith/distillation-lab
- Run42 archive: distillation-lab/runs/run42-colab/
- Base license: Apache-2.0 (Qwen3-1.7B).
