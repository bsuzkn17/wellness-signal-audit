"""Command line entry points.

    python -m wsa.cli download --dest data/                       # needs network access to zenodo.org
    python -m wsa.cli gonogo   --raw data/raw --archive data/subjective.zip
    python -m wsa.cli synth    --out data/synthetic
    python -m wsa.cli run      --raw data/raw --archive data/subjective.zip --out results/repro
    python -m wsa.cli s2-exploratory --raw data/raw --archive data/subjective.zip --out results/repro   # D5, exploratory
    python -m wsa.cli s5       --raw data/raw --archive data/subjective.zip --out results/repro --approved  # D7/D11
    python -m wsa.cli supplement --raw data/raw --archive data/subjective.zip --out results/repro   # D13
    python -m wsa.cli run      --raw data/synthetic --out results/synthetic --synthetic
"""

from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

from . import audit, config, decompose, features, gonogo, io, ladder, missingness, plots, runlog, s5, supplement
from .privacy import check_output_dir, save_frame


def cmd_download(args) -> None:
    dest = Path(args.dest)
    archive = io.download_archive(dest)
    digest = io.verify_archive(archive)
    io.extract_archive(archive, dest / "raw")
    print(f"OK: {archive.name} MD5 {digest}; extracted used files to {dest / 'raw'}")


def cmd_gonogo(args) -> None:
    root = io.find_root(Path(args.raw))
    result = gonogo.scan(root, Path(args.archive) if args.archive else None)
    text = gonogo.format_report(result)
    print(text)
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "gonogo.md").write_text(text + "\n", encoding="utf-8")
        (out / "gonogo.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_synth(args) -> None:
    info = synth_generate(Path(args.out), args.seed)
    print(f"synthetic data written to {args.out}: {len(info['players'])} players")


def synth_generate(out: Path, seed: int) -> dict:
    from . import synth

    return synth.generate(out, seed)


def cmd_run(args) -> None:
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    root = io.find_root(Path(args.raw))
    out = Path(args.out)
    figs = out / "figures"
    tables = out / "tables"
    log = out / "run_log.jsonl"
    source = "synthetic" if args.synthetic else "soccermon"
    md5 = io.md5sum(Path(args.archive)) if args.archive else None
    if not args.synthetic and md5 != config.ARCHIVE_MD5:
        raise SystemExit("archive MD5 missing or wrong; refusing to run (AGENTS.md rule 5)")

    wellness = io.load_wellness(root)
    load = io.load_daily_load(root)
    grid = audit.active_grid(wellness)

    # S1
    item_m = audit.item_metrics(grid)
    day_p = audit.day_patterns(grid)
    s1 = audit.summarize(item_m, day_p)
    plots.within_sd(item_m[item_m["player"].isin(_eligible(item_m))], figs / "s1_within_sd.png", args.synthetic)
    runlog.append(log, "S1_audit", source, md5, s1)

    # S2
    mtable = missingness.build_table(grid, load)
    s2 = missingness.fit(mtable)
    rate = plots.report_rate_by_load(mtable, figs / "s2_report_rate_by_load.png", args.synthetic)
    save_frame(rate, tables / "s2_report_rate_by_load.csv")
    eng = missingness.engagement_table(mtable)  # exploratory, D5
    save_frame(eng, tables / "s2_exploratory_engagement.csv")
    plots.report_rate_by_engagement(eng, figs / "s2_exploratory_engagement.png", args.synthetic)
    s2["exploratory_engagement"] = eng.to_dict("records")
    s2["glmm_sensitivity"] = missingness.fit_glmm(mtable, seed=config.SEED)
    runlog.append(log, "S2_missingness", source, md5, s2)

    # S3
    eligible = grid[grid["player"].isin(_eligible(item_m))]
    icc = decompose.icc_table(eligible)
    corr = decompose.two_level_correlations(eligible)
    mm = decompose.mixed_model(eligible)
    save_frame(icc, tables / "s3_icc.csv")
    save_frame(corr, tables / "s3_two_level_correlations.csv")
    plots.icc(icc, figs / "s3_icc.png", args.synthetic)
    plots.two_level(corr, figs / "s3_two_level.png", args.synthetic)
    runlog.append(log, "S3_decompose", source, md5, {"icc": icc.to_dict("records"), "mixed_model": mm})

    # S4
    table = features.build(grid, load)
    preds = ladder.run_predictions(table)
    met = ladder.metrics(preds, n_boot=args.n_boot)
    sanity = ladder.shuffled_target_check(table)
    save_frame(met, tables / "s4_ladder_metrics.csv")
    save_frame(sanity, tables / "s4_shuffled_target_check.csv")
    plots.ladder(met, figs / "s4_ladder.png", args.synthetic)
    runlog.append(log, "S4_ladder", source, md5, {"metrics": met.to_dict("records"), "sanity": sanity.to_dict("records")})

    summary = {"source": source, "S1": s1, "S2": s2, "S3": {"icc": icc.to_dict("records"), "mixed_model": mm}}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    offenders = check_output_dir(out)
    if offenders:
        raise SystemExit(f"privacy check failed: {offenders}")
    print(f"done: results in {out} (privacy check passed)")


def cmd_s5(args) -> None:
    """S5 (D7). Recomputes the S4 predictions (deterministic) and stratifies them by response variability."""
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    root = io.find_root(Path(args.raw))
    out = Path(args.out)
    source = "synthetic" if args.synthetic else "soccermon"
    md5 = io.md5sum(Path(args.archive)) if args.archive else None
    if not args.synthetic:
        if md5 != config.ARCHIVE_MD5:
            raise SystemExit("archive MD5 missing or wrong; refusing to run (AGENTS.md rule 5)")
        if not args.approved:
            raise SystemExit("S5 on real data needs --approved (owner approval of analysis_plan.md D7)")
    grid = audit.active_grid(io.load_wellness(root))
    load = io.load_daily_load(root)
    groups = s5.entropy_groups(grid)
    preds = ladder.run_predictions(features.build(grid, load), exploratory=False)
    met, contrast = s5.stratified_metrics(preds, groups, n_boot=args.n_boot)
    tables, figs = out / "tables", out / "figures"
    save_frame(s5.group_summary(groups), tables / "s5_groups.csv")
    save_frame(met, tables / "s5_by_group.csv")
    save_frame(contrast, tables / "s5_contrast.csv")
    rvar, rho = s5.readiness_variability(grid, groups)  # exploratory, not part of D7
    save_frame(rvar.assign(spearman_entropy_vs_readiness_sd=round(rho, 2)), tables / "s5_exploratory_readiness_sd.csv")
    plots.s5_by_group(met, figs / "s5_by_group.png", args.synthetic)
    runlog.append(out / "run_log.jsonl", "S5_by_variability", source, md5,
                  {"groups": s5.group_summary(groups).to_dict("records"), "metrics": met.to_dict("records"),
                   "contrast": contrast.to_dict("records"),
                   "exploratory_readiness_sd": {"by_group": rvar.to_dict("records"), "spearman_entropy_vs_readiness_sd": rho}})
    offenders = check_output_dir(out)
    if offenders:
        raise SystemExit(f"privacy check failed: {offenders}")
    print(f"S5 done: results in {out} (privacy check passed)")


def cmd_supplement(args) -> None:
    """D13 supplementary analyses: paired CIs, same-row H1, integer forecasts, S5 influence, S3 extras."""
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    root = io.find_root(Path(args.raw))
    out = Path(args.out)
    source = "synthetic" if args.synthetic else "soccermon"
    md5 = io.md5sum(Path(args.archive)) if args.archive else None
    if not args.synthetic and md5 != config.ARCHIVE_MD5:
        raise SystemExit("archive MD5 missing or wrong; refusing to run (AGENTS.md rule 5)")
    grid = audit.active_grid(io.load_wellness(root))
    load = io.load_daily_load(root)
    eligible = grid[grid["player"].isin(_eligible(audit.item_metrics(grid)))]
    groups = s5.entropy_groups(grid)
    preds = ladder.run_predictions(features.build(grid, load), keep_date=True)  # computed once, reused below
    n = args.n_boot
    results = {
        "d13_skill_vs_7day_mean": supplement.paired_skill(preds, n_boot=n),
        "d13_same_row_h1": supplement.same_row_comparison(preds, n_boot=n),
        "d13_integer_forecasts": supplement.integer_forecasts(preds),
        "d13_s5_influence": supplement.s5_influence(preds, groups),
        "d13_s3_mixed_models": supplement.mixed_models_all(eligible),
        "d13_s3_icc_ci": supplement.icc_bootstrap(eligible, n_boot=n),
        "d13_no_exclusion_sensitivity": supplement.no_exclusion_sensitivity(grid),
    }
    for name, frame in results.items():
        save_frame(frame, out / "tables" / f"{name}.csv")
    runlog.append(out / "run_log.jsonl", "D13_supplement", source, md5,
                  {name: frame.to_dict("records") for name, frame in results.items()})
    offenders = check_output_dir(out)
    if offenders:
        raise SystemExit(f"privacy check failed: {offenders}")
    print(f"D13 supplement done: results in {out} (privacy check passed)")


def cmd_s2_exploratory(args) -> None:
    """Exploratory analyses of deviation D5 (not pre-registered): zero-load structure and two auxiliary models."""
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    root = io.find_root(Path(args.raw))
    out = Path(args.out)
    source = "synthetic" if args.synthetic else "soccermon"
    md5 = io.md5sum(Path(args.archive)) if args.archive else None
    if not args.synthetic and md5 != config.ARCHIVE_MD5:
        raise SystemExit("archive MD5 missing or wrong; refusing to run (AGENTS.md rule 5)")
    table = missingness.build_table(audit.active_grid(io.load_wellness(root)), io.load_daily_load(root))
    models, structure = missingness.exploratory_d5(table, io.load_sessions(root))
    tables = out / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    (tables / "s2_exploratory.json").write_text(json.dumps(models, indent=2) + "\n", encoding="utf-8")
    (tables / "s2_exploratory_zero_load.json").write_text(json.dumps(structure, indent=2) + "\n", encoding="utf-8")
    runlog.append(out / "run_log.jsonl", "S2_exploratory", source, md5, models)
    runlog.append(out / "run_log.jsonl", "S2_exploratory_zero_load", source, md5, structure)
    offenders = check_output_dir(out)
    if offenders:
        raise SystemExit(f"privacy check failed: {offenders}")
    print(f"S2 exploratory (D5) done: results in {out} (privacy check passed)")


def _eligible(item_m):
    counts = item_m.groupby("player")["n_reports"].max()
    return set(counts[counts >= config.MIN_REPORTS_PER_PLAYER].index)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="wsa")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("download"); p.add_argument("--dest", default="data"); p.set_defaults(func=cmd_download)
    p = sub.add_parser("gonogo"); p.add_argument("--raw", required=True); p.add_argument("--archive"); p.add_argument("--out"); p.set_defaults(func=cmd_gonogo)
    p = sub.add_parser("synth"); p.add_argument("--out", required=True); p.add_argument("--seed", type=int, default=0); p.set_defaults(func=cmd_synth)
    p = sub.add_parser("run"); p.add_argument("--raw", required=True); p.add_argument("--out", required=True)
    p.add_argument("--archive"); p.add_argument("--synthetic", action="store_true"); p.add_argument("--n-boot", type=int, default=config.N_BOOTSTRAP)
    p.set_defaults(func=cmd_run)
    p = sub.add_parser("s5"); p.add_argument("--raw", required=True); p.add_argument("--out", required=True)
    p.add_argument("--archive"); p.add_argument("--synthetic", action="store_true"); p.add_argument("--approved", action="store_true")
    p.add_argument("--n-boot", type=int, default=config.N_BOOTSTRAP); p.set_defaults(func=cmd_s5)
    p = sub.add_parser("supplement"); p.add_argument("--raw", required=True); p.add_argument("--out", required=True)
    p.add_argument("--archive"); p.add_argument("--synthetic", action="store_true")
    p.add_argument("--n-boot", type=int, default=config.N_BOOTSTRAP); p.set_defaults(func=cmd_supplement)
    p = sub.add_parser("s2-exploratory"); p.add_argument("--raw", required=True); p.add_argument("--out", required=True)
    p.add_argument("--archive"); p.add_argument("--synthetic", action="store_true"); p.set_defaults(func=cmd_s2_exploratory)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
