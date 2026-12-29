#!/usr/bin/env python3
"""Strip Qwen3 think blocks from generated text.

The adapter leaks an (often empty) think block into its answers. Nothing in this repo
generates text, so this is the one place the stripping rule lives; call it from whatever
produces the responses, and count leaks instead of shipping them.

    from postprocess import strip_think, has_think
    answer, leaked = strip_think(raw)

CLI, for cleaning a transcript in place-safe fashion (writes a .clean.json copy):

    python3 scripts/postprocess.py eval/run42-outputs.json
"""
import json
import re
import sys
from pathlib import Path

#  ...  (possibly several, possibly nested whitespace only) plus the Qwen3
# end-of-thought marker, which some templates leave behind on its own.
THINK_RE = re.compile(r"<think\b[^>]*>.*?</think\s*>", re.DOTALL | re.IGNORECASE)
UNTERMINATED_THINK_RE = re.compile(r"<think\b[^>]*>.*$", re.DOTALL | re.IGNORECASE)
THOUGHT_TOKEN_BLOCK_RE = re.compile(
    r"<\|start_of_thought\|>.*?<\|end_of_thought\|>", re.DOTALL
)
UNTERMINATED_THOUGHT_TOKEN_RE = re.compile(r"<\|start_of_thought\|>.*$", re.DOTALL)
EOT_RE = re.compile(r"<\|end_of_thought\|>|<\|start_of_thought\|>")
SPACE_RE = re.compile(r"[ \t]{2,}")


def has_think(text: str) -> bool:
    return bool(
        THINK_RE.search(text)
        or UNTERMINATED_THINK_RE.search(text)
        or THOUGHT_TOKEN_BLOCK_RE.search(text)
        or EOT_RE.search(text)
    )


def strip_think(text: str) -> tuple[str, bool]:
    """Return (clean_text, leaked). leaked is True when a think block was removed."""
    if not text:
        return text, False

    # Count a leak whenever any think markup is present, empty or not: an empty block is
    # still a template/tokenizer bug worth measuring.
    leaked = has_think(text)
    if not leaked:
        return text, False

    clean = THINK_RE.sub("", text)
    clean = UNTERMINATED_THINK_RE.sub("", clean)
    clean = THOUGHT_TOKEN_BLOCK_RE.sub("", clean)
    clean = UNTERMINATED_THOUGHT_TOKEN_RE.sub("", clean)
    clean = EOT_RE.sub("", clean)
    clean = SPACE_RE.sub(" ", clean).strip()
    return clean, True


def clean_record(record: dict) -> tuple[dict, bool]:
    out = dict(record)
    text = out.get("response")
    if isinstance(text, str):
        out["response"], leaked = strip_think(text)
        return out, leaked
    return out, False


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[0], file=sys.stderr)
        print("usage: postprocess.py <outputs.json>", file=sys.stderr)
        return 1

    src = Path(argv[1])
    data = json.loads(src.read_text(encoding="utf-8"))

    if isinstance(data, list):
        records, out = data, []
    elif isinstance(data, dict) and isinstance(data.get("outputs"), list):
        records, out = data["outputs"], dict(data)
    else:
        print("no 'outputs' list in that file", file=sys.stderr)
        return 1

    cleaned, leaks = [], 0
    for rec in records:
        if isinstance(rec, dict):
            rec, leaked = clean_record(rec)
            leaks += leaked
        cleaned.append(rec)

    if isinstance(data, list):
        result = cleaned
    else:
        out["outputs"] = cleaned
        flags = dict(out.get("flag_counts") or {})
        flags["think_tag_leak"] = leaks
        out["flag_counts"] = flags
        result = out

    dest = src.with_suffix(".clean.json")
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{leaks}/{len(records)} responses had think markup; wrote {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
