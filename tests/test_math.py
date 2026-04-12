import math
import sys
from pathlib import Path

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.math import collapse_evidence_wave, collapse_factor, quantum_superposition_state


def test_quantum_state_uses_effect_size_signal_strength():
    near_null = quantum_superposition_state(effect_size=1.01, std_error=0.1, bias_probability=0.2)
    strong_effect = quantum_superposition_state(effect_size=0.50, std_error=0.1, bias_probability=0.2)

    assert not np.allclose(near_null, strong_effect)

    _, near_null_entropy = collapse_evidence_wave([near_null], [1.0])
    _, strong_effect_entropy = collapse_evidence_wave([strong_effect], [1.0])

    assert strong_effect_entropy < near_null_entropy


@pytest.mark.parametrize(
    ("effect_size", "std_error", "bias_probability"),
    [
        (0.0, 0.1, 0.2),
        (-1.0, 0.1, 0.2),
        (0.8, 0.0, 0.2),
        (0.8, -0.1, 0.2),
        (0.8, 0.1, -0.1),
        (0.8, 0.1, 1.1),
    ],
)
def test_quantum_state_rejects_invalid_inputs(effect_size, std_error, bias_probability):
    with pytest.raises(ValueError):
        quantum_superposition_state(effect_size, std_error, bias_probability)


def test_collapse_rejects_empty_inputs():
    with pytest.raises(ValueError):
        collapse_evidence_wave([], [])


def test_collapse_rejects_bad_weights():
    rho = quantum_superposition_state(effect_size=0.8, std_error=0.1, bias_probability=0.2)
    with pytest.raises(ValueError):
        collapse_evidence_wave([rho], [0.0])


def test_collapse_factor_is_bounded():
    value = collapse_factor(observer_validity=0.7, entropy=0.25)
    assert 0.0 <= value <= 1.0
    assert math.isclose(value, 0.525)
