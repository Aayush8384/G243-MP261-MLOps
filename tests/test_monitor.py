import numpy as np
import pytest

from mp261.monitor import calculate_psi


def test_psi_zero_for_same_distribution():
    sample = np.arange(100)
    assert calculate_psi(sample, sample) == pytest.approx(0.0)


def test_psi_detects_shift_and_handles_empty_buckets():
    reference = np.arange(100)
    shifted = np.arange(50, 150)
    assert calculate_psi(reference, shifted) > 0.1


def test_psi_rejects_empty_sample():
    with pytest.raises(ValueError):
        calculate_psi([], [1, 2])
