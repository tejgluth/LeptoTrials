from leptotrials_harness.metrics import calculate_metrics


def test_resolved_accuracy_excludes_abstentions_from_denominator():
    classes = {True: "LM_SPECIFIC", False: "LM_EXCLUDED", None: "AMBIGUOUS_REQUIRES_REVIEW"}
    records = [
        {"nct_id": "1", "result": {"is_lm_inclusive": True, "classification": classes[True]}},
        {"nct_id": "2", "result": {"is_lm_inclusive": False, "classification": classes[False]}},
        {"nct_id": "3", "result": {"is_lm_inclusive": None, "classification": classes[None]}, "requires_review": True},
    ]
    truth = [
        {"nct_id": "1", "is_lm_inclusive": True, "expert_classification": classes[True], "source_checked": True},
        {"nct_id": "2", "is_lm_inclusive": False, "expert_classification": classes[False], "source_checked": True},
        {"nct_id": "3", "is_lm_inclusive": True, "expert_classification": classes[True], "source_checked": True},
    ]
    metrics = calculate_metrics(records, truth)
    assert metrics["accuracy"] == 2 / 3
    assert metrics["resolved_accuracy"] == 1.0
