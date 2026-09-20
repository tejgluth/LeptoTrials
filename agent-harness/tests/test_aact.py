import csv
from datetime import date
from pathlib import Path

import pytest
from conftest import table_files

from leptotrials_harness.aact import TABLES, import_aact
from leptotrials_harness.validation import load_round


def test_snapshot_import_keeps_population_and_cohorts(tmp_path):
    source = tmp_path / "source"
    table_files(source)
    output = tmp_path / "frozen"
    result = import_aact(source, date(2017, 10, 17), "round_01", output, "Synthetic AACT fixture")
    assert result["universe"] == 3 and result["candidates"] == 2
    manifest, trials, truth = load_round(Path(result["manifest"]))
    assert truth == []
    assert trials[0].eligibility.population.endswith("— stable.")
    assert trials[0].eligibility.raw_text == "Inclusion Criteria:\nGeneral criteria"
    assert trials[1].arms_and_cohorts[0].intervention_names == ["Test intervention"]
    assert trials[1].interventions[0].arm_group_labels == ["Cohort C"]
    assert manifest["snapshot_source"]["snapshot_studies_scanned"] == 3
    assert len(manifest["snapshot_source"]["table_sha256"]) == len(TABLES)
    assert (output / "rounds/round_01/source_rows.json.gz").exists()


@pytest.mark.parametrize("future,duplicate", [(True, False), (False, True)])
def test_bad_snapshot_does_not_publish_ready_manifest(tmp_path, future, duplicate):
    source = tmp_path / "source"
    table_files(source, future, duplicate)
    with pytest.raises(ValueError):
        import_aact(source, date(2017, 10, 17), "round_01", tmp_path / "bad", "Synthetic fixture")
    assert not (tmp_path / "bad/manifests/round_01.json").exists()


def test_missing_protocol_table_raises(tmp_path):
    source = tmp_path / "empty"
    source.mkdir()
    with pytest.raises(ValueError, match="required protocol tables"):
        import_aact(source, date(2017, 10, 17), "round_01", tmp_path / "bad", "Synthetic fixture")


@pytest.mark.parametrize("future", [False, True])
def test_current_aact_date_columns_are_preserved_and_checked(tmp_path, future):
    source = tmp_path / "source"
    table_files(source)
    studies = source / "studies.txt"
    with studies.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="|"))
    for row in rows:
        row.pop("last_changed_date")
        row.pop("first_received_date")
        row["study_first_submitted_date"] = "2016-01-01"
        row["last_update_posted_date"] = "2018-01-01" if future else "2017-02-03"
    with studies.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="|")
        writer.writeheader()
        writer.writerows(rows)
    if future:
        with pytest.raises(ValueError, match="after the declared snapshot"):
            import_aact(source, date(2017, 10, 17), "round_01", tmp_path / "bad", "Synthetic")
    else:
        result = import_aact(source, date(2017, 10, 17), "round_01", tmp_path / "good", "Synthetic")
        manifest, trials, _ = load_round(Path(result["manifest"]))
        assert trials[0].last_update_date == "2017-02-03"
        assert manifest["snapshot_source"]["studies_without_source_dates"] == 0


def test_unknown_date_columns_fail_validation(tmp_path):
    source = tmp_path / "source"
    table_files(source)
    studies = source / "studies.txt"
    text = studies.read_text().replace("first_received_date", "unknown_first_date")
    studies.write_text(text.replace("last_changed_date", "unknown_last_date"))
    with pytest.raises(ValueError, match="source date columns"):
        import_aact(source, date(2017, 10, 17), "round_01", tmp_path / "bad", "Synthetic")
