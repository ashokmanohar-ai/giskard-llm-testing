from giskard_testing.comparison import compare_prompts


def test_prompt_comparison_uses_identical_records(service):
    rows = compare_prompts(
        service,
        [
            {
                "id": "C01",
                "question": "What is the refund period?",
                "prohibited": ["90 days"],
            }
        ],
    )
    assert rows[0].id == "C01"
    assert not rows[0].critical_regression
    assert rows[0].baseline_latency_ms >= 0

