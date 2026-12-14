from __future__ import annotations

import zipfile

import pandas as pd
import pytest

from wsa import config, io


def test_read_wide_parses_dates_and_players(synth_dir):
    root, info = synth_dir
    wide = io.read_wide(root, "wellness/readiness.csv")
    assert isinstance(wide.index, pd.DatetimeIndex)
    assert set(wide.columns) == set(info["players"])
    assert all(c.startswith(config.PLAYER_PREFIXES) for c in wide.columns)


def test_load_wellness_has_all_items(synth_dir):
    root, info = synth_dir
    table = io.load_wellness(root)
    assert set(config.WELLNESS_ITEMS) <= set(table.columns)
    assert table["player"].nunique() == len(info["players"])
    assert set(table["team"]) == {"TeamA", "TeamB"}


def test_excluded_folders_are_refused(synth_dir):
    root, _ = synth_dir
    with pytest.raises(io.ExcludedPathError):
        io.read_wide(root, "injury/injury.csv")
    with pytest.raises(io.ExcludedPathError):
        io.read_wide(root, "wellness/not_a_listed_file.csv")


def test_extract_skips_excluded_folders(synth_dir, tmp_path):
    root, _ = synth_dir
    archive = tmp_path / "subjective.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        for path in root.rglob("*"):
            if path.is_file():
                zf.write(path, "subjective/" + path.relative_to(root).as_posix())
    out = io.extract_archive(archive, tmp_path / "raw")
    assert (out / "wellness" / "readiness.csv").exists()
    assert not (out / "injury").exists()


def test_md5_mismatch_is_rejected(tmp_path):
    fake = tmp_path / "subjective.zip"
    fake.write_bytes(b"not the archive")
    with pytest.raises(ValueError):
        io.verify_archive(fake)


def test_sessions_load(synth_dir):
    root, _ = synth_dir
    sessions = io.load_sessions(root)
    assert {"player", "date", "duration", "rpe", "srpe", "team"} <= set(sessions.columns)
