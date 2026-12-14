"""Privacy guard and end-to-end smoke test. Owner-only file (AGENTS.md rule 11)."""

from __future__ import annotations

import json

import pandas as pd
import pytest

from wsa import cli, privacy


def test_frame_with_player_column_is_blocked():
    with pytest.raises(privacy.PrivacyError):
        privacy.check_frame(pd.DataFrame({"player": ["x"], "v": [1]}))


def test_frame_with_player_id_text_is_blocked():
    with pytest.raises(privacy.PrivacyError):
        privacy.check_frame(pd.DataFrame({"note": ["TeamA-1a2b3c4d"], "v": [1]}))


def test_output_dir_scan(tmp_path):
    (tmp_path / "ok.csv").write_text("item,icc1\nfatigue,0.3\n", encoding="utf-8")
    (tmp_path / "bad.md").write_text("look at TeamB-deadbeef\n", encoding="utf-8")
    assert privacy.check_output_dir(tmp_path) == [str(tmp_path / "bad.md")]


def test_end_to_end_on_synthetic(synth_dir, tmp_path):
    root, _ = synth_dir
    out = tmp_path / "results"
    cli.main(["run", "--raw", str(root), "--out", str(out), "--synthetic", "--n-boot", "20"])
    assert (out / "figures" / "s4_ladder.png").exists()
    assert (out / "tables" / "s4_ladder_metrics.csv").exists()
    assert privacy.check_output_dir(out) == []
    log = [json.loads(line) for line in (out / "run_log.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [r["step"] for r in log] == ["S1_audit", "S2_missingness", "S3_decompose", "S4_ladder"]
    assert all(r["data_source"] == "synthetic" for r in log)
