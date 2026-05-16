import datetime
import json
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.math import collapse_evidence_wave, collapse_factor, quantum_superposition_state

DEFAULT_DATA_PATH = REPO_ROOT / "data" / "collapsar_results.json"
DEFAULT_JS_DATA_PATH = DEFAULT_DATA_PATH.with_suffix(".js")
DATA_PATH = DEFAULT_DATA_PATH
JS_DATA_PATH = DEFAULT_JS_DATA_PATH
METHODOLOGY = "E156 Quantum Meta-Analysis (2-state evidence density model)"

DEFAULT_REVIEWS = [
    {
        "id": "REV001",
        "name": "Statins in CHD",
        "trials": [
            {"name": "4S", "hr": 0.70, "se": 0.05, "rob_bias_prob": 0.10},
            {"name": "WOSCOPS", "hr": 0.69, "se": 0.06, "rob_bias_prob": 0.15},
            {"name": "CARE", "hr": 0.76, "se": 0.07, "rob_bias_prob": 0.20},
        ],
    },
    {
        "id": "REV002",
        "name": "Ivermectin for COVID",
        "trials": [
            {"name": "Trial_A", "hr": 0.20, "se": 0.15, "rob_bias_prob": 0.95},
            {"name": "Trial_B", "hr": 0.45, "se": 0.20, "rob_bias_prob": 0.85},
            {"name": "Trial_C", "hr": 0.95, "se": 0.10, "rob_bias_prob": 0.10},
        ],
    },
    {
        "id": "REV003",
        "name": "Aspirin Primary Prev",
        "trials": [
            {"name": "PHYSICIANS", "hr": 0.56, "se": 0.08, "rob_bias_prob": 0.25},
            {"name": "ASPREE", "hr": 0.96, "se": 0.05, "rob_bias_prob": 0.05},
            {"name": "ARRIVE", "hr": 1.05, "se": 0.06, "rob_bias_prob": 0.05},
        ],
    },
    {
        "id": "REV004",
        "name": "Menopausal Hormone Therapy",
        "trials": [
            {"name": "HERS", "hr": 1.28, "se": 0.07, "rob_bias_prob": 0.22},
            {"name": "WHI", "hr": 1.21, "se": 0.05, "rob_bias_prob": 0.12},
            {"name": "ESPRIT", "hr": 1.14, "se": 0.09, "rob_bias_prob": 0.18},
        ],
    },
    {
        "id": "REV005",
        "name": "Vitamin D Fracture Prevention",
        "trials": [
            {"name": "VITAL-Bone", "hr": 0.82, "se": 0.09, "rob_bias_prob": 0.30},
            {"name": "D-Health", "hr": 0.98, "se": 0.05, "rob_bias_prob": 0.12},
            {"name": "ViDA", "hr": 1.01, "se": 0.06, "rob_bias_prob": 0.10},
        ],
    },
]


def _display_path(path, default_path, relative_name):
    if Path(path).resolve() == default_path.resolve():
        return relative_name
    return str(path)


def _write_js_bundle(payload, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2)
    destination.write_text(f"window.__COLLAPSAR_DATA__ = {serialized};\n", encoding="utf-8")


def _validate_trial(trial):
    if trial["hr"] <= 0:
        raise ValueError("trial hazard ratios must be positive")
    if trial["se"] <= 0:
        raise ValueError("trial standard errors must be positive")
    if not 0.0 <= trial["rob_bias_prob"] <= 1.0:
        raise ValueError("trial bias probabilities must be between 0 and 1")


def _analyze_review(review):
    trials = list(review.get("trials", []))
    if not trials:
        raise ValueError("each review must contain at least one trial")

    density_matrices = []
    weights = []
    log_pool_numerator = 0.0
    log_pool_denominator = 0.0

    for trial in trials:
        _validate_trial(trial)
        weight = 1.0 / (trial["se"] ** 2)
        log_pool_numerator += weight * np.log(trial["hr"])
        log_pool_denominator += weight
        weights.append(weight)
        density_matrices.append(
            quantum_superposition_state(
                effect_size=trial["hr"],
                std_error=trial["se"],
                bias_probability=trial["rob_bias_prob"],
            )
        )

    classical_hr = float(np.exp(log_pool_numerator / log_pool_denominator))
    observer_validity, entropy = collapse_evidence_wave(density_matrices, weights)
    factor = collapse_factor(observer_validity=observer_validity, entropy=entropy)
    collapsed_hr = float(np.exp(np.log(classical_hr) * factor))

    return {
        "review_id": review["id"],
        "review_name": review["name"],
        "trials_count": len(trials),
        "classical_hr": classical_hr,
        "quantum_collapsed_hr": collapsed_hr,
        "von_neumann_entropy": entropy,
        "observer_validity": observer_validity,
        "collapse_factor": factor,
        "trials_data": trials,
    }


def run_pipeline(reviews=None, output_path=None):
    review_bundle = DEFAULT_REVIEWS if reviews is None else list(reviews)
    if not review_bundle:
        raise ValueError("reviews must not be empty")

    destination = DATA_PATH if output_path is None else Path(output_path)
    js_destination = JS_DATA_PATH if output_path is None else destination.with_suffix(".js")
    data = [_analyze_review(review) for review in review_bundle]

    payload = {
        "audit": {
            "methodology": METHODOLOGY,
            "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
            "source_reviews": len(review_bundle),
            "output_path": _display_path(destination, DEFAULT_DATA_PATH, "data/collapsar_results.json"),
            "output_js_path": _display_path(js_destination, DEFAULT_JS_DATA_PATH, "data/collapsar_results.js"),
        },
        "data": data,
    }

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(f"{json.dumps(payload, indent=2)}\n", encoding="utf-8")
    _write_js_bundle(payload, js_destination)

    print(f"Evidence Collapsar pipeline complete: {len(data)} review bundles written.")
    return payload


if __name__ == "__main__":
    run_pipeline()
