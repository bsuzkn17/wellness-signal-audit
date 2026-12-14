"""Day-1 Go/No-Go scan (analysis_plan.md, section 3). Prints counts only, never rows or player IDs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import config, io


def scan(root: Path, archive: Path | None = None) -> dict:
    checks: dict[str, dict] = {}

    def add(key: str, status: str, detail: str) -> None:
        checks[key] = {"status": status, "detail": detail}

    # 1 integrity
    if archive is not None and archive.exists():
        digest = io.md5sum(archive)
        add("1_integrity", "GEÇTİ" if digest == config.ARCHIVE_MD5 else "KALDI", f"MD5 {digest}")
    else:
        add("1_integrity", "BELİRSİZ", "arşiv dosyası verilmedi")

    # 2 license files inside the archive
    docs = [p.name for p in root.rglob("*") if p.is_file() and p.name.lower().startswith(("readme", "license", "licence"))]
    add("2_license", "BELİRSİZ" if docs else "GEÇTİ",
        f"arşivde belge dosyası: {docs or 'yok'}; kayıt ve makale lisansı: {config.LICENSE}"
        + (" — belge(ler) elle okunmalı" if docs else ""))

    # 3 schema
    problems, player_sets, date_sets = [], {}, {}
    for rel in config.USED_FILES:
        if not (root / rel).exists():
            problems.append(f"eksik dosya: {rel}")
            continue
        if rel.endswith(".csv"):
            try:
                wide = io.read_wide(root, rel)
                player_sets[rel] = frozenset(wide.columns)
                date_sets[rel] = (wide.index.min(), wide.index.max(), len(wide.index), wide.index.is_unique)
            except Exception as exc:  # noqa: BLE001
                problems.append(f"{rel}: {type(exc).__name__}")
    wellness_sets = {k: v for k, v in player_sets.items() if k.startswith("wellness/")}
    same_players = len(set(wellness_sets.values())) == 1 if wellness_sets else False
    same_dates = len({v[:3] for k, v in date_sets.items() if k.startswith("wellness/")}) == 1
    unique_dates = all(v[3] for v in date_sets.values())
    status = "GEÇTİ" if not problems and same_players and same_dates and unique_dates else "KALDI"
    add("3_schema", status,
        f"sorunlar: {problems or 'yok'}; wellness oyuncu kümeleri aynı: {same_players}; "
        f"tarih dizinleri aynı: {same_dates}; tarihler tekil: {unique_dates}")

    # 4 value ranges
    range_notes = []
    if not problems:
        wellness = io.load_wellness(root)
        for item, scale in config.ITEM_SCALES.items():
            s = wellness[item].dropna()
            note = f"{item}: n={len(s)}, min={s.min():g}, max={s.max():g}, ondalık={int((s % 1 != 0).sum())}"
            if scale is not None:
                note += f", ölçek dışı={int(((s < scale[0]) | (s > scale[1])).sum())}"
            range_notes.append(note)
        add("4_ranges", "BELİRSİZ", "; ".join(range_notes) + " (stres üst sınırı belgede çelişkili, elle değerlendir)")

        # 5 counts
        n_players = wellness["player"].nunique()
        n_reports = int(wellness[list(config.WELLNESS_ITEMS)].notna().any(axis=1).sum())
        teams = wellness.drop_duplicates("player")["team"].value_counts().to_dict()
        ok = n_players == 50
        add("5_counts", "GEÇTİ" if ok else "BELİRSİZ",
            f"oyuncu={n_players} (makale 50), takımlar={teams}, wellness rapor günü={n_reports} (makale 17.002)")
    else:
        add("4_ranges", "KALDI", "şema sorunları nedeniyle atlandı")
        add("5_counts", "KALDI", "şema sorunları nedeniyle atlandı")

    # 6 scale direction
    add("6_scale_direction", "BELİRSİZ",
        "readiness: yön belgeli (PMData makalesi, aynı PmSys uygulaması: düşük = hazır değil, yüksek = her şeye hazır). "
        "1-5 maddeler (fatigue, mood, sleep_quality, soreness, stress): yalnızca '3 normal, 1-2 altı, 4-5 üstü' belgeli, "
        "yön belirsiz. Veriden çıkarılmaz (analysis_plan.md D2).")

    gate = all(checks[k]["status"] == "GEÇTİ" for k in ("1_integrity", "3_schema", "5_counts"))
    return {"go": gate, "checks": checks}


def format_report(result: dict) -> str:
    lines = ["| Kontrol | Durum | Ayrıntı |", "|---|---|---|"]
    for key, value in result["checks"].items():
        lines.append(f"| {key} | {value['status']} | {value['detail']} |")
    lines.append("")
    lines.append(f"**Karar:** {'GO' if result['go'] else 'NO-GO / bekle'} (kriter: 1, 3 ve 5 geçmeli)")
    return "\n".join(lines)
