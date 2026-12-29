from scripts.postprocess import clean_record, strip_think


def test_strip_empty_think_block():
    cleaned, leaked = strip_think("<think>\n\n</think>\n\nFinal answer")
    assert leaked is True
    assert cleaned == "Final answer"


def test_strip_nonempty_think_block():
    cleaned, leaked = strip_think("<think>private reasoning</think>Final answer")
    assert leaked is True
    assert cleaned == "Final answer"


def test_strip_qwen_thought_token_block_not_only_its_markers():
    cleaned, leaked = strip_think(
        "<|start_of_thought|>private reasoning<|end_of_thought|>Final answer"
    )
    assert leaked is True
    assert cleaned == "Final answer"


def test_strip_unterminated_thought_token_block():
    cleaned, leaked = strip_think(
        "Prefix<|start_of_thought|>private reasoning without an end marker"
    )
    assert leaked is True
    assert cleaned == "Prefix"


def test_strip_unterminated_think_tag():
    cleaned, leaked = strip_think("Prefix<think>private reasoning without a closing tag")
    assert leaked is True
    assert cleaned == "Prefix"


def test_plain_answer_is_unchanged():
    text = "A plain answer with no reasoning markup."
    assert strip_think(text) == (text, False)


def test_clean_record_returns_a_copy_and_preserves_other_fields():
    source = {"prompt": "question", "response": "<think></think>answer", "score": 1}
    cleaned, leaked = clean_record(source)
    assert leaked is True
    assert cleaned == {"prompt": "question", "response": "answer", "score": 1}
    assert source["response"] == "<think></think>answer"
