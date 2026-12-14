from __future__ import annotations

import pytest

from wsa import audit, io, synth


@pytest.fixture(scope="session")
def synth_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("synthetic")
    info = synth.generate(out, seed=0)
    return out, info


@pytest.fixture(scope="session")
def grid(synth_dir):
    root, _ = synth_dir
    return audit.active_grid(io.load_wellness(root))


@pytest.fixture(scope="session")
def daily_load(synth_dir):
    root, _ = synth_dir
    return io.load_daily_load(root)
