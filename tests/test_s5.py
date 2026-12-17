"""S5 (deviation D7) on synthetic data with planted straight-liners."""

from __future__ import annotations

import pandas as pd
import pytest

from wsa import cli, features, ladder, s5
from wsa.privacy import check_output_dir


@pytest.fixture(scope="module")
def groups(grid):
    return s5.entropy_groups(grid)


def test_tertiles_are_balanced_and_ordered(groups):
    sizes = groups["group"].value_counts()
    assert set(sizes.index) == set(s5.GROUPS)
    assert sizes.max() - sizes.min() <= 1
    med = groups.groupby("group")["mean_entropy"].median()
    assert med["low"] < med["mid"] < med["high"]


def test_planted_straightliners_land_in_low_group(groups, synth_dir):
    _, info = synth_dir
    low = set(groups.loc[groups["group"] == "low", "player"])
    planted = set(info["straightliners"]) & set(groups["player"])
    assert planted and planted <= low


def test_stratified_metrics_shape_and_no_ids(grid, daily_load, groups):
    preds = ladder.run_predictions(features.build(grid, daily_load), exploratory=False)
    met, contrast = s5.stratified_metrics(preds, groups, n_boot=30)
    assert set(met["scheme"]) == set(s5.SCHEMES)
    assert set(met["group"]) == set(s5.GROUPS)
    assert "player" not in met.columns and "player" not in contrast.columns
    assert len(contrast) == 2
    # E1 on synthetic: persistence error is lowest where answers barely vary
    v5 = met[met["scheme"] == "V5"].set_index("group")
    assert v5.loc["low", "mae_B2_persistence"] < v5.loc["high", "mae_B2_persistence"]


def test_real_run_requires_approval(synth_dir, tmp_path, monkeypatch):
    import wsa.config
    import wsa.io

    root, _ = synth_dir
    fake = tmp_path / "subjective.zip"
    fake.write_bytes(b"x")
    # MD5 check passes, so the run must reach the --approved gate
    monkeypatch.setattr(wsa.config, "ARCHIVE_MD5", wsa.io.md5sum(fake))
    with pytest.raises(SystemExit, match="needs --approved"):
        cli.main(["s5", "--raw", str(root), "--out", str(tmp_path / "o"), "--archive", str(fake)])
    # A different file fails the MD5 check before the approval gate
    other = tmp_path / "other.zip"
    other.write_bytes(b"y")
    with pytest.raises(SystemExit, match="MD5"):
        cli.main(["s5", "--raw", str(root), "--out", str(tmp_path / "o2"), "--archive", str(other)])


def test_s5_cli_on_synthetic(synth_dir, tmp_path):
    root, _ = synth_dir
    out = tmp_path / "s5"
    cli.main(["s5", "--raw", str(root), "--out", str(out), "--synthetic", "--n-boot", "20"])
    assert (out / "figures" / "s5_by_group.png").exists()
    assert check_output_dir(out) == []
    assert pd.read_csv(out / "tables" / "s5_contrast.csv").shape[0] == 2
