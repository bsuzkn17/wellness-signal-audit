"""D1: the GLMM sensitivity fit is reproducible under a fixed seed."""
import numpy as np

from wsa import missingness


def test_fit_glmm_is_deterministic(grid, daily_load):
    table = missingness.build_table(grid, daily_load)
    assert missingness.fit_glmm(table, seed=0) == missingness.fit_glmm(table, seed=0)


def test_fit_vb_seeded_passes_rng_when_supported():
    class Fake:
        def fit_vb(self, rng=None):
            self.rng = rng
            return "res"

    fake = Fake()
    assert missingness._fit_vb_seeded(fake, 7) == "res"
    assert fake.rng == 7


def test_fit_vb_seeded_fallback_restores_global_state():
    class Fake:
        def fit_vb(self):
            return np.random.normal(size=3)

    np.random.seed(123)
    before = np.random.get_state()[1].copy()
    a = missingness._fit_vb_seeded(Fake(), 3)
    after = np.random.get_state()[1]
    b = missingness._fit_vb_seeded(Fake(), 3)
    assert np.array_equal(a, b)
    assert np.array_equal(before, after)
    assert np.array_equal(before, np.random.get_state()[1])
