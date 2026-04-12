import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core import pipeline


def test_run_pipeline_writes_to_requested_output(tmp_path, monkeypatch):
    destination = tmp_path / "nested" / "collapsar_results.json"
    monkeypatch.chdir(tmp_path)

    payload = pipeline.run_pipeline(output_path=destination)
    js_destination = destination.with_suffix(".js")

    assert destination.exists()
    assert js_destination.exists()
    assert payload["audit"]["output_path"] == str(destination)
    assert payload["audit"]["output_js_path"] == str(js_destination)

    persisted = json.loads(destination.read_text(encoding="utf-8"))
    assert persisted["audit"]["source_reviews"] == 5
    assert len(persisted["data"]) == 5
    assert "__COLLAPSAR_DATA__" in js_destination.read_text(encoding="utf-8")


def test_run_pipeline_default_output_is_repo_local(tmp_path, monkeypatch):
    destination = tmp_path / "captured" / "results.json"
    foreign_cwd = tmp_path / "elsewhere"
    foreign_cwd.mkdir()
    monkeypatch.setattr(pipeline, "DATA_PATH", destination)
    monkeypatch.setattr(pipeline, "JS_DATA_PATH", destination.with_suffix(".js"))
    monkeypatch.chdir(foreign_cwd)

    payload = pipeline.run_pipeline()

    assert destination.exists()
    assert payload["audit"]["output_path"] == str(destination)
    assert Path(payload["audit"]["output_js_path"]).exists()


def test_pipeline_output_contract(tmp_path):
    payload = pipeline.run_pipeline(output_path=tmp_path / "out.json")

    assert payload["audit"]["methodology"] == pipeline.METHODOLOGY
    assert len(payload["data"]) == 5
    assert payload["audit"]["output_js_path"].endswith(".js")

    for review in payload["data"]:
        classical = review["classical_hr"]
        collapsed = review["quantum_collapsed_hr"]

        assert review["trials_count"] >= 1
        assert 0.0 <= review["von_neumann_entropy"] <= 1.0
        assert 0.0 <= review["observer_validity"] <= 1.0
        assert 0.0 <= review["collapse_factor"] <= 1.0

        if classical < 1.0:
            assert classical <= collapsed <= 1.0
        else:
            assert 1.0 <= collapsed <= classical


def test_run_pipeline_rejects_empty_review_bundle(tmp_path):
    with pytest.raises(ValueError):
        pipeline.run_pipeline(reviews=[], output_path=tmp_path / "out.json")
