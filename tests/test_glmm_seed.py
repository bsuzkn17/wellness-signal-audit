"""D1: the GLMM sensitivity fit is reproducible under a fixed seed."""
import numpy as np
import pytest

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


def _assert_same_state(a, b):
    assert a[0] == b[0]
    assert np.array_equal(a[1], b[1])
    assert a[2:] == b[2:]  # position, has_gauss, cached_gaussian


@pytest.fixture
def keep_global_numpy_state():
    saved = np.random.get_state()
    yield
    np.random.set_state(saved)


def test_fit_vb_seeded_fallback_restores_global_state(keep_global_numpy_state):
    class Fake:
        def fit_vb(self):
            return np.random.normal(size=3)

    np.random.seed(123)
    np.random.normal()  # leave has_gauss / cached_gaussian set, not just the key
    before = np.random.get_state()
    a = missingness._fit_vb_seeded(Fake(), 3)
    _assert_same_state(before, np.random.get_state())
    b = missingness._fit_vb_seeded(Fake(), 3)
    assert np.array_equal(a, b)
    _assert_same_state(before, np.random.get_state())


def test_fit_vb_seeded_restores_state_when_fit_raises(keep_global_numpy_state):
    class Boom(Exception):
        pass

    class Fake:
        def fit_vb(self):
            np.random.normal(size=5)  # consume the seeded stream before failing
            raise Boom("fit failed")

    np.random.seed(456)
    np.random.normal()
    before = np.random.get_state()
    with pytest.raises(Boom):
        missingness._fit_vb_seeded(Fake(), 9)
    _assert_same_state(before, np.random.get_state())
